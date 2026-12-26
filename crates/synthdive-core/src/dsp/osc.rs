use std::f32::consts::TAU;

use crate::dsp::Rng;
use crate::spec::{BasicWave, FmOperatorSpec, NoiseOscSpec, NoiseType, SubOscSpec};

/// PolyBLEP anti-aliasing correction for discontinuous waveforms.
#[inline]
pub fn poly_blep(t: f32, dt: f32) -> f32 {
    if t < dt {
        let x = t / dt;
        x + x - x * x - 1.0
    } else if t > 1.0 - dt {
        let x = (t - 1.0) / dt;
        x * x + x + x + 1.0
    } else {
        0.0
    }
}

#[derive(Debug, Clone)]
pub struct SubOsc {
    spec: SubOscSpec,
    phase: f32,
    sr: f32,
}

impl SubOsc {
    pub fn new(spec: SubOscSpec, sample_rate: f32) -> Self {
        Self {
            spec,
            phase: 0.0,
            sr: sample_rate.max(1.0),
        }
    }

    #[inline]
    pub fn next_sample(&mut self, base_hz: f32) -> f32 {
        if !self.spec.enabled {
            return 0.0;
        }
        let freq = (base_hz * 2.0_f32.powi(self.spec.octave)).clamp(15.0, self.sr * 0.45);
        let dt = freq / self.sr;
        let t = self.phase;
        let sample = match self.spec.wave {
            BasicWave::Sine => (t * TAU).sin(),
            BasicWave::Triangle => {
                if t < 0.25 {
                    4.0 * t
                } else if t < 0.75 {
                    2.0 - 4.0 * t
                } else {
                    4.0 * t - 4.0
                }
            }
            BasicWave::Saw => (2.0 * t - 1.0) - poly_blep(t, dt),
            BasicWave::Square => {
                let raw = if t < 0.5 { 1.0 } else { -1.0 };
                raw + poly_blep(t, dt) - poly_blep((t + 0.5) % 1.0, dt)
            }
        };
        self.phase = (self.phase + dt).rem_euclid(1.0);
        sample * self.spec.level
    }
}

/// Multi-color noise generator (white, pink Voss-McCartney, brown, metallic ring, crackle, breath).
#[derive(Debug, Clone)]
pub struct NoiseOsc {
    spec: NoiseOscSpec,
    rng: Rng,
    sr: f32,
    // Pink noise 3-stage Paul Kellet filter
    b0: f32,
    b1: f32,
    b2: f32,
    // Brown noise integrator
    brown: f32,
    // Metallic 6-oscillator inharmonic cluster (TR-808 style for hi-hats/impacts)
    metal_phases: [f32; 6],
    // Simple 1-pole LP/HP tone shaping
    lp_state: f32,
    hp_state: f32,
    hp_prev: f32,
}

impl NoiseOsc {
    pub fn new(spec: NoiseOscSpec, sample_rate: f32, seed: u64) -> Self {
        Self {
            spec,
            rng: Rng::new(seed),
            sr: sample_rate.max(1.0),
            b0: 0.0,
            b1: 0.0,
            b2: 0.0,
            brown: 0.0,
            metal_phases: [0.0; 6],
            lp_state: 0.0,
            hp_state: 0.0,
            hp_prev: 0.0,
        }
    }

    #[inline]
    pub fn next_sample(&mut self) -> f32 {
        if !self.spec.enabled {
            return 0.0;
        }
        let white = self.rng.next_bipolar();
        let raw = match self.spec.noise_type {
            NoiseType::White => white,
            NoiseType::Pink => {
                self.b0 = 0.99765 * self.b0 + white * 0.0990460;
                self.b1 = 0.96300 * self.b1 + white * 0.2965164;
                self.b2 = 0.57000 * self.b2 + white * 1.0526913;
                (self.b0 + self.b1 + self.b2 + white * 0.1848) * 0.22
            }
            NoiseType::Brown => {
                self.brown = (self.brown + white * 0.04).clamp(-1.0, 1.0) * 0.995;
                self.brown * 2.0
            }
            NoiseType::Metallic => {
                const RATIOS: [f32; 6] = [205.3, 304.4, 369.6, 522.7, 540.0, 800.0];
                let pitch_mul = 2.0_f32.powf(self.spec.pitch_semitones / 12.0);
                let mut s = 0.0;
                for i in 0..6 {
                    let f = RATIOS[i] * pitch_mul;
                    self.metal_phases[i] = (self.metal_phases[i] + f / self.sr).rem_euclid(1.0);
                    s += if self.metal_phases[i] < 0.5 { 1.0 } else { -1.0 };
                }
                (s / 6.0) * 0.7 + white * 0.3
            }
            NoiseType::Crackle => {
                if self.rng.next_f32() > 0.988 {
                    white * 1.2
                } else {
                    white * 0.05
                }
            }
            NoiseType::Breath => {
                // Soft band-focused breath/air texture
                self.b0 = 0.92 * self.b0 + white * 0.25;
                (white - self.b0) * 0.8
            }
        };

        // Lowpass
        let lp_hz = self.spec.lowpass_hz.clamp(40.0, self.sr * 0.48);
        let lp_a = (-TAU * lp_hz / self.sr).exp();
        self.lp_state = self.lp_state * lp_a + raw * (1.0 - lp_a);

        // Highpass
        let out = if self.spec.highpass_hz > 25.0 {
            let hp_hz = self.spec.highpass_hz.clamp(20.0, self.sr * 0.45);
            let hp_a = (-TAU * hp_hz / self.sr).exp();
            self.hp_state = hp_a * (self.hp_state + self.lp_state - self.hp_prev);
            self.hp_prev = self.lp_state;
            self.hp_state
        } else {
            self.lp_state
        };

        out * self.spec.level
    }
}

/// 2-Operator FM synthesis engine with self-feedback and internal mod-decay (great for bells, sci-fi SFX, electric pianos, basses).
#[derive(Debug, Clone)]
pub struct FmOperator {
    spec: FmOperatorSpec,
    carrier_phase: f32,
    mod_phase: f32,
    last_mod: f32,
    mod_env: f32,
    sr: f32,
}

impl FmOperator {
    pub fn new(spec: FmOperatorSpec, sample_rate: f32) -> Self {
        Self {
            spec,
            carrier_phase: 0.0,
            mod_phase: 0.0,
            last_mod: 0.0,
            mod_env: 1.0,
            sr: sample_rate.max(1.0),
        }
    }

    pub fn trigger(&mut self) {
        self.mod_env = 1.0;
    }

    #[inline]
    pub fn next_sample(&mut self, base_hz: f32, index_mod: f32, ratio_mod: f32) -> f32 {
        if !self.spec.enabled {
            return 0.0;
        }
        let decay_sec = self.spec.mod_decay.max(0.01);
        let decay_coeff = (-1.0 / (decay_sec * self.sr)).exp();
        self.mod_env *= decay_coeff;

        let mod_ratio = (self.spec.mod_ratio + ratio_mod).clamp(0.125, 32.0);
        let mod_hz = (base_hz * mod_ratio).clamp(10.0, self.sr * 0.45);
        let car_hz = (base_hz * self.spec.carrier_ratio).clamp(10.0, self.sr * 0.45);

        let mod_sig = (self.mod_phase * TAU + self.last_mod * self.spec.feedback * 3.0).sin();
        self.last_mod = mod_sig;

        let idx = ((self.spec.mod_index + index_mod) * (0.15 + 0.85 * self.mod_env)).clamp(0.0, 24.0);
        let out = (self.carrier_phase * TAU + mod_sig * idx).sin();

        self.mod_phase = (self.mod_phase + mod_hz / self.sr).rem_euclid(1.0);
        self.carrier_phase = (self.carrier_phase + car_hz / self.sr).rem_euclid(1.0);

        out * self.spec.level
    }
}
