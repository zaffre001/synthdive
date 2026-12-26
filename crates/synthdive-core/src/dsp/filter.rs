use std::f32::consts::PI;

use crate::spec::{FilterSpec, FilterType};

/// Multi-mode Zero-Delay Feedback SVF + Moog Ladder + Comb + Formant Vowel Filter.
#[derive(Debug, Clone)]
pub struct MultiFilter {
    spec: FilterSpec,
    sr: f32,
    // Dual SVF state (for 12dB and cascaded 24dB)
    ic1eq_a: f32,
    ic2eq_a: f32,
    ic1eq_b: f32,
    ic2eq_b: f32,
    // Moog Ladder 4-pole state
    ladder: [f32; 4],
    // Comb delay line
    comb_buf: Vec<f32>,
    comb_idx: usize,
    // Formant 3 parallel bandpass SVFs
    f_ic1: [f32; 3],
    f_ic2: [f32; 3],
}

impl MultiFilter {
    pub fn new(spec: FilterSpec, sample_rate: f32) -> Self {
        let comb_len = ((sample_rate / 20.0) as usize).max(64);
        Self {
            spec,
            sr: sample_rate.max(1.0),
            ic1eq_a: 0.0,
            ic2eq_a: 0.0,
            ic1eq_b: 0.0,
            ic2eq_b: 0.0,
            ladder: [0.0; 4],
            comb_buf: vec![0.0; comb_len],
            comb_idx: 0,
            f_ic1: [0.0; 3],
            f_ic2: [0.0; 3],
        }
    }

    #[inline]
    fn svf_step(input: f32, g: f32, k: f32, ic1eq: &mut f32, ic2eq: &mut f32) -> (f32, f32, f32) {
        let a1 = 1.0 / (1.0 + g * (g + k));
        let a2 = g * a1;
        let a3 = g * a2;
        let v3 = input - *ic2eq;
        let v1 = a1 * *ic1eq + a2 * v3;
        let v2 = *ic2eq + a2 * *ic1eq + a3 * v3;
        *ic1eq = 2.0 * v1 - *ic1eq;
        *ic2eq = 2.0 * v2 - *ic2eq;
        let low = v2;
        let band = v1;
        let high = input - k * v1 - v2;
        (low, band, high)
    }

    #[inline]
    pub fn process(
        &mut self,
        input: f32,
        cutoff_mod_oct: f32,
        res_mod: f32,
        drive_mod: f32,
        formant_mod: f32,
        note_hz: f32,
    ) -> f32 {
        if !self.spec.enabled {
            return input;
        }

        let key_factor = if self.spec.key_track.abs() > 1e-4 {
            (note_hz / 261.6256).powf(self.spec.key_track)
        } else {
            1.0
        };
        let cutoff = (self.spec.cutoff_hz * key_factor * 2.0_f32.powf(cutoff_mod_oct))
            .clamp(25.0, self.sr * 0.45);
        let res = (self.spec.resonance + res_mod).clamp(0.0, 0.96);
        let drive = (self.spec.drive + drive_mod).clamp(0.0, 1.0);

        let driven = if drive > 0.001 {
            let gain = 1.0 + drive * 6.0;
            (input * gain).tanh() / (1.0 + drive * 0.8)
        } else {
            input
        };

        let wet = match self.spec.filter_type {
            FilterType::Lp12 | FilterType::Hp12 | FilterType::Bp12 | FilterType::Notch => {
                let g = (PI * cutoff / self.sr).tan();
                let k = 2.0 - 1.92 * res;
                let (lp, bp, hp) = Self::svf_step(driven, g, k, &mut self.ic1eq_a, &mut self.ic2eq_a);
                match self.spec.filter_type {
                    FilterType::Lp12 => lp,
                    FilterType::Hp12 => hp,
                    FilterType::Bp12 => bp,
                    FilterType::Notch => lp + hp,
                    _ => lp,
                }
            }
            FilterType::Lp24 | FilterType::Hp24 => {
                let g = (PI * cutoff / self.sr).tan();
                let k1 = 2.0 - 1.75 * res;
                let k2 = 2.0 - 1.85 * res;
                let (lp1, _, hp1) =
                    Self::svf_step(driven, g, k1, &mut self.ic1eq_a, &mut self.ic2eq_a);
                let stage1 = if self.spec.filter_type == FilterType::Lp24 {
                    lp1
                } else {
                    hp1
                };
                let (lp2, _, hp2) =
                    Self::svf_step(stage1, g, k2, &mut self.ic1eq_b, &mut self.ic2eq_b);
                if self.spec.filter_type == FilterType::Lp24 {
                    lp2
                } else {
                    hp2
                }
            }
            FilterType::Ladder => {
                // Classic 4-pole nonlinear transistor ladder filter
                let fc = (cutoff / self.sr).clamp(0.0005, 0.42);
                let f = 1.0 - (-2.0 * PI * fc).exp();
                let fb = res * 3.85;
                let x = (driven - fb * self.ladder[3]).tanh();
                self.ladder[0] += f * (x - self.ladder[0].tanh());
                self.ladder[1] += f * (self.ladder[0].tanh() - self.ladder[1].tanh());
                self.ladder[2] += f * (self.ladder[1].tanh() - self.ladder[2].tanh());
                self.ladder[3] += f * (self.ladder[2].tanh() - self.ladder[3].tanh());
                self.ladder[3] * (1.0 + res * 0.6)
            }
            FilterType::Comb => {
                let delay_samples = (self.sr / cutoff.max(30.0))
                    .clamp(2.0, (self.comb_buf.len() - 2) as f32);
                let read_pos = (self.comb_idx as f32 - delay_samples)
                    .rem_euclid(self.comb_buf.len() as f32);
                let i0 = read_pos as usize;
                let i1 = (i0 + 1) % self.comb_buf.len();
                let frac = read_pos - i0 as f32;
                let delayed = self.comb_buf[i0] * (1.0 - frac) + self.comb_buf[i1] * frac;
                let fb = res * 0.92;
                let out = (driven + delayed * fb).tanh();
                self.comb_buf[self.comb_idx] = out;
                self.comb_idx = (self.comb_idx + 1) % self.comb_buf.len();
                out
            }
            FilterType::Formant => {
                // 5 vowels (A, E, I, O, U) interpolated by formant_morph
                const VOWELS: [[f32; 3]; 5] = [
                    [730.0, 1090.0, 2440.0], // A
                    [530.0, 1840.0, 2480.0], // E
                    [270.0, 2290.0, 3010.0], // I
                    [570.0, 840.0, 2410.0],  // O
                    [300.0, 870.0, 2240.0],  // U
                ];
                const GAINS: [f32; 3] = [1.0, 0.65, 0.35];
                let m = (self.spec.formant_morph + formant_mod).clamp(0.0, 1.0) * 4.0;
                let idx = (m.floor() as usize).min(3);
                let frac = m - idx as f32;
                let k = (0.35 - res * 0.25).clamp(0.06, 0.5);
                let mut sum = 0.0;
                for b in 0..3 {
                    let base_f = VOWELS[idx][b] * (1.0 - frac) + VOWELS[idx + 1][b] * frac;
                    let freq = (base_f * 2.0_f32.powf(cutoff_mod_oct * 0.5))
                        .clamp(120.0, self.sr * 0.42);
                    let g = (PI * freq / self.sr).tan();
                    let (_, bp, _) =
                        Self::svf_step(driven, g, k, &mut self.f_ic1[b], &mut self.f_ic2[b]);
                    sum += bp * GAINS[b];
                }
                sum * 1.4
            }
        };

        let mix = self.spec.mix.clamp(0.0, 1.0);
        input * (1.0 - mix) + wet * mix
    }
}
