use crate::dsp::fx::FxRack;
use crate::dsp::synth::SynthEngine;
use crate::presets::get_preset;
use crate::spec::{AutomationLane, PatchSpec, TrackSpec};

pub struct RenderedTrack {
    pub name: String,
    pub left: Vec<f32>,
    pub right: Vec<f32>,
    pub envelope: Vec<f32>, // Sidechain envelope follower
}

#[derive(Clone)]
enum ScheduledEvent {
    NoteOn {
        sample_idx: usize,
        note_id: usize,
        midi_note: f32,
        velocity: f32,
        dur_samples: usize,
        pitch_end: Option<f32>,
        slice_start: Option<f32>,
        slice_end: Option<f32>,
    },
    NoteOff {
        sample_idx: usize,
        note_id: usize,
    },
}

fn eval_automation(lane: &AutomationLane, beat: f32) -> f32 {
    if lane.points.is_empty() {
        return 0.0;
    }
    if beat <= lane.points[0].beat {
        return lane.points[0].value;
    }
    for w in lane.points.windows(2) {
        if beat >= w[0].beat && beat <= w[1].beat {
            let span = (w[1].beat - w[0].beat).max(1e-6);
            let t = (beat - w[0].beat) / span;
            return w[0].value + (w[1].value - w[0].value) * t;
        }
    }
    lane.points.last().unwrap().value
}

pub fn render_track(
    track: &TrackSpec,
    sample_rate: u32,
    bpm: f32,
    total_samples: usize,
    seed: u64,
) -> Result<RenderedTrack, String> {
    let sr = sample_rate as f32;
    let sec_per_beat = 60.0 / bpm.max(20.0);

    let patch: PatchSpec = if let Some(ref p) = track.patch {
        p.clone()
    } else if let Some(ref preset_name) = track.preset {
        get_preset(preset_name)
            .ok_or_else(|| format!("Unknown preset '{}' on track '{}'", preset_name, track.name))?
    } else {
        PatchSpec::default()
    };

    let mut synth = SynthEngine::new(patch, sr, bpm, seed)?;
    let mut track_fx = FxRack::from_specs(&track.fx, sr, bpm);

    let mut events = Vec::with_capacity(track.notes.len() * 2);
    for (note_id, n) in track.notes.iter().enumerate() {
        let start_s = ((n.start_beat.max(0.0) * sec_per_beat * sr).round() as usize)
            .min(total_samples.saturating_sub(1));
        let dur_s = ((n.duration_beat.max(0.01) * sec_per_beat * sr).round() as usize).max(1);
        let end_s = (start_s + dur_s).min(total_samples.saturating_sub(1));
        events.push(ScheduledEvent::NoteOn {
            sample_idx: start_s,
            note_id,
            midi_note: n.midi_note,
            velocity: n.velocity,
            dur_samples: dur_s,
            pitch_end: n.pitch_end,
            slice_start: n.slice_start,
            slice_end: n.slice_end,
        });
        events.push(ScheduledEvent::NoteOff {
            sample_idx: end_s,
            note_id,
        });
    }

    // Sort chronologically; NoteOff before NoteOn at identical sample if same timestamp
    events.sort_by_key(|ev| match ev {
        ScheduledEvent::NoteOff { sample_idx, .. } => (*sample_idx, 0u8),
        ScheduledEvent::NoteOn { sample_idx, .. } => (*sample_idx, 1u8),
    });

    let mut voice_map = vec![None::<usize>; track.notes.len()];
    let mut ev_cursor = 0usize;

    let mut left = vec![0.0_f32; total_samples];
    let mut right = vec![0.0_f32; total_samples];
    let mut envelope = vec![0.0_f32; total_samples];

    let env_att = (-1.0 / (0.004 * sr)).exp();
    let env_rel = (-1.0 / (0.14 * sr)).exp();
    let mut sc_env = 0.0_f32;

    let has_auto = !track.automations.is_empty();

    for i in 0..total_samples {
        while ev_cursor < events.len() {
            let s_idx = match events[ev_cursor] {
                ScheduledEvent::NoteOn { sample_idx, .. }
                | ScheduledEvent::NoteOff { sample_idx, .. } => sample_idx,
            };
            if s_idx > i {
                break;
            }
            match &events[ev_cursor] {
                ScheduledEvent::NoteOn {
                    note_id,
                    midi_note,
                    velocity,
                    dur_samples,
                    pitch_end,
                    slice_start,
                    slice_end,
                    ..
                } => {
                    let v = synth.note_on(
                        *midi_note,
                        *velocity,
                        *dur_samples,
                        *pitch_end,
                        *slice_start,
                        *slice_end,
                    );
                    voice_map[*note_id] = Some(v);
                }
                ScheduledEvent::NoteOff { note_id, .. } => {
                    if let Some(v) = voice_map[*note_id] {
                        synth.note_off_voice(v);
                    }
                }
            }
            ev_cursor += 1;
        }

        // Update automation every 32 samples (smooth & fast)
        if has_auto && (i & 31) == 0 {
            let beat = (i as f32 / sr) / sec_per_beat;
            for lane in &track.automations {
                let val = eval_automation(lane, beat);
                synth.set_automation(&lane.target, val);
            }
        }

        let (sl, sr_s) = synth.next_sample();
        let (fl, fr) = track_fx.process(sl, sr_s);
        left[i] = fl;
        right[i] = fr;

        let peak = fl.abs().max(fr.abs());
        let c = if peak > sc_env { env_att } else { env_rel };
        sc_env = sc_env * c + peak * (1.0 - c);
        envelope[i] = sc_env;
    }

    Ok(RenderedTrack {
        name: track.name.clone(),
        left,
        right,
        envelope,
    })
}
