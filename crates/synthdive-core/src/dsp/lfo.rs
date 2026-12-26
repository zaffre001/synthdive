use std::f32::consts::TAU;

use crate::dsp::Rng;
use crate::spec::{LfoShape, LfoSpec};

#[derive(Debug, Clone)]
pub struct Lfo {
    spec: LfoSpec,
    phase: f32,
    sr: f32,
    bpm: f32,
    rng: Rng,
    held: f32,
    smoothed: f32,
    last_step_idx: usize,
}

impl Lfo {
    pub fn new(spec: LfoSpec, sample_rate: f32, bpm: f32, seed: u64) -> Self {
        let mut rng = Rng::new(seed);
        let held = rng.next_bipolar();
        let initial_phase = spec.phase.rem_euclid(1.0);
        Self {
            spec,
            phase: initial_phase,
            sr: sample_rate.max(1.0),
            bpm: bpm.max(20.0),
            rng,
            held,
            smoothed: 0.0,
            last_step_idx: usize::MAX,
        }
    }

    pub fn retrigger(&mut self) {
        if self.spec.retrigger {
            self.phase = self.spec.phase.rem_euclid(1.0);
            self.last_step_idx = usize::MAX;
        }
    }

    #[inline]
    pub fn next_sample(&mut self) -> f32 {
        let freq = if let Some(beats) = self.spec.sync_beats {
            if beats > 0.001 {
                (self.bpm / 60.0) / beats
            } else {
                self.spec.rate_hz
            }
        } else {
            self.spec.rate_hz
        };

        let raw = match self.spec.shape {
            LfoShape::Sine => (self.phase * TAU).sin(),
            LfoShape::Triangle => {
                if self.phase < 0.25 {
                    self.phase * 4.0
                } else if self.phase < 0.75 {
                    2.0 - self.phase * 4.0
                } else {
                    self.phase * 4.0 - 4.0
                }
            }
            LfoShape::SawDown => 1.0 - 2.0 * self.phase,
            LfoShape::SawUp => 2.0 * self.phase - 1.0,
            LfoShape::Square => {
                if self.phase < 0.5 {
                    1.0
                } else {
                    -1.0
                }
            }
            LfoShape::SampleAndHold => self.held,
            LfoShape::Step => {
                if self.spec.steps.is_empty() {
                    0.0
                } else {
                    let idx = ((self.phase * self.spec.steps.len() as f32) as usize)
                        % self.spec.steps.len();
                    self.spec.steps[idx].clamp(-1.0, 1.0)
                }
            }
        };

        let prev_phase = self.phase;
        self.phase = (self.phase + freq / self.sr).rem_euclid(1.0);
        if self.phase < prev_phase {
            self.held = self.rng.next_bipolar();
        }
        let _ = self.last_step_idx;

        let val = if self.spec.bipolar {
            raw
        } else {
            raw * 0.5 + 0.5
        };

        if self.spec.smooth > 0.001 {
            let coeff = (-1.0 / (self.spec.smooth * 0.08 * self.sr).max(1.0)).exp();
            self.smoothed = self.smoothed * coeff + val * (1.0 - coeff);
            self.smoothed
        } else {
            val
        }
    }
}
