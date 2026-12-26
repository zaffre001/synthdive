use std::f32::consts::{PI, TAU};

use crate::dsp::{db_to_gain, gain_to_db};
use crate::spec::{DelayParams, FxSpec, ReverbParams};

/// Stereo Audio Effects Rack (Serum + Omnisphere style studio processing).
pub enum FxNode {
    HyperDimension(HyperDimensionFx),
    Distortion(DistortionFx),
    Phaser(PhaserFx),
    Chorus(ChorusFx),
    Eq(Eq3BandFx),
    Delay(StereoDelayFx),
    Reverb(ShimmerReverbFx),
    Compressor(CompressorFx),
    Limiter(LimiterFx),
    StereoWidth { width: f32 },
}

impl FxNode {
    pub fn from_spec(spec: &FxSpec, sample_rate: f32, bpm: f32) -> Self {
        match spec {
            FxSpec::HyperDimension { mix, detune, size } => {
                Self::HyperDimension(HyperDimensionFx::new(sample_rate, *mix, *detune, *size))
            }
            FxSpec::Distortion {
                mode,
                drive,
                mix,
                tone_hz,
            } => Self::Distortion(DistortionFx::new(sample_rate, mode, *drive, *mix, *tone_hz)),
            FxSpec::Phaser {
                rate_hz,
                depth,
                feedback,
                mix,
            } => Self::Phaser(PhaserFx::new(sample_rate, *rate_hz, *depth, *feedback, *mix)),
            FxSpec::Chorus {
                rate_hz,
                depth,
                mix,
            } => Self::Chorus(ChorusFx::new(sample_rate, *rate_hz, *depth, *mix)),
            FxSpec::Eq {
                low_db,
                low_hz,
                mid_db,
                mid_hz,
                mid_q,
                high_db,
                high_hz,
            } => Self::Eq(Eq3BandFx::new(
                sample_rate,
                *low_db,
                *low_hz,
                *mid_db,
                *mid_hz,
                *mid_q,
                *high_db,
                *high_hz,
            )),
            FxSpec::Delay(p) => Self::Delay(StereoDelayFx::new(sample_rate, bpm, p.clone())),
            FxSpec::Reverb(p) => Self::Reverb(ShimmerReverbFx::new(sample_rate, p.clone())),
            FxSpec::Compressor {
                threshold_db,
                ratio,
                attack_ms,
                release_ms,
                makeup_db,
            } => Self::Compressor(CompressorFx::new(
                sample_rate,
                *threshold_db,
                *ratio,
                *attack_ms,
                *release_ms,
                *makeup_db,
            )),
            FxSpec::Limiter { ceiling_db } => Self::Limiter(LimiterFx::new(sample_rate, *ceiling_db)),
            FxSpec::StereoWidth { width } => Self::StereoWidth { width: *width },
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        match self {
            Self::HyperDimension(fx) => fx.process(l, r),
            Self::Distortion(fx) => fx.process(l, r),
            Self::Phaser(fx) => fx.process(l, r),
            Self::Chorus(fx) => fx.process(l, r),
            Self::Eq(fx) => fx.process(l, r),
            Self::Delay(fx) => fx.process(l, r),
            Self::Reverb(fx) => fx.process(l, r),
            Self::Compressor(fx) => fx.process(l, r),
            Self::Limiter(fx) => fx.process(l, r),
            Self::StereoWidth { width } => {
                let mid = 0.5 * (l + r);
                let side = 0.5 * (l - r) * *width;
                (mid + side, mid - side)
            }
        }
    }
}

pub struct FxRack {
    nodes: Vec<FxNode>,
}

impl FxRack {
    pub fn from_specs(specs: &[FxSpec], sample_rate: f32, bpm: f32) -> Self {
        let nodes = specs
            .iter()
            .map(|s| FxNode::from_spec(s, sample_rate, bpm))
            .collect();
        Self { nodes }
    }

    #[inline]
    pub fn process(&mut self, mut l: f32, mut r: f32) -> (f32, f32) {
        for n in self.nodes.iter_mut() {
            (l, r) = n.process(l, r);
        }
        (l, r)
    }
}

/// Serum-style Hyper/Dimension (4 modulated micro-delays + stereo Haas dimension)
pub struct HyperDimensionFx {
    buf_l: Vec<f32>,
    buf_r: Vec<f32>,
    idx: usize,
    phases: [f32; 4],
    sr: f32,
    mix: f32,
    detune: f32,
    size: f32,
}

impl HyperDimensionFx {
    pub fn new(sr: f32, mix: f32, detune: f32, size: f32) -> Self {
        let len = (sr * 0.06) as usize + 16;
        Self {
            buf_l: vec![0.0; len],
            buf_r: vec![0.0; len],
            idx: 0,
            phases: [0.0, 0.25, 0.5, 0.75],
            sr,
            mix: mix.clamp(0.0, 1.0),
            detune: detune.clamp(0.0, 1.0),
            size: size.clamp(0.05, 1.0),
        }
    }

    #[inline]
    fn read_delay(buf: &[f32], idx: usize, delay: f32) -> f32 {
        let n = buf.len();
        let pos = (idx as f32 - delay).rem_euclid(n as f32);
        let i0 = pos as usize % n;
        let i1 = (i0 + 1) % n;
        let frac = pos - pos.floor();
        buf[i0] * (1.0 - frac) + buf[i1] * frac
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        self.buf_l[self.idx] = l;
        self.buf_r[self.idx] = r;

        let rates = [0.65_f32, 0.92, 1.27, 1.63];
        let mut wl = 0.0;
        let mut wr = 0.0;
        for i in 0..4 {
            let lfo = (self.phases[i] * TAU).sin();
            self.phases[i] = (self.phases[i] + rates[i] * (0.5 + self.detune * 2.0) / self.sr) % 1.0;
            let base_ms = 5.0 + self.size * 14.0 + i as f32 * 2.3;
            let mod_ms = (base_ms + lfo * (1.2 + self.detune * 4.5)).max(1.0);
            let d = (mod_ms * 0.001 * self.sr).min((self.buf_l.len() - 2) as f32);
            if i % 2 == 0 {
                wl += Self::read_delay(&self.buf_l, self.idx, d);
                wr += Self::read_delay(&self.buf_r, self.idx, d * 1.13);
            } else {
                wl += Self::read_delay(&self.buf_r, self.idx, d * 1.07);
                wr += Self::read_delay(&self.buf_l, self.idx, d);
            }
        }
        wl *= 0.25;
        wr *= 0.25;
        self.idx = (self.idx + 1) % self.buf_l.len();

        let m = self.mix;
        (l * (1.0 - m) + wl * m, r * (1.0 - m) + wr * m)
    }
}

pub struct DistortionFx {
    mode: String,
    drive: f32,
    mix: f32,
    lp_a: f32,
    lp_l: f32,
    lp_r: f32,
    hold_l: f32,
    hold_r: f32,
    hold_ctr: f32,
}

impl DistortionFx {
    pub fn new(sr: f32, mode: &str, drive: f32, mix: f32, tone_hz: f32) -> Self {
        let hz = tone_hz.clamp(200.0, sr * 0.48);
        let lp_a = (-TAU * hz / sr).exp();
        Self {
            mode: mode.to_string(),
            drive: drive.clamp(0.0, 1.0),
            mix: mix.clamp(0.0, 1.0),
            lp_a,
            lp_l: 0.0,
            lp_r: 0.0,
            hold_l: 0.0,
            hold_r: 0.0,
            hold_ctr: 0.0,
        }
    }

    #[inline]
    fn shape(&self, x: f32) -> f32 {
        let g = 1.0 + self.drive * 18.0;
        let gx = x * g;
        match self.mode.as_str() {
            "hard_clip" => gx.clamp(-1.0, 1.0),
            "tube" => {
                // Asymmetric warm tube saturation
                let asym = gx + 0.15 * self.drive;
                asym.tanh() - (0.15 * self.drive).tanh()
            }
            "fold" => (gx * 1.4).sin(),
            "rectify" => (gx.abs() * 2.0 - 1.0).tanh(),
            "bitcrush" => {
                let bits = (12.0 - self.drive * 9.0).max(2.0);
                let levels = 2.0_f32.powf(bits);
                (x * levels).round() / levels
            }
            _ => gx.tanh(),
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let (wl, wr) = if self.mode == "bitcrush" {
            let downsample = 1.0 + self.drive * 18.0;
            self.hold_ctr += 1.0;
            if self.hold_ctr >= downsample {
                self.hold_ctr -= downsample;
                self.hold_l = self.shape(l);
                self.hold_r = self.shape(r);
            }
            (self.hold_l, self.hold_r)
        } else {
            (self.shape(l), self.shape(r))
        };

        self.lp_l = self.lp_l * self.lp_a + wl * (1.0 - self.lp_a);
        self.lp_r = self.lp_r * self.lp_a + wr * (1.0 - self.lp_a);
        let m = self.mix;
        (l * (1.0 - m) + self.lp_l * m, r * (1.0 - m) + self.lp_r * m)
    }
}

/// 4-Stage Allpass Stereo Phaser
pub struct PhaserFx {
    sr: f32,
    rate_hz: f32,
    depth: f32,
    feedback: f32,
    mix: f32,
    phase: f32,
    ap_l: [f32; 4],
    ap_r: [f32; 4],
    fb_l: f32,
    fb_r: f32,
}

impl PhaserFx {
    pub fn new(sr: f32, rate_hz: f32, depth: f32, feedback: f32, mix: f32) -> Self {
        Self {
            sr,
            rate_hz,
            depth: depth.clamp(0.0, 1.0),
            feedback: feedback.clamp(-0.9, 0.9),
            mix: mix.clamp(0.0, 1.0),
            phase: 0.0,
            ap_l: [0.0; 4],
            ap_r: [0.0; 4],
            fb_l: 0.0,
            fb_r: 0.0,
        }
    }

    #[inline]
    fn allpass(x: f32, z: &mut f32, a: f32) -> f32 {
        let y = -x * a + *z;
        *z = x + y * a;
        y
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let lfo_l = 0.5 + 0.5 * (self.phase * TAU).sin();
        let lfo_r = 0.5 + 0.5 * ((self.phase + 0.25) * TAU).sin();
        self.phase = (self.phase + self.rate_hz / self.sr) % 1.0;

        let f_l = 220.0 + lfo_l * self.depth * 2400.0;
        let f_r = 220.0 + lfo_r * self.depth * 2400.0;
        let a_l = ((PI * f_l / self.sr).tan() - 1.0) / ((PI * f_l / self.sr).tan() + 1.0);
        let a_r = ((PI * f_r / self.sr).tan() - 1.0) / ((PI * f_r / self.sr).tan() + 1.0);

        let mut xl = l + self.fb_l * self.feedback;
        let mut xr = r + self.fb_r * self.feedback;
        for i in 0..4 {
            xl = Self::allpass(xl, &mut self.ap_l[i], a_l);
            xr = Self::allpass(xr, &mut self.ap_r[i], a_r);
        }
        self.fb_l = xl.tanh();
        self.fb_r = xr.tanh();
        let m = self.mix;
        (l * (1.0 - m) + xl * m, r * (1.0 - m) + xr * m)
    }
}

pub struct ChorusFx {
    buf_l: Vec<f32>,
    buf_r: Vec<f32>,
    idx: usize,
    phase: f32,
    sr: f32,
    rate_hz: f32,
    depth: f32,
    mix: f32,
}

impl ChorusFx {
    pub fn new(sr: f32, rate_hz: f32, depth: f32, mix: f32) -> Self {
        let len = (sr * 0.05) as usize + 16;
        Self {
            buf_l: vec![0.0; len],
            buf_r: vec![0.0; len],
            idx: 0,
            phase: 0.0,
            sr,
            rate_hz,
            depth: depth.clamp(0.0, 1.0),
            mix: mix.clamp(0.0, 1.0),
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        self.buf_l[self.idx] = l;
        self.buf_r[self.idx] = r;
        let d_l = ((12.0 + (self.phase * TAU).sin() * 7.0 * self.depth) * 0.001 * self.sr)
            .clamp(1.0, (self.buf_l.len() - 2) as f32);
        let d_r = ((12.0 + ((self.phase + 0.5) * TAU).sin() * 7.0 * self.depth) * 0.001 * self.sr)
            .clamp(1.0, (self.buf_r.len() - 2) as f32);
        let wl = HyperDimensionFx::read_delay(&self.buf_l, self.idx, d_l);
        let wr = HyperDimensionFx::read_delay(&self.buf_r, self.idx, d_r);
        self.idx = (self.idx + 1) % self.buf_l.len();
        self.phase = (self.phase + self.rate_hz / self.sr) % 1.0;
        let m = self.mix;
        (l * (1.0 - m) + wl * m, r * (1.0 - m) + wr * m)
    }
}

#[derive(Clone, Copy)]
struct Biquad {
    b0: f32,
    b1: f32,
    b2: f32,
    a1: f32,
    a2: f32,
    x1: f32,
    x2: f32,
    y1: f32,
    y2: f32,
}

impl Biquad {
    fn identity() -> Self {
        Self {
            b0: 1.0,
            b1: 0.0,
            b2: 0.0,
            a1: 0.0,
            a2: 0.0,
            x1: 0.0,
            x2: 0.0,
            y1: 0.0,
            y2: 0.0,
        }
    }

    fn low_shelf(sr: f32, freq: f32, gain_db: f32) -> Self {
        if gain_db.abs() < 0.05 {
            return Self::identity();
        }
        let a = 10.0_f32.powf(gain_db / 40.0);
        let w0 = TAU * freq.clamp(20.0, sr * 0.45) / sr;
        let cw = w0.cos();
        let sw = w0.sin();
        let alpha = sw * 0.5 * (2.0_f32).sqrt();
        let sq = 2.0 * a.sqrt() * alpha;
        let a0 = (a + 1.0) + (a - 1.0) * cw + sq;
        Self {
            b0: (a * ((a + 1.0) - (a - 1.0) * cw + sq)) / a0,
            b1: (2.0 * a * ((a - 1.0) - (a + 1.0) * cw)) / a0,
            b2: (a * ((a + 1.0) - (a - 1.0) * cw - sq)) / a0,
            a1: (-2.0 * ((a - 1.0) + (a + 1.0) * cw)) / a0,
            a2: ((a + 1.0) + (a - 1.0) * cw - sq) / a0,
            x1: 0.0,
            x2: 0.0,
            y1: 0.0,
            y2: 0.0,
        }
    }

    fn peaking(sr: f32, freq: f32, q: f32, gain_db: f32) -> Self {
        if gain_db.abs() < 0.05 {
            return Self::identity();
        }
        let a = 10.0_f32.powf(gain_db / 40.0);
        let w0 = TAU * freq.clamp(20.0, sr * 0.45) / sr;
        let cw = w0.cos();
        let alpha = w0.sin() / (2.0 * q.clamp(0.2, 12.0));
        let a0 = 1.0 + alpha / a;
        Self {
            b0: (1.0 + alpha * a) / a0,
            b1: (-2.0 * cw) / a0,
            b2: (1.0 - alpha * a) / a0,
            a1: (-2.0 * cw) / a0,
            a2: (1.0 - alpha / a) / a0,
            x1: 0.0,
            x2: 0.0,
            y1: 0.0,
            y2: 0.0,
        }
    }

    fn high_shelf(sr: f32, freq: f32, gain_db: f32) -> Self {
        if gain_db.abs() < 0.05 {
            return Self::identity();
        }
        let a = 10.0_f32.powf(gain_db / 40.0);
        let w0 = TAU * freq.clamp(20.0, sr * 0.45) / sr;
        let cw = w0.cos();
        let sw = w0.sin();
        let alpha = sw * 0.5 * (2.0_f32).sqrt();
        let sq = 2.0 * a.sqrt() * alpha;
        let a0 = (a + 1.0) - (a - 1.0) * cw + sq;
        Self {
            b0: (a * ((a + 1.0) + (a - 1.0) * cw + sq)) / a0,
            b1: (-2.0 * a * ((a - 1.0) + (a + 1.0) * cw)) / a0,
            b2: (a * ((a + 1.0) + (a - 1.0) * cw - sq)) / a0,
            a1: (2.0 * ((a - 1.0) - (a + 1.0) * cw)) / a0,
            a2: ((a + 1.0) - (a - 1.0) * cw - sq) / a0,
            x1: 0.0,
            x2: 0.0,
            y1: 0.0,
            y2: 0.0,
        }
    }

    #[inline]
    fn process(&mut self, x: f32) -> f32 {
        let y = self.b0 * x + self.b1 * self.x1 + self.b2 * self.x2
            - self.a1 * self.y1
            - self.a2 * self.y2;
        self.x2 = self.x1;
        self.x1 = x;
        self.y2 = self.y1;
        self.y1 = y;
        y
    }
}

pub struct Eq3BandFx {
    low_l: Biquad,
    low_r: Biquad,
    mid_l: Biquad,
    mid_r: Biquad,
    high_l: Biquad,
    high_r: Biquad,
}

impl Eq3BandFx {
    #[allow(clippy::too_many_arguments)]
    pub fn new(
        sr: f32,
        low_db: f32,
        low_hz: f32,
        mid_db: f32,
        mid_hz: f32,
        mid_q: f32,
        high_db: f32,
        high_hz: f32,
    ) -> Self {
        let low = Biquad::low_shelf(sr, low_hz, low_db);
        let mid = Biquad::peaking(sr, mid_hz, mid_q, mid_db);
        let high = Biquad::high_shelf(sr, high_hz, high_db);
        Self {
            low_l: low,
            low_r: low,
            mid_l: mid,
            mid_r: mid,
            high_l: high,
            high_r: high,
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let ol = self.high_l.process(self.mid_l.process(self.low_l.process(l)));
        let or = self.high_r.process(self.mid_r.process(self.low_r.process(r)));
        (ol, or)
    }
}

pub struct StereoDelayFx {
    buf_l: Vec<f32>,
    buf_r: Vec<f32>,
    idx_l: usize,
    idx_r: usize,
    feedback: f32,
    ping_pong: bool,
    lp_a: f32,
    lp_l: f32,
    lp_r: f32,
    mix: f32,
}

impl StereoDelayFx {
    pub fn new(sr: f32, bpm: f32, p: DelayParams) -> Self {
        let sec_per_beat = 60.0 / bpm.max(20.0);
        let t_l = p
            .sync_beats_l
            .map(|b| b * sec_per_beat)
            .unwrap_or(p.time_l_ms * 0.001)
            .clamp(0.005, 4.0);
        let t_r = p
            .sync_beats_r
            .map(|b| b * sec_per_beat)
            .unwrap_or(p.time_r_ms * 0.001)
            .clamp(0.005, 4.0);
        let len_l = ((t_l * sr) as usize).max(16);
        let len_r = ((t_r * sr) as usize).max(16);
        let lp_a = (-TAU * p.lowpass_hz.clamp(200.0, sr * 0.45) / sr).exp();
        Self {
            buf_l: vec![0.0; len_l],
            buf_r: vec![0.0; len_r],
            idx_l: 0,
            idx_r: 0,
            feedback: p.feedback.clamp(0.0, 0.94),
            ping_pong: p.ping_pong,
            lp_a,
            lp_l: 0.0,
            lp_r: 0.0,
            mix: p.mix.clamp(0.0, 1.0),
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let dl = self.buf_l[self.idx_l];
        let dr = self.buf_r[self.idx_r];
        self.lp_l = self.lp_l * self.lp_a + dl * (1.0 - self.lp_a);
        self.lp_r = self.lp_r * self.lp_a + dr * (1.0 - self.lp_a);

        if self.ping_pong {
            self.buf_l[self.idx_l] = (l + self.lp_r * self.feedback).tanh();
            self.buf_r[self.idx_r] = (r + self.lp_l * self.feedback).tanh();
        } else {
            self.buf_l[self.idx_l] = (l + self.lp_l * self.feedback).tanh();
            self.buf_r[self.idx_r] = (r + self.lp_r * self.feedback).tanh();
        }

        self.idx_l = (self.idx_l + 1) % self.buf_l.len();
        self.idx_r = (self.idx_r + 1) % self.buf_r.len();

        let m = self.mix;
        (l * (1.0 - m) + self.lp_l * m, r * (1.0 - m) + self.lp_r * m)
    }
}

/// Lush Algorithmic Freeverb + Omnisphere-style Octave-Up Shimmer Feedback!
pub struct ShimmerReverbFx {
    combs_l: Vec<CombFilter>,
    combs_r: Vec<CombFilter>,
    allpass_l: Vec<AllpassFilter>,
    allpass_r: Vec<AllpassFilter>,
    predelay_l: Vec<f32>,
    predelay_r: Vec<f32>,
    pd_idx: usize,
    // Dual-head octave-up pitch shifter for Shimmer feedback
    shim_buf: Vec<f32>,
    shim_w: usize,
    shim_r1: f32,
    shim_r2: f32,
    shim_fb: f32,
    // DC / sub-bass blocker in reverb & shimmer feedback paths
    dc_in_x: f32,
    dc_in_y: f32,
    dc_out_lx: f32,
    dc_out_ly: f32,
    dc_out_rx: f32,
    dc_out_ry: f32,
    dc_a: f32,
    shimmer: f32,
    mix: f32,
    width: f32,
}

struct CombFilter {
    buf: Vec<f32>,
    idx: usize,
    filter_store: f32,
    feedback: f32,
    damp1: f32,
    damp2: f32,
}

impl CombFilter {
    fn new(len: usize, feedback: f32, damp: f32) -> Self {
        Self {
            buf: vec![0.0; len.max(16)],
            idx: 0,
            filter_store: 0.0,
            feedback,
            damp1: damp,
            damp2: 1.0 - damp,
        }
    }

    #[inline]
    fn process(&mut self, input: f32) -> f32 {
        let out = self.buf[self.idx];
        self.filter_store = out * self.damp2 + self.filter_store * self.damp1;
        self.buf[self.idx] = input + self.filter_store * self.feedback;
        self.idx = (self.idx + 1) % self.buf.len();
        out
    }
}

struct AllpassFilter {
    buf: Vec<f32>,
    idx: usize,
}

impl AllpassFilter {
    fn new(len: usize) -> Self {
        Self {
            buf: vec![0.0; len.max(8)],
            idx: 0,
        }
    }

    #[inline]
    fn process(&mut self, input: f32) -> f32 {
        let bufout = self.buf[self.idx];
        let out = -input + bufout;
        self.buf[self.idx] = input + bufout * 0.5;
        self.idx = (self.idx + 1) % self.buf.len();
        out
    }
}

impl ShimmerReverbFx {
    pub fn new(sr: f32, p: ReverbParams) -> Self {
        let scale = sr / 44100.0;
        const COMB_TUNING: [usize; 8] = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617];
        const AP_TUNING: [usize; 4] = [556, 441, 341, 225];
        const STEREO_SPREAD: usize = 23;

        let fb = 0.72 + p.size.clamp(0.0, 1.0) * 0.255;
        let damp = p.damping.clamp(0.0, 0.95) * 0.6;

        let combs_l = COMB_TUNING
            .iter()
            .map(|&n| CombFilter::new((n as f32 * scale) as usize, fb, damp))
            .collect();
        let combs_r = COMB_TUNING
            .iter()
            .map(|&n| CombFilter::new(((n + STEREO_SPREAD) as f32 * scale) as usize, fb, damp))
            .collect();
        let allpass_l = AP_TUNING
            .iter()
            .map(|&n| AllpassFilter::new((n as f32 * scale) as usize))
            .collect();
        let allpass_r = AP_TUNING
            .iter()
            .map(|&n| AllpassFilter::new(((n + STEREO_SPREAD) as f32 * scale) as usize))
            .collect();

        let pd_len = ((p.pre_delay_ms * 0.001 * sr) as usize).max(1);
        let shim_len = ((0.06 * sr) as usize).max(256);
        let dc_a = (-TAU * 110.0 / sr).exp();

        Self {
            combs_l,
            combs_r,
            allpass_l,
            allpass_r,
            predelay_l: vec![0.0; pd_len],
            predelay_r: vec![0.0; pd_len],
            pd_idx: 0,
            shim_buf: vec![0.0; shim_len],
            shim_w: 0,
            shim_r1: 0.0,
            shim_r2: (shim_len / 2) as f32,
            shim_fb: 0.0,
            dc_in_x: 0.0,
            dc_in_y: 0.0,
            dc_out_lx: 0.0,
            dc_out_ly: 0.0,
            dc_out_rx: 0.0,
            dc_out_ry: 0.0,
            dc_a,
            shimmer: p.shimmer.clamp(0.0, 0.65),
            mix: p.mix.clamp(0.0, 1.0),
            width: p.width.clamp(0.0, 1.5),
        }
    }

    #[inline]
    fn shimmer_octave_up(&mut self, mono_in: f32) -> f32 {
        let n = self.shim_buf.len();
        self.shim_buf[self.shim_w] = mono_in;
        self.shim_w = (self.shim_w + 1) % n;

        // Two crossfaded read heads advancing at 2.0x speed (+12 semitones)
        let n_f = n as f32;
        let read_sample = |pos: f32, buf: &[f32]| {
            let p = pos.rem_euclid(n_f);
            let i0 = p as usize % n;
            let i1 = (i0 + 1) % n;
            let frac = p - p.floor();
            buf[i0] * (1.0 - frac) + buf[i1] * frac
        };

        let d1 = (self.shim_w as f32 - self.shim_r1).rem_euclid(n_f) / n_f;
        let d2 = (self.shim_w as f32 - self.shim_r2).rem_euclid(n_f) / n_f;
        let w1 = 0.5 * (1.0 - (TAU * d1).cos());
        let w2 = 0.5 * (1.0 - (TAU * d2).cos());

        let s = read_sample(self.shim_r1, &self.shim_buf) * w1
            + read_sample(self.shim_r2, &self.shim_buf) * w2;
        self.shim_r1 = (self.shim_r1 + 2.0).rem_euclid(n_f);
        self.shim_r2 = (self.shim_r2 + 2.0).rem_euclid(n_f);
        s
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let pd_l = self.predelay_l[self.pd_idx];
        let pd_r = self.predelay_r[self.pd_idx];
        self.predelay_l[self.pd_idx] = l;
        self.predelay_r[self.pd_idx] = r;
        self.pd_idx = (self.pd_idx + 1) % self.predelay_l.len();

        let raw_mono = (pd_l + pd_r) * 0.5;
        // Highpass input at ~110Hz so DC & sub-mud never accumulate in comb tank
        self.dc_in_y = self.dc_a * (self.dc_in_y + raw_mono - self.dc_in_x);
        self.dc_in_x = raw_mono;

        // Safe shimmer injection scaled identically to Freeverb fixed gain (loop gain strictly < 0.7)
        let mono = (self.dc_in_y + self.shim_fb * self.shimmer * 0.42) * 0.025;
        let mut out_l = 0.0;
        let mut out_r = 0.0;
        for c in self.combs_l.iter_mut() {
            out_l += c.process(mono);
        }
        for c in self.combs_r.iter_mut() {
            out_r += c.process(mono);
        }
        for a in self.allpass_l.iter_mut() {
            out_l = a.process(out_l);
        }
        for a in self.allpass_r.iter_mut() {
            out_r = a.process(out_r);
        }

        // DC-block reverb tank outputs
        self.dc_out_ly = self.dc_a * (self.dc_out_ly + out_l - self.dc_out_lx);
        self.dc_out_lx = out_l;
        self.dc_out_ry = self.dc_a * (self.dc_out_ry + out_r - self.dc_out_rx);
        self.dc_out_rx = out_r;
        out_l = (self.dc_out_ly * 0.65).tanh();
        out_r = (self.dc_out_ry * 0.65).tanh();

        if self.shimmer > 0.001 {
            self.shim_fb = self.shimmer_octave_up((out_l + out_r) * 0.5).tanh();
        }

        let wet1 = 0.5 * (self.width + 1.0);
        let wet2 = 0.5 * (1.0 - self.width);
        let wl = out_l * wet1 + out_r * wet2;
        let wr = out_r * wet1 + out_l * wet2;

        let m = self.mix;
        (l * (1.0 - m) + wl * m, r * (1.0 - m) + wr * m)
    }
}

pub struct CompressorFx {
    threshold_db: f32,
    ratio: f32,
    attack_c: f32,
    release_c: f32,
    makeup: f32,
    env: f32,
}

impl CompressorFx {
    pub fn new(
        sr: f32,
        threshold_db: f32,
        ratio: f32,
        attack_ms: f32,
        release_ms: f32,
        makeup_db: f32,
    ) -> Self {
        Self {
            threshold_db,
            ratio: ratio.max(1.0),
            attack_c: (-1.0 / (attack_ms.max(0.1) * 0.001 * sr)).exp(),
            release_c: (-1.0 / (release_ms.max(1.0) * 0.001 * sr)).exp(),
            makeup: db_to_gain(makeup_db),
            env: 0.0,
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let det = l.abs().max(r.abs());
        let c = if det > self.env {
            self.attack_c
        } else {
            self.release_c
        };
        self.env = self.env * c + det * (1.0 - c);
        let env_db = gain_to_db(self.env);
        let gr_db = if env_db > self.threshold_db {
            (self.threshold_db - env_db) * (1.0 - 1.0 / self.ratio)
        } else {
            0.0
        };
        let gain = db_to_gain(gr_db) * self.makeup;
        (l * gain, r * gain)
    }
}

pub struct LimiterFx {
    ceiling: f32,
    release_c: f32,
    gain: f32,
}

impl LimiterFx {
    pub fn new(sr: f32, ceiling_db: f32) -> Self {
        Self {
            ceiling: db_to_gain(ceiling_db.min(-0.05)),
            release_c: (-1.0 / (0.06 * sr)).exp(),
            gain: 1.0,
        }
    }

    #[inline]
    pub fn process(&mut self, l: f32, r: f32) -> (f32, f32) {
        let peak = l.abs().max(r.abs());
        let desired = if peak > self.ceiling {
            self.ceiling / peak
        } else {
            1.0
        };
        if desired < self.gain {
            self.gain = desired;
        } else {
            self.gain = self.gain * self.release_c + desired * (1.0 - self.release_c);
        }
        (
            (l * self.gain).clamp(-self.ceiling, self.ceiling),
            (r * self.gain).clamp(-self.ceiling, self.ceiling),
        )
    }
}
