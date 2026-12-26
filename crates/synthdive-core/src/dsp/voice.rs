use std::sync::Arc;

use crate::dsp::envelope::Envelope;
use crate::dsp::filter::MultiFilter;
use crate::dsp::granular::{AudioSample, GranularEngine};
use crate::dsp::lfo::Lfo;
use crate::dsp::mod_matrix::{evaluate_mod_matrix, ModSources};
use crate::dsp::osc::{FmOperator, NoiseOsc, SubOsc};
use crate::dsp::wavetable::{Wavetable, WavetableOsc};
use crate::dsp::{midi_to_hz, pan_gains, Rng};
use crate::spec::PatchSpec;

pub struct Voice {
    pub active: bool,
    pub age: u64,
    pub midi_note: f32,
    pub start_note: f32,
    pub end_note: Option<f32>,
    pub note_dur_samples: usize,
    pub sample_pos: usize,
    pub velocity: f32,
    pub current_note: f32,
    pub glide_coeff: f32,
    pub random_val: f32,

    osc_a: WavetableOsc,
    osc_b: WavetableOsc,
    sub: SubOsc,
    sub_direct: bool,
    noise: NoiseOsc,
    granular: GranularEngine,
    fm: FmOperator,

    filter1_l: MultiFilter,
    filter1_r: MultiFilter,
    filter2_l: Option<MultiFilter>,
    filter2_r: Option<MultiFilter>,

    amp_env: Envelope,
    env_2: Envelope,
    env_3: Envelope,
    lfo_1: Lfo,
    lfo_2: Lfo,
    lfo_3: Lfo,
}

impl Voice {
    #[allow(clippy::too_many_arguments)]
    pub fn spawn(
        patch: &PatchSpec,
        wt_a: Arc<Wavetable>,
        wt_b: Arc<Wavetable>,
        sample: Option<Arc<AudioSample>>,
        sample_rate: f32,
        bpm: f32,
        midi_note: f32,
        prev_note: Option<f32>,
        pitch_end: Option<f32>,
        note_dur_samples: usize,
        velocity: f32,
        slice_start: Option<f32>,
        slice_end: Option<f32>,
        seed: u64,
    ) -> Self {
        let mut rng = Rng::new(seed);
        let random_val = rng.next_f32();

        let osc_a = WavetableOsc::new(patch.osc_a.clone(), wt_a, sample_rate, &mut rng);
        let osc_b = WavetableOsc::new(patch.osc_b.clone(), wt_b, sample_rate, &mut rng);
        let sub = SubOsc::new(patch.sub.clone(), sample_rate);
        let noise = NoiseOsc::new(patch.noise.clone(), sample_rate, rng.next_u64());
        let granular = GranularEngine::new(
            patch.granular.clone(),
            sample,
            sample_rate,
            rng.next_u64(),
            slice_start,
            slice_end,
        );
        let mut fm = FmOperator::new(patch.fm.clone(), sample_rate);
        fm.trigger();

        let filter1_l = MultiFilter::new(patch.filter.clone(), sample_rate);
        let filter1_r = MultiFilter::new(patch.filter.clone(), sample_rate);
        let filter2_l = patch
            .filter_2
            .as_ref()
            .map(|f| MultiFilter::new(f.clone(), sample_rate));
        let filter2_r = patch
            .filter_2
            .as_ref()
            .map(|f| MultiFilter::new(f.clone(), sample_rate));

        let mut amp_env = Envelope::new(patch.amp_env.clone(), sample_rate);
        let mut env_2 = Envelope::new(patch.env_2.clone(), sample_rate);
        let mut env_3 = Envelope::new(patch.env_3.clone(), sample_rate);
        amp_env.trigger();
        env_2.trigger();
        env_3.trigger();

        let mut lfo_1 = Lfo::new(patch.lfo_1.clone(), sample_rate, bpm, rng.next_u64());
        let mut lfo_2 = Lfo::new(patch.lfo_2.clone(), sample_rate, bpm, rng.next_u64());
        let mut lfo_3 = Lfo::new(patch.lfo_3.clone(), sample_rate, bpm, rng.next_u64());
        lfo_1.retrigger();
        lfo_2.retrigger();
        lfo_3.retrigger();

        let start_glide = if patch.glide_ms > 0.5 {
            prev_note.unwrap_or(midi_note)
        } else {
            midi_note
        };
        let glide_coeff = if patch.glide_ms > 0.5 {
            (-1.0 / (patch.glide_ms * 0.001 * sample_rate)).exp()
        } else {
            0.0
        };

        Self {
            active: true,
            age: 0,
            midi_note,
            start_note: midi_note,
            end_note: pitch_end,
            note_dur_samples: note_dur_samples.max(1),
            sample_pos: 0,
            velocity: velocity.clamp(0.01, 1.0),
            current_note: start_glide,
            glide_coeff,
            random_val,
            osc_a,
            osc_b,
            sub,
            sub_direct: patch.sub.direct_out,
            noise,
            granular,
            fm,
            filter1_l,
            filter1_r,
            filter2_l,
            filter2_r,
            amp_env,
            env_2,
            env_3,
            lfo_1,
            lfo_2,
            lfo_3,
        }
    }

    pub fn release(&mut self) {
        self.amp_env.release();
        self.env_2.release();
        self.env_3.release();
    }

    #[inline]
    pub fn next_sample(&mut self, patch: &PatchSpec, macros: &[f32; 4], auto_cutoff_oct: f32, auto_wt_pos: f32) -> (f32, f32) {
        if !self.active {
            return (0.0, 0.0);
        }

        // Update pitch sweep or glide
        let target_note = if let Some(end_n) = self.end_note {
            let t = (self.sample_pos as f32 / self.note_dur_samples as f32).clamp(0.0, 1.0);
            self.start_note + (end_n - self.start_note) * t
        } else {
            self.midi_note
        };

        if self.glide_coeff > 0.0 {
            self.current_note =
                self.current_note * self.glide_coeff + target_note * (1.0 - self.glide_coeff);
        } else {
            self.current_note = target_note;
        }

        let e1 = self.amp_env.next_sample();
        let e2 = self.env_2.next_sample();
        let e3 = self.env_3.next_sample();
        let l1 = self.lfo_1.next_sample();
        let l2 = self.lfo_2.next_sample();
        let l3 = self.lfo_3.next_sample();

        if !self.amp_env.is_active() {
            self.active = false;
            return (0.0, 0.0);
        }

        let src = ModSources {
            env1: e1,
            env2: e2,
            env3: e3,
            lfo1: l1,
            lfo2: l2,
            lfo3: l3,
            velocity: self.velocity,
            note: (self.current_note - 60.0) / 36.0,
            macros: *macros,
            random: self.random_val,
        };
        let mv = evaluate_mod_matrix(&patch.mod_matrix, &src);

        let eff_note = self.current_note + mv.pitch;
        let base_hz = midi_to_hz(eff_note);

        // Compute Osc B first so Osc A can use Osc B for Serum FM/AM warp!
        let (ob_l, ob_r, ob_mono) = self.osc_b.next_sample(
            base_hz,
            mv.osc_b_wt_pos,
            mv.osc_b_warp,
            mv.osc_b_pitch,
            mv.osc_b_level,
            0.0,
        );
        let (oa_l, oa_r, _) = self.osc_a.next_sample(
            base_hz,
            mv.osc_a_wt_pos + auto_wt_pos,
            mv.osc_a_warp,
            mv.osc_a_pitch,
            mv.osc_a_level,
            ob_mono,
        );

        let sub_s = self.sub.next_sample(base_hz);
        let noise_s = self.noise.next_sample();
        let (gr_l, gr_r) = self.granular.next_sample(
            eff_note,
            mv.granular_pos,
            mv.granular_pitch,
            mv.granular_density,
        );
        let fm_s = self.fm.next_sample(base_hz, mv.fm_index, mv.fm_ratio);
        let (fm_gl, fm_gr) = pan_gains(patch.fm.pan);

        let mut pre_l = oa_l + ob_l + noise_s + gr_l + fm_s * fm_gl;
        let mut pre_r = oa_r + ob_r + noise_s + gr_r + fm_s * fm_gr;

        if !self.sub_direct {
            pre_l += sub_s;
            pre_r += sub_s;
        }

        let cutoff_mod = mv.filter_cutoff + auto_cutoff_oct;
        let mut fl = self.filter1_l.process(
            pre_l,
            cutoff_mod,
            mv.filter_res,
            mv.filter_drive,
            mv.formant_morph,
            base_hz,
        );
        let mut fr = self.filter1_r.process(
            pre_r,
            cutoff_mod,
            mv.filter_res,
            mv.filter_drive,
            mv.formant_morph,
            base_hz,
        );

        if let (Some(f2l), Some(f2r)) = (&mut self.filter2_l, &mut self.filter2_r) {
            fl = f2l.process(fl, 0.0, 0.0, 0.0, mv.formant_morph, base_hz);
            fr = f2r.process(fr, 0.0, 0.0, 0.0, mv.formant_morph, base_hz);
        }

        if self.sub_direct {
            fl += sub_s;
            fr += sub_s;
        }

        // Velocity & amp envelope + mod pan
        let amp = e1 * (0.35 + 0.65 * self.velocity) * (1.0 + mv.amp_level).max(0.0);
        let (pl, pr) = if mv.pan.abs() > 0.001 {
            pan_gains(mv.pan)
        } else {
            (0.7071, 0.7071)
        };
        let norm_pan = 1.4142;

        self.sample_pos += 1;
        self.age += 1;
        (fl * amp * pl * norm_pan, fr * amp * pr * norm_pan)
    }
}
