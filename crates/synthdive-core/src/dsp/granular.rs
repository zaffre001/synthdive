use std::f32::consts::{PI, TAU};
use std::sync::Arc;

use crate::dsp::{midi_to_hz, pan_gains, Rng};
use crate::engine::wav_io::read_wav_stereo;
use crate::spec::{GrainWindow, GranularLayerSpec, GranularMode};

#[derive(Debug, Clone)]
pub struct AudioSample {
    pub sample_rate: u32,
    pub left: Vec<f32>,
    pub right: Vec<f32>,
}

impl AudioSample {
    pub fn len(&self) -> usize {
        self.left.len()
    }

    pub fn is_empty(&self) -> bool {
        self.left.is_empty()
    }

    #[inline]
    pub fn read_interp(&self, pos: f32) -> (f32, f32) {
        if self.left.is_empty() {
            return (0.0, 0.0);
        }
        let n = self.left.len();
        let clamped = pos.clamp(0.0, (n - 1) as f32);
        let i0 = clamped as usize;
        let i1 = (i0 + 1).min(n - 1);
        let frac = clamped - i0 as f32;
        let l = self.left[i0] * (1.0 - frac) + self.left[i1] * frac;
        let r = self.right[i0] * (1.0 - frac) + self.right[i1] * frac;
        (l, r)
    }

    /// Load a WAV sample from disk (Splice / Freesound / local audio file).
    pub fn from_wav_file(path: &str) -> Result<Arc<Self>, String> {
        let (sr, left, right) = read_wav_stereo(path)?;
        Ok(Arc::new(Self {
            sample_rate: sr,
            left,
            right,
        }))
    }

    /// Synthesize rich Omnisphere-style built-in soundsources at C4 (261.63 Hz) so
    /// granular synthesis works out-of-the-box even without external WAV samples!
    pub fn build_soundsource(name: &str, sample_rate: u32) -> Arc<Self> {
        let sr = sample_rate.max(8000);
        let len = (sr as usize) * 3; // 3-second rich evolving buffer
        let mut left = vec![0.0_f32; len];
        let mut right = vec![0.0_f32; len];
        let base_hz = 261.6256_f32; // C4
        let mut rng = Rng::new(0x5A17_0001);

        match name {
            "choir_pad" => {
                // Lush stereo choir vowel chord cluster with subtle vibrato & breath
                let detunes = [-0.14_f32, -0.05, 0.0, 0.06, 0.15];
                let formants = [520.0_f32, 1150.0, 2500.0];
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let mut sl = 0.0;
                    let mut sr_acc = 0.0;
                    for (vi, &d) in detunes.iter().enumerate() {
                        let vib = 1.0 + 0.004 * (t * TAU * (4.8 + vi as f32 * 0.4)).sin();
                        let f0 = base_hz * 2.0_f32.powf(d / 12.0) * vib;
                        let mut v = 0.0;
                        for h in 1..=14 {
                            let hf = f0 * h as f32;
                            let mut env = 0.1 / h as f32;
                            for &fc in &formants {
                                env += 0.45 * (-((hf - fc) / 220.0).powi(2)).exp();
                            }
                            v += (t * TAU * hf).sin() * env;
                        }
                        let pan = (vi as f32 / 4.0) * 2.0 - 1.0;
                        let (gl, gr) = pan_gains(pan * 0.75);
                        sl += v * gl;
                        sr_acc += v * gr;
                    }
                    let breath = rng.next_bipolar() * 0.02;
                    left[i] = (sl * 0.14 + breath).tanh();
                    right[i] = (sr_acc * 0.14 - breath).tanh();
                }
            }
            "glass_harp" => {
                // Crystalline harmonic shimmer with gentle inharmonic overtones
                let ratios = [1.0_f32, 2.0, 3.003, 4.01, 5.99, 8.03];
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let mut sl = 0.0;
                    let mut sr_acc = 0.0;
                    for (k, &r) in ratios.iter().enumerate() {
                        let swell = 0.5 + 0.5 * (t * TAU * (0.35 + k as f32 * 0.17)).sin();
                        let amp = swell / (1.0 + k as f32 * 0.65);
                        let p_l = (t * TAU * base_hz * r).sin();
                        let p_r = (t * TAU * base_hz * r * 1.0018 + 0.5).sin();
                        sl += p_l * amp;
                        sr_acc += p_r * amp;
                    }
                    left[i] = sl * 0.35;
                    right[i] = sr_acc * 0.35;
                }
            }
            "bowed_metal" => {
                // Cinematic Omnisphere bowed metallic plate texture
                let ratios = [1.0_f32, 1.414, 2.756, 3.89, 5.404, 7.12, 9.85];
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let mut sl = 0.0;
                    let mut sr_acc = 0.0;
                    for (k, &r) in ratios.iter().enumerate() {
                        let drift = 1.0 + 0.002 * (t * TAU * (0.2 + k as f32 * 0.13)).sin();
                        let amp = (0.4 + 0.6 * (t * 1.1 + k as f32).sin().abs())
                            / (1.0 + k as f32 * 0.5);
                        sl += (t * TAU * base_hz * r * drift).sin() * amp;
                        sr_acc += (t * TAU * base_hz * r * (drift + 0.0015)).cos() * amp;
                    }
                    left[i] = (sl * 0.28).tanh();
                    right[i] = (sr_acc * 0.28).tanh();
                }
            }
            "crystal_bell" => {
                // Bright FM-like sparkling bell decay
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let env = (-t * 1.1).exp();
                    let mod_sig = (t * TAU * base_hz * 3.5).sin() * (2.5 * (-t * 2.5).exp());
                    let s1 = (t * TAU * base_hz + mod_sig).sin();
                    let s2 = (t * TAU * base_hz * 2.002 + mod_sig * 0.5).sin() * 0.5;
                    let s3 = (t * TAU * base_hz * 5.01).sin() * 0.25 * (-t * 2.2).exp();
                    left[i] = (s1 + s2 + s3) * env * 0.55;
                    right[i] = (s1 * 0.9 + s2 * 1.05 - s3) * env * 0.55;
                }
            }
            "dark_drone" => {
                // Deep ominous game dungeon/boss drone
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let f = base_hz * 0.5;
                    let lfo = (t * TAU * 0.25).sin();
                    let s1 = (t * TAU * f + lfo * 1.2).sin();
                    let s2 = (t * TAU * f * 1.005 + (t * TAU * f * 1.5).sin() * 1.5).sin();
                    let s3 = (t * TAU * f * 0.996).sin();
                    left[i] = ((s1 + s2 * 0.7 + s3 * 0.6) * 0.6).tanh();
                    right[i] = ((s1 * 0.8 - s2 * 0.7 + s3 * 0.8) * 0.6).tanh();
                }
            }
            _ => {
                // "ethereal_strings" default
                let detunes = [-0.18_f32, -0.07, 0.0, 0.08, 0.19, 12.02];
                for i in 0..len {
                    let t = i as f32 / sr as f32;
                    let mut sl = 0.0;
                    let mut sr_acc = 0.0;
                    for (vi, &d) in detunes.iter().enumerate() {
                        let f = base_hz * 2.0_f32.powf(d / 12.0);
                        let mut v = 0.0;
                        for h in 1..=10 {
                            v += (t * TAU * f * h as f32 + vi as f32).sin() / (h as f32).powf(1.1);
                        }
                        let pan = (vi as f32 / 5.0) * 2.0 - 1.0;
                        let (gl, gr) = pan_gains(pan * 0.8);
                        sl += v * gl;
                        sr_acc += v * gr;
                    }
                    left[i] = sl * 0.16;
                    right[i] = sr_acc * 0.16;
                }
            }
        }

        Arc::new(Self {
            sample_rate: sr,
            left,
            right,
        })
    }
}

#[derive(Debug, Clone)]
struct Grain {
    active: bool,
    read_pos: f32,
    speed: f32,
    age: usize,
    duration: usize,
    gain_l: f32,
    gain_r: f32,
}

impl Default for Grain {
    fn default() -> Self {
        Self {
            active: false,
            read_pos: 0.0,
            speed: 1.0,
            age: 0,
            duration: 1,
            gain_l: 0.7,
            gain_r: 0.7,
        }
    }
}

const MAX_GRAINS: usize = 32;

#[derive(Debug, Clone)]
pub struct GranularEngine {
    spec: GranularLayerSpec,
    sample: Option<Arc<AudioSample>>,
    sr: f32,
    rng: Rng,
    // Sampler / Slice playhead
    play_pos: f32,
    slice_start_idx: f32,
    slice_end_idx: f32,
    finished: bool,
    // Granular cloud
    grains: Vec<Grain>,
    spawn_accum: f32,
}

impl GranularEngine {
    pub fn new(
        spec: GranularLayerSpec,
        sample: Option<Arc<AudioSample>>,
        sample_rate: f32,
        seed: u64,
        note_slice_start: Option<f32>,
        note_slice_end: Option<f32>,
    ) -> Self {
        let len = sample.as_ref().map(|s| s.len()).unwrap_or(0) as f32;
        let s_start = note_slice_start.unwrap_or(spec.slice_start).clamp(0.0, 0.999);
        let s_end = note_slice_end
            .unwrap_or(spec.slice_end)
            .clamp(s_start + 0.001, 1.0);
        let start_idx = s_start * len;
        let end_idx = s_end * len;
        Self {
            spec,
            sample,
            sr: sample_rate.max(1.0),
            rng: Rng::new(seed),
            play_pos: start_idx,
            slice_start_idx: start_idx,
            slice_end_idx: end_idx,
            finished: false,
            grains: vec![Grain::default(); MAX_GRAINS],
            spawn_accum: 1.0, // spawn first grain immediately
        }
    }

    #[inline]
    fn grain_window(phase: f32, win: GrainWindow) -> f32 {
        let t = phase.clamp(0.0, 1.0);
        match win {
            GrainWindow::Hann => 0.5 * (1.0 - (TAU * t).cos()),
            GrainWindow::Triangle => 1.0 - (2.0 * t - 1.0).abs(),
            GrainWindow::Tukey => {
                if t < 0.25 {
                    0.5 * (1.0 - (PI * t / 0.25).cos())
                } else if t > 0.75 {
                    0.5 * (1.0 - (PI * (1.0 - t) / 0.25).cos())
                } else {
                    1.0
                }
            }
        }
    }

    #[inline]
    pub fn next_sample(
        &mut self,
        midi_note: f32,
        pos_mod: f32,
        pitch_mod: f32,
        density_mod: f32,
    ) -> (f32, f32) {
        if !self.spec.enabled {
            return (0.0, 0.0);
        }
        let sample = match &self.sample {
            Some(s) if !s.is_empty() => s,
            _ => return (0.0, 0.0),
        };

        let sr_ratio = sample.sample_rate as f32 / self.sr;
        let note_ratio = if self.spec.pitch_track {
            midi_to_hz(midi_note) / midi_to_hz(self.spec.root_note)
        } else {
            1.0
        };
        let pitch_mul = 2.0_f32.powf((self.spec.pitch_semitones + pitch_mod) / 12.0);
        let speed = (sr_ratio * note_ratio * pitch_mul).clamp(0.05, 8.0);

        match self.spec.mode {
            GranularMode::Sampler | GranularMode::Slice => {
                if self.finished {
                    return (0.0, 0.0);
                }
                let (l, r) = sample.read_interp(self.play_pos);
                self.play_pos += speed;
                let end = self.slice_end_idx.max(self.slice_start_idx + 1.0);
                if self.play_pos >= end {
                    if self.spec.loop_sample {
                        self.play_pos = self.slice_start_idx
                            + (self.play_pos - self.slice_start_idx) % (end - self.slice_start_idx);
                    } else {
                        self.finished = true;
                    }
                }
                let (gl, gr) = pan_gains(self.spec.pan);
                (
                    l * gl * self.spec.level,
                    r * gr * self.spec.level,
                )
            }
            GranularMode::Granular => {
                let density = (self.spec.density + density_mod).clamp(1.0, 80.0);
                self.spawn_accum += density / self.sr;
                if self.spawn_accum >= 1.0 {
                    self.spawn_accum -= 1.0;
                    if let Some(g) = self.grains.iter_mut().find(|g| !g.active) {
                        let len = sample.len() as f32;
                        let base_pos = (self.spec.position + pos_mod).clamp(0.0, 1.0);
                        let jitter = self.rng.next_bipolar() * self.spec.spray * 0.5;
                        let norm_pos = (base_pos + jitter).clamp(0.0, 0.99);
                        let dur = ((self.spec.grain_size_ms * 0.001 * self.sr) as usize)
                            .clamp(64, (self.sr * 1.5) as usize);
                        let p_jit = self.rng.next_bipolar() * self.spec.pitch_jitter;
                        let mut g_speed = speed * 2.0_f32.powf(p_jit / 12.0);
                        if self.rng.next_f32() < self.spec.reverse_prob {
                            g_speed = -g_speed;
                        }
                        let g_pan = (self.spec.pan
                            + self.rng.next_bipolar() * self.spec.stereo_spread)
                            .clamp(-1.0, 1.0);
                        let (gl, gr) = pan_gains(g_pan);
                        g.active = true;
                        g.read_pos = norm_pos * len;
                        g.speed = g_speed;
                        g.age = 0;
                        g.duration = dur;
                        g.gain_l = gl;
                        g.gain_r = gr;
                    }
                }

                let mut acc_l = 0.0;
                let mut acc_r = 0.0;
                let mut active_count = 0.0_f32;
                let max_pos = (sample.len() - 1) as f32;

                for g in self.grains.iter_mut() {
                    if !g.active {
                        continue;
                    }
                    let phase = g.age as f32 / g.duration as f32;
                    let win = Self::grain_window(phase, self.spec.window);
                    let (sl, sr_s) = sample.read_interp(g.read_pos);
                    acc_l += sl * win * g.gain_l;
                    acc_r += sr_s * win * g.gain_r;
                    active_count += 1.0;

                    g.read_pos = (g.read_pos + g.speed).rem_euclid(max_pos.max(1.0));
                    g.age += 1;
                    if g.age >= g.duration {
                        g.active = false;
                    }
                }

                let norm = 1.0 / active_count.max(1.0).sqrt();
                (
                    acc_l * norm * self.spec.level,
                    acc_r * norm * self.spec.level,
                )
            }
        }
    }
}
