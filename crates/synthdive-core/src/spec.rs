use serde::{Deserialize, Serialize};

fn default_sample_rate() -> u32 {
    44100
}
fn default_bpm() -> f32 {
    120.0
}
fn default_one() -> f32 {
    1.0
}
fn default_half() -> f32 {
    0.5
}
fn default_true() -> bool {
    true
}
fn default_cutoff() -> f32 {
    12000.0
}
fn default_polyphony() -> usize {
    16
}
fn default_unison_voices() -> usize {
    1
}
fn default_unison_detune() -> f32 {
    0.15
}
fn default_unison_blend() -> f32 {
    0.75
}
fn default_unison_spread() -> f32 {
    0.8
}
fn default_grain_size() -> f32 {
    80.0
}
fn default_grain_density() -> f32 {
    14.0
}
fn default_root_note() -> f32 {
    60.0
}
fn default_wavetable() -> String {
    "basic_shapes".to_string()
}
fn default_attack() -> f32 {
    0.005
}
fn default_decay() -> f32 {
    0.25
}
fn default_sustain() -> f32 {
    0.7
}
fn default_release() -> f32 {
    0.2
}
fn default_lfo_rate() -> f32 {
    2.0
}
fn default_velocity() -> f32 {
    0.85
}
fn default_seed() -> u64 {
    42
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProjectSpec {
    #[serde(default = "default_sample_rate")]
    pub sample_rate: u32,
    #[serde(default = "default_bpm")]
    pub bpm: f32,
    #[serde(default)]
    pub duration_beats: Option<f32>,
    #[serde(default)]
    pub duration_sec: Option<f32>,
    #[serde(default)]
    pub tail_sec: f32,
    /// Wraps audio tail back onto the start for seamless game BGM loops.
    #[serde(default)]
    pub loop_seamless: bool,
    /// Optional target integrated LUFS (e.g., -14.0 for BGM, -10.0 for SFX).
    #[serde(default)]
    pub target_lufs: Option<f32>,
    #[serde(default = "default_seed")]
    pub seed: u64,
    #[serde(default)]
    pub tracks: Vec<TrackSpec>,
    #[serde(default)]
    pub master_fx: Vec<FxSpec>,
    #[serde(default)]
    pub send_reverb: Option<ReverbParams>,
    #[serde(default)]
    pub send_delay: Option<DelayParams>,
}

impl Default for ProjectSpec {
    fn default() -> Self {
        Self {
            sample_rate: 44100,
            bpm: 120.0,
            duration_beats: Some(8.0),
            duration_sec: None,
            tail_sec: 1.5,
            loop_seamless: false,
            target_lufs: Some(-14.0),
            seed: 42,
            tracks: Vec::new(),
            master_fx: Vec::new(),
            send_reverb: None,
            send_delay: None,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TrackSpec {
    pub name: String,
    #[serde(default)]
    pub preset: Option<String>,
    #[serde(default)]
    pub patch: Option<PatchSpec>,
    #[serde(default)]
    pub volume_db: f32,
    #[serde(default)]
    pub pan: f32,
    #[serde(default)]
    pub mute: bool,
    #[serde(default)]
    pub solo: bool,
    #[serde(default)]
    pub send_reverb: f32,
    #[serde(default)]
    pub send_delay: f32,
    #[serde(default)]
    pub sidechain_from: Option<String>,
    #[serde(default)]
    pub sidechain_depth: f32,
    #[serde(default)]
    pub notes: Vec<NoteEvent>,
    #[serde(default)]
    pub automations: Vec<AutomationLane>,
    #[serde(default)]
    pub fx: Vec<FxSpec>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NoteEvent {
    pub start_beat: f32,
    pub duration_beat: f32,
    pub midi_note: f32,
    #[serde(default = "default_velocity")]
    pub velocity: f32,
    /// Optional ending MIDI note for smooth pitch sweep (SFX lasers, kicks, risers).
    #[serde(default)]
    pub pitch_end: Option<f32>,
    /// Optional sample slice range (0.0..1.0) overriding granular/sampler start/end.
    #[serde(default)]
    pub slice_start: Option<f32>,
    #[serde(default)]
    pub slice_end: Option<f32>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AutomationLane {
    pub target: String,
    pub points: Vec<AutomationPoint>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AutomationPoint {
    pub beat: f32,
    pub value: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PatchSpec {
    #[serde(default)]
    pub name: String,
    #[serde(default)]
    pub category: String,
    #[serde(default)]
    pub osc_a: WavetableOscSpec,
    #[serde(default = "WavetableOscSpec::disabled")]
    pub osc_b: WavetableOscSpec,
    #[serde(default)]
    pub sub: SubOscSpec,
    #[serde(default)]
    pub noise: NoiseOscSpec,
    #[serde(default)]
    pub granular: GranularLayerSpec,
    #[serde(default)]
    pub fm: FmOperatorSpec,
    #[serde(default)]
    pub filter: FilterSpec,
    #[serde(default)]
    pub filter_2: Option<FilterSpec>,
    #[serde(default = "EnvelopeSpec::default_amp")]
    pub amp_env: EnvelopeSpec,
    #[serde(default = "EnvelopeSpec::default_mod")]
    pub env_2: EnvelopeSpec,
    #[serde(default = "EnvelopeSpec::default_mod")]
    pub env_3: EnvelopeSpec,
    #[serde(default)]
    pub lfo_1: LfoSpec,
    #[serde(default)]
    pub lfo_2: LfoSpec,
    #[serde(default)]
    pub lfo_3: LfoSpec,
    #[serde(default)]
    pub mod_matrix: Vec<ModRoute>,
    #[serde(default)]
    pub macros: [f32; 4],
    #[serde(default = "default_polyphony")]
    pub polyphony: usize,
    #[serde(default)]
    pub glide_ms: f32,
    #[serde(default = "default_one")]
    pub gain: f32,
    #[serde(default)]
    pub fx: Vec<FxSpec>,
}

impl Default for PatchSpec {
    fn default() -> Self {
        Self {
            name: "Init".to_string(),
            category: "synth".to_string(),
            osc_a: WavetableOscSpec::default(),
            osc_b: WavetableOscSpec::disabled(),
            sub: SubOscSpec::default(),
            noise: NoiseOscSpec::default(),
            granular: GranularLayerSpec::default(),
            fm: FmOperatorSpec::default(),
            filter: FilterSpec::default(),
            filter_2: None,
            amp_env: EnvelopeSpec::default_amp(),
            env_2: EnvelopeSpec::default_mod(),
            env_3: EnvelopeSpec::default_mod(),
            lfo_1: LfoSpec::default(),
            lfo_2: LfoSpec::default(),
            lfo_3: LfoSpec::default(),
            mod_matrix: Vec::new(),
            macros: [0.0; 4],
            polyphony: 16,
            glide_ms: 0.0,
            gain: 0.8,
            fx: Vec::new(),
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum WarpMode {
    #[default]
    None,
    BendPlus,
    BendMinus,
    BendPm,
    Sync,
    Pwm,
    FmFromB,
    AmFromB,
    Quantize,
    Mirror,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct WavetableOscSpec {
    #[serde(default = "default_true")]
    pub enabled: bool,
    #[serde(default = "default_wavetable")]
    pub wavetable: String,
    /// Wavetable morph position (0.0 .. 1.0)
    #[serde(default)]
    pub wt_pos: f32,
    #[serde(default)]
    pub warp_mode: WarpMode,
    #[serde(default)]
    pub warp_amount: f32,
    #[serde(default = "default_unison_voices")]
    pub unison_voices: usize,
    /// Detune depth in semitones (0.0 .. 1.0)
    #[serde(default = "default_unison_detune")]
    pub unison_detune: f32,
    #[serde(default = "default_unison_blend")]
    pub unison_blend: f32,
    #[serde(default = "default_unison_spread")]
    pub unison_spread: f32,
    #[serde(default)]
    pub octave: i32,
    #[serde(default)]
    pub semitone: i32,
    #[serde(default)]
    pub fine_cents: f32,
    #[serde(default)]
    pub phase: f32,
    #[serde(default = "default_half")]
    pub phase_rand: f32,
    #[serde(default = "default_one")]
    pub level: f32,
    #[serde(default)]
    pub pan: f32,
}

impl Default for WavetableOscSpec {
    fn default() -> Self {
        Self {
            enabled: true,
            wavetable: "basic_shapes".to_string(),
            wt_pos: 0.0,
            warp_mode: WarpMode::None,
            warp_amount: 0.0,
            unison_voices: 1,
            unison_detune: 0.15,
            unison_blend: 0.75,
            unison_spread: 0.8,
            octave: 0,
            semitone: 0,
            fine_cents: 0.0,
            phase: 0.0,
            phase_rand: 0.5,
            level: 0.8,
            pan: 0.0,
        }
    }
}

impl WavetableOscSpec {
    pub fn disabled() -> Self {
        Self {
            enabled: false,
            ..Self::default()
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum BasicWave {
    #[default]
    Sine,
    Triangle,
    Saw,
    Square,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SubOscSpec {
    #[serde(default)]
    pub enabled: bool,
    #[serde(default)]
    pub wave: BasicWave,
    #[serde(default = "default_sub_octave")]
    pub octave: i32,
    #[serde(default = "default_half")]
    pub level: f32,
    #[serde(default)]
    pub direct_out: bool,
}

fn default_sub_octave() -> i32 {
    -1
}

impl Default for SubOscSpec {
    fn default() -> Self {
        Self {
            enabled: false,
            wave: BasicWave::Sine,
            octave: -1,
            level: 0.5,
            direct_out: false,
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum NoiseType {
    #[default]
    White,
    Pink,
    Brown,
    Metallic,
    Crackle,
    Breath,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NoiseOscSpec {
    #[serde(default)]
    pub enabled: bool,
    #[serde(default)]
    pub noise_type: NoiseType,
    #[serde(default)]
    pub sample_path: Option<String>,
    #[serde(default = "default_half")]
    pub level: f32,
    #[serde(default = "default_cutoff")]
    pub lowpass_hz: f32,
    #[serde(default)]
    pub highpass_hz: f32,
    #[serde(default)]
    pub pitch_semitones: f32,
    #[serde(default)]
    pub one_shot: bool,
}

impl Default for NoiseOscSpec {
    fn default() -> Self {
        Self {
            enabled: false,
            noise_type: NoiseType::White,
            sample_path: None,
            level: 0.3,
            lowpass_hz: 16000.0,
            highpass_hz: 20.0,
            pitch_semitones: 0.0,
            one_shot: false,
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum GranularMode {
    #[default]
    Granular,
    Sampler,
    Slice,
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum GrainWindow {
    #[default]
    Hann,
    Tukey,
    Triangle,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GranularLayerSpec {
    #[serde(default)]
    pub enabled: bool,
    /// Path to WAV file (Splice / Freesound / local sample)
    #[serde(default)]
    pub sample_path: Option<String>,
    /// Procedural Omnisphere-style soundsource when no external WAV is given:
    /// "choir_pad", "glass_harp", "bowed_metal", "crystal_bell", "ethereal_strings", "dark_drone"
    #[serde(default)]
    pub soundsource: Option<String>,
    #[serde(default)]
    pub mode: GranularMode,
    /// Playback / grain read position (0.0 .. 1.0)
    #[serde(default = "default_half")]
    pub position: f32,
    /// Random grain position jitter (0.0 .. 1.0)
    #[serde(default = "default_unison_detune")]
    pub spray: f32,
    #[serde(default = "default_grain_size")]
    pub grain_size_ms: f32,
    #[serde(default = "default_grain_density")]
    pub density: f32,
    #[serde(default)]
    pub pitch_semitones: f32,
    /// Random pitch spread per grain in semitones
    #[serde(default)]
    pub pitch_jitter: f32,
    /// Probability (0.0 .. 1.0) that a grain plays in reverse
    #[serde(default)]
    pub reverse_prob: f32,
    #[serde(default)]
    pub window: GrainWindow,
    #[serde(default = "default_unison_spread")]
    pub stereo_spread: f32,
    #[serde(default = "default_one")]
    pub level: f32,
    #[serde(default)]
    pub pan: f32,
    #[serde(default = "default_root_note")]
    pub root_note: f32,
    #[serde(default)]
    pub slice_start: f32,
    #[serde(default = "default_one")]
    pub slice_end: f32,
    #[serde(default)]
    pub loop_sample: bool,
    /// If true, pitches sample relative to played MIDI note; if false, plays at original pitch (drums/SFX).
    #[serde(default = "default_true")]
    pub pitch_track: bool,
}

impl Default for GranularLayerSpec {
    fn default() -> Self {
        Self {
            enabled: false,
            sample_path: None,
            soundsource: None,
            mode: GranularMode::Granular,
            position: 0.25,
            spray: 0.15,
            grain_size_ms: 80.0,
            density: 14.0,
            pitch_semitones: 0.0,
            pitch_jitter: 0.0,
            reverse_prob: 0.0,
            window: GrainWindow::Hann,
            stereo_spread: 0.8,
            level: 0.8,
            pan: 0.0,
            root_note: 60.0,
            slice_start: 0.0,
            slice_end: 1.0,
            loop_sample: false,
            pitch_track: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FmOperatorSpec {
    #[serde(default)]
    pub enabled: bool,
    #[serde(default = "default_one")]
    pub carrier_ratio: f32,
    #[serde(default = "default_fm_mod_ratio")]
    pub mod_ratio: f32,
    /// Modulation index (0.0 .. 20.0)
    #[serde(default = "default_fm_index")]
    pub mod_index: f32,
    #[serde(default)]
    pub feedback: f32,
    #[serde(default = "default_decay")]
    pub mod_decay: f32,
    #[serde(default = "default_half")]
    pub level: f32,
    #[serde(default)]
    pub pan: f32,
}

fn default_fm_mod_ratio() -> f32 {
    2.0
}
fn default_fm_index() -> f32 {
    3.0
}

impl Default for FmOperatorSpec {
    fn default() -> Self {
        Self {
            enabled: false,
            carrier_ratio: 1.0,
            mod_ratio: 2.0,
            mod_index: 3.0,
            feedback: 0.0,
            mod_decay: 0.3,
            level: 0.6,
            pan: 0.0,
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum FilterType {
    #[default]
    Lp12,
    Lp24,
    Hp12,
    Hp24,
    Bp12,
    Notch,
    Ladder,
    Comb,
    Formant,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FilterSpec {
    #[serde(default = "default_true")]
    pub enabled: bool,
    #[serde(default)]
    pub filter_type: FilterType,
    #[serde(default = "default_cutoff")]
    pub cutoff_hz: f32,
    /// 0.0 .. 0.98
    #[serde(default)]
    pub resonance: f32,
    /// Pre-filter saturation drive (0.0 .. 1.0)
    #[serde(default)]
    pub drive: f32,
    #[serde(default)]
    pub key_track: f32,
    /// Vowel morph (0.0..1.0: A-E-I-O-U) for Formant filter
    #[serde(default)]
    pub formant_morph: f32,
    #[serde(default = "default_one")]
    pub mix: f32,
}

impl Default for FilterSpec {
    fn default() -> Self {
        Self {
            enabled: true,
            filter_type: FilterType::Lp24,
            cutoff_hz: 16000.0,
            resonance: 0.1,
            drive: 0.0,
            key_track: 0.0,
            formant_morph: 0.0,
            mix: 1.0,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EnvelopeSpec {
    #[serde(default)]
    pub delay: f32,
    #[serde(default = "default_attack")]
    pub attack: f32,
    #[serde(default)]
    pub hold: f32,
    #[serde(default = "default_decay")]
    pub decay: f32,
    #[serde(default = "default_sustain")]
    pub sustain: f32,
    #[serde(default = "default_release")]
    pub release: f32,
    /// Curve exponent for decay/release (>1 = snappier exponential)
    #[serde(default = "default_curve")]
    pub curve: f32,
}

fn default_curve() -> f32 {
    2.0
}

impl EnvelopeSpec {
    pub fn default_amp() -> Self {
        Self {
            delay: 0.0,
            attack: 0.005,
            hold: 0.0,
            decay: 0.2,
            sustain: 0.8,
            release: 0.15,
            curve: 2.0,
        }
    }
    pub fn default_mod() -> Self {
        Self {
            delay: 0.0,
            attack: 0.002,
            hold: 0.0,
            decay: 0.3,
            sustain: 0.0,
            release: 0.2,
            curve: 2.5,
        }
    }
}

#[derive(Debug, Clone, Copy, Serialize, Deserialize, PartialEq, Eq, Default)]
#[serde(rename_all = "snake_case")]
pub enum LfoShape {
    #[default]
    Sine,
    Triangle,
    SawDown,
    SawUp,
    Square,
    SampleAndHold,
    Step,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LfoSpec {
    #[serde(default)]
    pub shape: LfoShape,
    #[serde(default = "default_lfo_rate")]
    pub rate_hz: f32,
    /// Optional tempo-synced rate in beats (overrides rate_hz when Some)
    #[serde(default)]
    pub sync_beats: Option<f32>,
    #[serde(default)]
    pub phase: f32,
    #[serde(default = "default_true")]
    pub retrigger: bool,
    #[serde(default = "default_true")]
    pub bipolar: bool,
    #[serde(default)]
    pub smooth: f32,
    #[serde(default)]
    pub steps: Vec<f32>,
}

impl Default for LfoSpec {
    fn default() -> Self {
        Self {
            shape: LfoShape::Sine,
            rate_hz: 2.0,
            sync_beats: None,
            phase: 0.0,
            retrigger: true,
            bipolar: true,
            smooth: 0.0,
            steps: Vec::new(),
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModRoute {
    /// env1, env2, env3, lfo1, lfo2, lfo3, velocity, note, macro1, macro2, macro3, macro4, random
    pub source: String,
    /// osc_a_wt_pos, osc_a_warp, osc_a_pitch, osc_a_level, osc_b_wt_pos, osc_b_warp, osc_b_pitch,
    /// osc_b_level, granular_pos, granular_pitch, granular_density, fm_index, fm_ratio,
    /// filter_cutoff, filter_res, filter_drive, formant_morph, pitch, pan, amp_level
    pub target: String,
    pub amount: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum FxSpec {
    HyperDimension {
        #[serde(default = "default_half")]
        mix: f32,
        #[serde(default = "default_unison_detune")]
        detune: f32,
        #[serde(default = "default_half")]
        size: f32,
    },
    Distortion {
        /// soft_clip, hard_clip, tube, fold, rectify, bitcrush
        #[serde(default = "default_dist_mode")]
        mode: String,
        #[serde(default = "default_half")]
        drive: f32,
        #[serde(default = "default_one")]
        mix: f32,
        #[serde(default = "default_cutoff")]
        tone_hz: f32,
    },
    Phaser {
        #[serde(default = "default_half")]
        rate_hz: f32,
        #[serde(default = "default_half")]
        depth: f32,
        #[serde(default = "default_half")]
        feedback: f32,
        #[serde(default = "default_half")]
        mix: f32,
    },
    Chorus {
        #[serde(default = "default_one")]
        rate_hz: f32,
        #[serde(default = "default_half")]
        depth: f32,
        #[serde(default = "default_half")]
        mix: f32,
    },
    Eq {
        #[serde(default)]
        low_db: f32,
        #[serde(default = "default_low_hz")]
        low_hz: f32,
        #[serde(default)]
        mid_db: f32,
        #[serde(default = "default_mid_hz")]
        mid_hz: f32,
        #[serde(default = "default_one")]
        mid_q: f32,
        #[serde(default)]
        high_db: f32,
        #[serde(default = "default_high_hz")]
        high_hz: f32,
    },
    Delay(DelayParams),
    Reverb(ReverbParams),
    Compressor {
        #[serde(default = "default_comp_thresh")]
        threshold_db: f32,
        #[serde(default = "default_comp_ratio")]
        ratio: f32,
        #[serde(default = "default_comp_attack")]
        attack_ms: f32,
        #[serde(default = "default_comp_release")]
        release_ms: f32,
        #[serde(default)]
        makeup_db: f32,
    },
    Limiter {
        #[serde(default = "default_limiter_ceiling")]
        ceiling_db: f32,
    },
    StereoWidth {
        #[serde(default = "default_one")]
        width: f32,
    },
}

fn default_dist_mode() -> String {
    "tube".to_string()
}
fn default_low_hz() -> f32 {
    120.0
}
fn default_mid_hz() -> f32 {
    1200.0
}
fn default_high_hz() -> f32 {
    6000.0
}
fn default_comp_thresh() -> f32 {
    -14.0
}
fn default_comp_ratio() -> f32 {
    4.0
}
fn default_comp_attack() -> f32 {
    10.0
}
fn default_comp_release() -> f32 {
    120.0
}
fn default_limiter_ceiling() -> f32 {
    -1.0
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DelayParams {
    #[serde(default = "default_delay_l")]
    pub time_l_ms: f32,
    #[serde(default = "default_delay_r")]
    pub time_r_ms: f32,
    #[serde(default)]
    pub sync_beats_l: Option<f32>,
    #[serde(default)]
    pub sync_beats_r: Option<f32>,
    #[serde(default = "default_half")]
    pub feedback: f32,
    #[serde(default)]
    pub ping_pong: bool,
    #[serde(default = "default_delay_lp")]
    pub lowpass_hz: f32,
    #[serde(default = "default_delay_mix")]
    pub mix: f32,
}

fn default_delay_l() -> f32 {
    250.0
}
fn default_delay_r() -> f32 {
    375.0
}
fn default_delay_lp() -> f32 {
    5000.0
}
fn default_delay_mix() -> f32 {
    0.3
}

impl Default for DelayParams {
    fn default() -> Self {
        Self {
            time_l_ms: 250.0,
            time_r_ms: 375.0,
            sync_beats_l: None,
            sync_beats_r: None,
            feedback: 0.45,
            ping_pong: true,
            lowpass_hz: 5000.0,
            mix: 0.3,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReverbParams {
    #[serde(default = "default_reverb_size")]
    pub size: f32,
    #[serde(default = "default_half")]
    pub damping: f32,
    #[serde(default = "default_reverb_mix")]
    pub mix: f32,
    /// Omnisphere-style octave-up shimmer feedback (0.0 .. 0.7)
    #[serde(default)]
    pub shimmer: f32,
    #[serde(default = "default_predelay")]
    pub pre_delay_ms: f32,
    #[serde(default = "default_one")]
    pub width: f32,
}

fn default_reverb_size() -> f32 {
    0.75
}
fn default_reverb_mix() -> f32 {
    0.3
}
fn default_predelay() -> f32 {
    18.0
}

impl Default for ReverbParams {
    fn default() -> Self {
        Self {
            size: 0.75,
            damping: 0.4,
            mix: 0.3,
            shimmer: 0.0,
            pre_delay_ms: 18.0,
            width: 1.0,
        }
    }
}
