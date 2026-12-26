use crate::spec::EnvelopeSpec;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Stage {
    Idle,
    Delay,
    Attack,
    Hold,
    Decay,
    Sustain,
    Release,
}

#[derive(Debug, Clone)]
pub struct Envelope {
    stage: Stage,
    value: f32,
    stage_pos: f32,
    release_start: f32,
    spec: EnvelopeSpec,
    sr: f32,
}

impl Envelope {
    pub fn new(spec: EnvelopeSpec, sample_rate: f32) -> Self {
        Self {
            stage: Stage::Idle,
            value: 0.0,
            stage_pos: 0.0,
            release_start: 0.0,
            spec,
            sr: sample_rate.max(1.0),
        }
    }

    pub fn trigger(&mut self) {
        self.stage_pos = 0.0;
        if self.spec.delay > 0.0001 {
            self.stage = Stage::Delay;
            self.value = 0.0;
        } else if self.spec.attack > 0.0001 {
            self.stage = Stage::Attack;
            self.value = 0.0;
        } else {
            self.value = 1.0;
            self.stage = if self.spec.hold > 0.0001 {
                Stage::Hold
            } else {
                Stage::Decay
            };
        }
    }

    pub fn release(&mut self) {
        if self.stage != Stage::Idle && self.stage != Stage::Release {
            self.release_start = self.value;
            self.stage_pos = 0.0;
            self.stage = Stage::Release;
        }
    }

    #[inline]
    pub fn is_active(&self) -> bool {
        self.stage != Stage::Idle
    }

    #[inline]
    pub fn value(&self) -> f32 {
        self.value
    }

    #[inline]
    pub fn next_sample(&mut self) -> f32 {
        let dt = 1.0 / self.sr;
        let curve = self.spec.curve.clamp(0.5, 8.0);
        match self.stage {
            Stage::Idle => {
                self.value = 0.0;
            }
            Stage::Delay => {
                self.stage_pos += dt;
                self.value = 0.0;
                if self.stage_pos >= self.spec.delay {
                    self.stage_pos = 0.0;
                    self.stage = Stage::Attack;
                }
            }
            Stage::Attack => {
                let dur = self.spec.attack.max(0.0005);
                self.stage_pos += dt;
                let t = (self.stage_pos / dur).min(1.0);
                // Slight convex curve for punchy attacks
                self.value = 1.0 - (1.0 - t).powf(1.25);
                if t >= 1.0 {
                    self.value = 1.0;
                    self.stage_pos = 0.0;
                    self.stage = if self.spec.hold > 0.0001 {
                        Stage::Hold
                    } else {
                        Stage::Decay
                    };
                }
            }
            Stage::Hold => {
                self.stage_pos += dt;
                self.value = 1.0;
                if self.stage_pos >= self.spec.hold {
                    self.stage_pos = 0.0;
                    self.stage = Stage::Decay;
                }
            }
            Stage::Decay => {
                let dur = self.spec.decay.max(0.0005);
                self.stage_pos += dt;
                let t = (self.stage_pos / dur).min(1.0);
                let shaped = (1.0 - t).powf(curve);
                let sus = self.spec.sustain.clamp(0.0, 1.0);
                self.value = sus + (1.0 - sus) * shaped;
                if t >= 1.0 {
                    self.value = sus;
                    self.stage = Stage::Sustain;
                }
            }
            Stage::Sustain => {
                self.value = self.spec.sustain.clamp(0.0, 1.0);
            }
            Stage::Release => {
                let dur = self.spec.release.max(0.001);
                self.stage_pos += dt;
                let t = (self.stage_pos / dur).min(1.0);
                self.value = self.release_start * (1.0 - t).powf(curve);
                if t >= 1.0 || self.value < 1e-5 {
                    self.value = 0.0;
                    self.stage = Stage::Idle;
                }
            }
        }
        self.value
    }
}
