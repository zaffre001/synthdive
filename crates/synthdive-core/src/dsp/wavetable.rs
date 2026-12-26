use std::f32::consts::{PI, TAU};
use std::sync::Arc;

use crate::dsp::{pan_gains, Rng};
use crate::spec::{WarpMode, WavetableOscSpec};

pub const WT_FRAMES: usize = 64;
pub const WT_SIZE: usize = 512;

#[derive(Debug, Clone)]
pub struct Wavetable {
    pub name: String,
    pub frames: Vec<[f32; WT_SIZE]>,
}

impl Wavetable {
    pub fn build_builtin(name: &str) -> Arc<Self> {
        let frames = match name {
            "analog_warm" => Self::gen_analog_warm(),
            "reese_growl" => Self::gen_reese_growl(),
            "vocal_formant" => Self::gen_vocal_formant(),
            "digital_fm" => Self::gen_digital_fm(),
            "acid_squelch" => Self::gen_acid_squelch(),
            "bell_harmonics" => Self::gen_bell_harmonics(),
            "monster_wobble" => Self::gen_monster_wobble(),
            "organ_drawbar" => Self::gen_organ_drawbar(),
            "strings_ensemble" => Self::gen_strings_ensemble(),
            _ => Self::gen_basic_shapes(),
        };
        Arc::new(Self {
            name: name.to_string(),
            frames,
        })
    }

    pub fn list_builtins() -> &'static [&'static str] {
        &[
            "basic_shapes",
            "analog_warm",
            "reese_growl",
            "vocal_formant",
            "digital_fm",
            "acid_squelch",
            "bell_harmonics",
            "monster_wobble",
            "organ_drawbar",
            "strings_ensemble",
        ]
    }

    fn normalize_frame(frame: &mut [f32; WT_SIZE]) {
        // Remove DC offset and peak-normalize to 1.0
        let mean: f32 = frame.iter().sum::<f32>() / WT_SIZE as f32;
        let mut peak = 0.0_f32;
        for s in frame.iter_mut() {
            *s -= mean;
            peak = peak.max(s.abs());
        }
        if peak > 1e-6 {
            let inv = 1.0 / peak;
            for s in frame.iter_mut() {
                *s *= inv;
            }
        }
    }

    /// Sine -> Triangle -> Saw -> Square -> Narrow Pulse (classic Serum Basic Shapes)
    fn gen_basic_shapes() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let sine = (t * TAU).sin();
                let tri = if t < 0.25 {
                    4.0 * t
                } else if t < 0.75 {
                    2.0 - 4.0 * t
                } else {
                    4.0 * t - 4.0
                };
                // Bandlimited additive saw & square (up to 32 harmonics)
                let mut saw = 0.0;
                let mut sq = 0.0;
                let mut pulse = 0.0;
                for h in 1..=32 {
                    let hf = h as f32;
                    let gibbs = (PI * hf / 33.0).sin() / (PI * hf / 33.0);
                    saw += (if h % 2 == 0 { -1.0 } else { 1.0 }) * (t * TAU * hf).sin() / hf * gibbs;
                    if h % 2 == 1 {
                        sq += (t * TAU * hf).sin() / hf * gibbs;
                    }
                    // 20% duty cycle pulse
                    pulse += (PI * hf * 0.2).sin() * (t * TAU * hf).cos() / hf * gibbs;
                }
                saw *= 0.63;
                sq *= 1.25;
                pulse *= 1.8;

                frame[i] = if pos < 0.25 {
                    let k = pos / 0.25;
                    sine * (1.0 - k) + tri * k
                } else if pos < 0.5 {
                    let k = (pos - 0.25) / 0.25;
                    tri * (1.0 - k) + saw * k
                } else if pos < 0.75 {
                    let k = (pos - 0.5) / 0.25;
                    saw * (1.0 - k) + sq * k
                } else {
                    let k = (pos - 0.75) / 0.25;
                    sq * (1.0 - k) + pulse * k
                };
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_analog_warm() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            let max_h = 2 + (pos * 26.0) as usize;
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for h in 1..=max_h {
                    let hf = h as f32;
                    let rolloff = 1.0 / hf.powf(0.85 + (1.0 - pos) * 0.6);
                    let phase_shift = pos * 0.4 * hf.sin();
                    s += (t * TAU * hf + phase_shift).sin() * rolloff;
                }
                frame[i] = (s * (1.0 + pos * 1.4)).tanh();
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_reese_growl() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for h in 1..=28 {
                    let hf = h as f32;
                    let notch = (hf * 0.35 + pos * TAU * 1.5).cos() * 0.5 + 0.5;
                    let amp = (1.0 / hf.powf(0.65)) * (0.25 + 0.75 * notch);
                    s += (t * TAU * hf + pos * PI * (h as f32 * 0.15)).sin() * amp;
                }
                frame[i] = (s * 1.8).tanh();
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_vocal_formant() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        // Formant harmonic peak centers morphing through vowels
        let f1_list = [4.0_f32, 3.0, 2.0, 3.5, 2.0];
        let f2_list = [9.0_f32, 14.0, 18.0, 7.0, 6.0];
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32 * 4.0;
            let idx = (pos.floor() as usize).min(3);
            let frac = pos - idx as f32;
            let c1 = f1_list[idx] * (1.0 - frac) + f1_list[idx + 1] * frac;
            let c2 = f2_list[idx] * (1.0 - frac) + f2_list[idx + 1] * frac;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for h in 1..=30 {
                    let hf = h as f32;
                    let g1 = (-((hf - c1) / 1.8).powi(2)).exp();
                    let g2 = (-((hf - c2) / 2.6).powi(2)).exp() * 0.75;
                    let amp = (0.15 / hf) + g1 + g2;
                    s += (t * TAU * hf).sin() * amp;
                }
                frame[i] = s;
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_digital_fm() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            let index = pos * 6.5;
            let ratio = 2.0 + (pos * 4.0).floor();
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let m = (t * TAU * ratio).sin();
                frame[i] = (t * TAU + m * index).sin();
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_acid_squelch() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let res_h = 2.0 + pos * 22.0;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for h in 1..=32 {
                    let hf = h as f32;
                    let peak = (-((hf - res_h) / 1.6).powi(2)).exp() * 1.6;
                    let lp = 1.0 / (1.0 + (hf / (res_h + 1.0)).powi(4));
                    s += (t * TAU * hf).sin() * ((1.0 / hf) * lp + peak * 0.45);
                }
                frame[i] = (s * 1.4).tanh();
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_bell_harmonics() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        const PARTIALS: [f32; 8] = [1.0, 2.0, 3.0, 4.2, 5.4, 6.8, 8.2, 11.0];
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for (idx, &p) in PARTIALS.iter().enumerate() {
                    let w = (1.0 / (idx as f32 + 1.0).powf(0.7))
                        * (if idx == 0 { 1.0 } else { 0.1 + 0.9 * pos });
                    // Quantize to nearest integer harmonic for clean single-cycle loop
                    let h = p.round();
                    s += (t * TAU * h).sin() * w;
                }
                frame[i] = s;
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_monster_wobble() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let fold_gain = 1.0 + pos * 5.0;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let base = (t * TAU).sin() + 0.5 * (t * TAU * 2.0).sin() + 0.25 * (t * TAU * 3.0).cos();
                // Wavefolder + soft bit-step character
                let folded = (base * fold_gain * PI * 0.5).sin();
                frame[i] = folded;
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_organ_drawbar() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        const DRAWBARS: [f32; 8] = [1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 12.0];
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for (idx, &h) in DRAWBARS.iter().enumerate() {
                    let threshold = idx as f32 / DRAWBARS.len() as f32;
                    let amt = ((pos - threshold * 0.7) * 2.5).clamp(0.0, 1.0);
                    let base = if idx < 2 { 0.8 } else { 0.0 };
                    s += (t * TAU * h).sin() * (base + amt * 0.7 / (1.0 + idx as f32 * 0.3));
                }
                frame[i] = s;
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    fn gen_strings_ensemble() -> Vec<[f32; WT_SIZE]> {
        let mut frames = Vec::with_capacity(WT_FRAMES);
        for f in 0..WT_FRAMES {
            let pos = f as f32 / (WT_FRAMES - 1) as f32;
            let mut frame = [0.0; WT_SIZE];
            for i in 0..WT_SIZE {
                let t = i as f32 / WT_SIZE as f32;
                let mut s = 0.0;
                for h in 1..=24 {
                    let hf = h as f32;
                    let bow_formant = 0.5 + 0.5 * (hf * 0.7 + pos * 3.0).sin().abs();
                    let amp = (1.0 / hf.powf(0.95 - pos * 0.25)) * bow_formant;
                    s += (t * TAU * hf + (h as f32 * 0.37)).sin() * amp;
                }
                frame[i] = s;
            }
            Self::normalize_frame(&mut frame);
            frames.push(frame);
        }
        frames
    }

    /// Bilinear interpolation across frame position (0..1) and phase (0..1).
    #[inline]
    pub fn sample(&self, phase: f32, wt_pos: f32) -> f32 {
        let pos = wt_pos.clamp(0.0, 1.0) * (self.frames.len() - 1) as f32;
        let f0 = (pos.floor() as usize).min(self.frames.len() - 1);
        let f1 = (f0 + 1).min(self.frames.len() - 1);
        let f_frac = pos - f0 as f32;

        let p = phase.rem_euclid(1.0) * WT_SIZE as f32;
        let i0 = (p as usize) % WT_SIZE;
        let i1 = (i0 + 1) % WT_SIZE;
        let s_frac = p - p.floor();

        let s0 = self.frames[f0][i0] * (1.0 - s_frac) + self.frames[f0][i1] * s_frac;
        let s1 = self.frames[f1][i0] * (1.0 - s_frac) + self.frames[f1][i1] * s_frac;
        s0 * (1.0 - f_frac) + s1 * f_frac
    }
}

#[derive(Debug, Clone)]
pub struct WavetableOsc {
    spec: WavetableOscSpec,
    table: Arc<Wavetable>,
    phases: Vec<f32>,
    detune_ratios: Vec<f32>,
    voice_gains_l: Vec<f32>,
    voice_gains_r: Vec<f32>,
    sr: f32,
}

impl WavetableOsc {
    pub fn new(
        spec: WavetableOscSpec,
        table: Arc<Wavetable>,
        sample_rate: f32,
        rng: &mut Rng,
    ) -> Self {
        let voices = spec.unison_voices.clamp(1, 16);
        let mut phases = Vec::with_capacity(voices);
        let mut detune_ratios = Vec::with_capacity(voices);
        let mut voice_gains_l = Vec::with_capacity(voices);
        let mut voice_gains_r = Vec::with_capacity(voices);

        let blend = spec.unison_blend.clamp(0.0, 1.0);
        let spread = spec.unison_spread.clamp(0.0, 1.0);
        let detune_semi = spec.unison_detune.clamp(0.0, 2.0);

        let mut norm_sum = 0.0_f32;
        for v in 0..voices {
            let p = (spec.phase + rng.next_f32() * spec.phase_rand).rem_euclid(1.0);
            phases.push(p);

            let offset = if voices == 1 {
                0.0
            } else {
                (v as f32 / (voices - 1) as f32) * 2.0 - 1.0
            };
            let semi = offset * detune_semi;
            detune_ratios.push(2.0_f32.powf(semi / 12.0));

            let is_center = offset.abs() < 0.05;
            let weight = if voices == 1 {
                1.0
            } else if is_center {
                1.0 - blend * 0.45
            } else {
                0.35 + blend * 0.65
            };
            norm_sum += weight * weight;

            let v_pan = (spec.pan + offset * spread).clamp(-1.0, 1.0);
            let (gl, gr) = pan_gains(v_pan);
            voice_gains_l.push(gl * weight);
            voice_gains_r.push(gr * weight);
        }

        let norm = 1.0 / norm_sum.sqrt().max(1.0);
        for v in 0..voices {
            voice_gains_l[v] *= norm;
            voice_gains_r[v] *= norm;
        }

        Self {
            spec,
            table,
            phases,
            detune_ratios,
            voice_gains_l,
            voice_gains_r,
            sr: sample_rate.max(1.0),
        }
    }

    #[inline]
    fn apply_warp(phase: f32, mode: WarpMode, amount: f32, mod_b: f32) -> f32 {
        let a = amount.clamp(0.0, 1.0);
        match mode {
            WarpMode::None => phase,
            WarpMode::BendPlus => {
                let exp = 1.0 + a * 3.5;
                phase.powf(exp)
            }
            WarpMode::BendMinus => {
                let exp = 1.0 / (1.0 + a * 3.5);
                phase.powf(exp)
            }
            WarpMode::BendPm => {
                let k = a * 0.45;
                (phase + k * (phase * TAU).sin()).rem_euclid(1.0)
            }
            WarpMode::Sync => {
                let mult = 1.0 + a * 7.0;
                (phase * mult).rem_euclid(1.0)
            }
            WarpMode::Pwm => {
                let split = (0.5 - a * 0.42).clamp(0.05, 0.95);
                if phase < split {
                    (phase / split) * 0.5
                } else {
                    0.5 + ((phase - split) / (1.0 - split)) * 0.5
                }
            }
            WarpMode::FmFromB => (phase + mod_b * a * 1.5).rem_euclid(1.0),
            WarpMode::AmFromB => phase, // amplitude modulated after lookup
            WarpMode::Quantize => {
                let steps = (32.0 - a * 26.0).max(4.0);
                (phase * steps).floor() / steps
            }
            WarpMode::Mirror => {
                let p = (phase * (1.0 + a * 2.0)).rem_euclid(2.0);
                if p > 1.0 {
                    2.0 - p
                } else {
                    p
                }
            }
        }
    }

    /// Returns stereo sample (L, R) and mono center output (useful for FM/AM routing from Osc B -> Osc A).
    #[inline]
    pub fn next_sample(
        &mut self,
        base_hz: f32,
        wt_pos_mod: f32,
        warp_mod: f32,
        pitch_mod_semi: f32,
        level_mod: f32,
        mod_b_sample: f32,
    ) -> (f32, f32, f32) {
        if !self.spec.enabled {
            return (0.0, 0.0, 0.0);
        }

        let semi_offset = self.spec.octave as f32 * 12.0
            + self.spec.semitone as f32
            + self.spec.fine_cents * 0.01
            + pitch_mod_semi;
        let freq = (base_hz * 2.0_f32.powf(semi_offset / 12.0)).clamp(12.0, self.sr * 0.46);
        let wt_pos = (self.spec.wt_pos + wt_pos_mod).clamp(0.0, 1.0);
        let warp_amt = (self.spec.warp_amount + warp_mod).clamp(0.0, 1.0);
        let level = (self.spec.level + level_mod).clamp(0.0, 2.0);

        let mut out_l = 0.0;
        let mut out_r = 0.0;
        let mut mono = 0.0;

        for v in 0..self.phases.len() {
            let p = self.phases[v];
            let warped = Self::apply_warp(p, self.spec.warp_mode, warp_amt, mod_b_sample);
            let mut s = self.table.sample(warped, wt_pos);
            if self.spec.warp_mode == WarpMode::AmFromB {
                s *= 1.0 - warp_amt + warp_amt * mod_b_sample;
            }
            out_l += s * self.voice_gains_l[v];
            out_r += s * self.voice_gains_r[v];
            mono += s;

            let dt = (freq * self.detune_ratios[v]) / self.sr;
            self.phases[v] = (p + dt).rem_euclid(1.0);
        }

        mono /= self.phases.len() as f32;
        (out_l * level, out_r * level, mono * level)
    }
}
