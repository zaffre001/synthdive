use std::collections::HashMap;

use crate::dsp::fx::{FxRack, LimiterFx, ShimmerReverbFx, StereoDelayFx};
use crate::dsp::{db_to_gain, pan_gains};
use crate::engine::analyzer::estimate_lufs;
use crate::engine::sequencer::render_track;
use crate::spec::{DelayParams, ProjectSpec, ReverbParams};

pub struct RenderOutput {
    pub sample_rate: u32,
    pub left: Vec<f32>,
    pub right: Vec<f32>,
}

pub fn render_project(spec: &ProjectSpec) -> Result<RenderOutput, String> {
    let sr = spec.sample_rate.max(8000);
    let bpm = spec.bpm.max(20.0);
    let sec_per_beat = 60.0 / bpm;

    // Determine core musical duration
    let core_sec = if let Some(ds) = spec.duration_sec {
        ds.max(0.05)
    } else if let Some(db) = spec.duration_beats {
        (db * sec_per_beat).max(0.05)
    } else {
        // Auto-infer from last note end across tracks
        let max_beat = spec
            .tracks
            .iter()
            .flat_map(|t| t.notes.iter())
            .map(|n| n.start_beat + n.duration_beat)
            .fold(4.0_f32, f32::max);
        max_beat * sec_per_beat
    };

    let core_samples = (core_sec * sr as f32).round() as usize;
    let tail_sec = if spec.loop_seamless {
        spec.tail_sec.max(2.0)
    } else {
        spec.tail_sec.max(0.0)
    };
    let tail_samples = (tail_sec * sr as f32).round() as usize;
    let total_samples = core_samples + tail_samples;

    let any_solo = spec.tracks.iter().any(|t| t.solo);

    // Render all active tracks (plus any sidechain sources)
    let mut rendered = Vec::new();
    let mut env_map: HashMap<String, Vec<f32>> = HashMap::new();

    for (idx, t) in spec.tracks.iter().enumerate() {
        let track_seed = spec.seed.wrapping_add((idx as u64 + 1) * 10007);
        let r = render_track(t, sr, bpm, total_samples, track_seed)?;
        env_map.insert(t.name.clone(), r.envelope.clone());
        rendered.push((t, r));
    }

    let mut mix_l = vec![0.0_f32; total_samples];
    let mut mix_r = vec![0.0_f32; total_samples];
    let mut rev_send_l = vec![0.0_f32; total_samples];
    let mut rev_send_r = vec![0.0_f32; total_samples];
    let mut dly_send_l = vec![0.0_f32; total_samples];
    let mut dly_send_r = vec![0.0_f32; total_samples];

    for (t, r) in &rendered {
        if t.mute || (any_solo && !t.solo) {
            continue;
        }
        let gain = db_to_gain(t.volume_db);
        let (pl, pr) = pan_gains(t.pan);
        let norm_pan = 1.4142_f32;
        let gl = gain * pl * norm_pan;
        let gr = gain * pr * norm_pan;

        let sc_env = t
            .sidechain_from
            .as_ref()
            .and_then(|src| env_map.get(src));
        let sc_depth = t.sidechain_depth.clamp(0.0, 0.95);

        let rev_amt = t.send_reverb.clamp(0.0, 1.5);
        let dly_amt = t.send_delay.clamp(0.0, 1.5);

        for i in 0..total_samples {
            let duck = if let Some(env) = sc_env {
                1.0 - (env[i] * 3.0).clamp(0.0, 1.0) * sc_depth
            } else {
                1.0
            };
            let sl = r.left[i] * gl * duck;
            let sr_s = r.right[i] * gr * duck;
            mix_l[i] += sl;
            mix_r[i] += sr_s;
            if rev_amt > 0.001 {
                rev_send_l[i] += sl * rev_amt;
                rev_send_r[i] += sr_s * rev_amt;
            }
            if dly_amt > 0.001 {
                dly_send_l[i] += sl * dly_amt;
                dly_send_r[i] += sr_s * dly_amt;
            }
        }
    }

    // Global Send Reverb Bus (100% wet return)
    let mut rev_params = spec.send_reverb.clone().unwrap_or_else(|| ReverbParams {
        size: 0.84,
        damping: 0.4,
        mix: 1.0,
        shimmer: 0.1,
        pre_delay_ms: 22.0,
        width: 1.15,
    });
    rev_params.mix = 1.0;
    let mut send_rev = ShimmerReverbFx::new(sr as f32, rev_params);

    // Global Send Delay Bus (100% wet return)
    let mut dly_params = spec.send_delay.clone().unwrap_or_else(|| DelayParams {
        sync_beats_l: Some(0.5),
        sync_beats_r: Some(0.75),
        feedback: 0.42,
        ping_pong: true,
        lowpass_hz: 4800.0,
        mix: 1.0,
        ..Default::default()
    });
    dly_params.mix = 1.0;
    let mut send_dly = StereoDelayFx::new(sr as f32, bpm, dly_params);

    let mut master_fx = FxRack::from_specs(&spec.master_fx, sr as f32, bpm);

    for i in 0..total_samples {
        let (rl, rr) = send_rev.process(rev_send_l[i], rev_send_r[i]);
        let (dl, dr) = send_dly.process(dly_send_l[i], dly_send_r[i]);
        let (ml, mr) = master_fx.process(mix_l[i] + rl + dl, mix_r[i] + rr + dr);
        mix_l[i] = ml;
        mix_r[i] = mr;
    }

    // Seamless game BGM loop: wrap reverb/delay tail back into the beginning of [0..core_samples]
    let (mut out_l, mut out_r) = if spec.loop_seamless && core_samples > 0 {
        let mut l = mix_l[..core_samples].to_vec();
        let mut r = mix_r[..core_samples].to_vec();
        for i in core_samples..total_samples {
            let wrap_idx = (i - core_samples) % core_samples;
            l[wrap_idx] += mix_l[i];
            r[wrap_idx] += mix_r[i];
        }
        // Micro-crossfade (4ms) at loop seam to eliminate any sample-level click
        let fade = ((0.004 * sr as f32) as usize).min(core_samples / 8);
        for i in 0..fade {
            let t = i as f32 / fade as f32;
            let end_idx = core_samples - fade + i;
            let blend_l = l[end_idx] * (1.0 - t) + l[i] * t;
            let blend_r = r[end_idx] * (1.0 - t) + r[i] * t;
            l[i] = blend_l;
            r[i] = blend_r;
        }
        (l, r)
    } else {
        (mix_l, mix_r)
    };

    // Studio Mastering Stage: transparent peak control + iterative LUFS targeting + true-peak limiter (-0.8 dBFS)
    let apply_limiter = |l: &mut [f32], r: &mut [f32]| {
        let mut limiter = LimiterFx::new(sr as f32, -0.8);
        for i in 0..l.len() {
            // Subtle analog mastering soft-clip above -3 dBFS before brickwall lookahead-free limiting
            let sl = (l[i] * 0.9).tanh() / 0.9_f32.tanh();
            let sr_s = (r[i] * 0.9).tanh() / 0.9_f32.tanh();
            let (ll, rr) = limiter.process(sl, sr_s);
            l[i] = ll;
            r[i] = rr;
        }
    };

    if let Some(target_lufs) = spec.target_lufs {
        // Two-pass LUFS-aware mastering so transient peaks don't pull integrated LUFS off target
        for _ in 0..2 {
            let current_lufs = estimate_lufs(&out_l, &out_r, sr);
            if current_lufs > -70.0 {
                let delta_db = (target_lufs - current_lufs).clamp(-18.0, 24.0);
                let gain = db_to_gain(delta_db);
                for i in 0..out_l.len() {
                    out_l[i] *= gain;
                    out_r[i] *= gain;
                }
            }
            apply_limiter(&mut out_l, &mut out_r);
        }
    } else {
        apply_limiter(&mut out_l, &mut out_r);
    }

    Ok(RenderOutput {
        sample_rate: sr,
        left: out_l,
        right: out_r,
    })
}
