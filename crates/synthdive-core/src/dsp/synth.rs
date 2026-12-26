use std::sync::Arc;

use crate::dsp::fx::FxRack;
use crate::dsp::granular::AudioSample;
use crate::dsp::voice::Voice;
use crate::dsp::wavetable::Wavetable;
use crate::spec::PatchSpec;

pub struct SynthEngine {
    patch: PatchSpec,
    wt_a: Arc<Wavetable>,
    wt_b: Arc<Wavetable>,
    sample: Option<Arc<AudioSample>>,
    voices: Vec<Voice>,
    fx_rack: FxRack,
    sample_rate: f32,
    bpm: f32,
    last_note: Option<f32>,
    seed_counter: u64,
    // Dynamic live parameters (can be driven by automation lanes)
    pub macros: [f32; 4],
    pub auto_cutoff_oct: f32,
    pub auto_wt_pos: f32,
}

impl SynthEngine {
    pub fn new(patch: PatchSpec, sample_rate: f32, bpm: f32, seed: u64) -> Result<Self, String> {
        let wt_a = Wavetable::build_builtin(&patch.osc_a.wavetable);
        let wt_b = Wavetable::build_builtin(&patch.osc_b.wavetable);

        let sample = if patch.granular.enabled {
            if let Some(ref path) = patch.granular.sample_path {
                Some(AudioSample::from_wav_file(path)?)
            } else {
                let name = patch
                    .granular
                    .soundsource
                    .as_deref()
                    .unwrap_or("ethereal_strings");
                Some(AudioSample::build_soundsource(name, sample_rate as u32))
            }
        } else {
            None
        };

        let fx_rack = FxRack::from_specs(&patch.fx, sample_rate, bpm);
        let macros = patch.macros;

        Ok(Self {
            patch,
            wt_a,
            wt_b,
            sample,
            voices: Vec::with_capacity(32),
            fx_rack,
            sample_rate,
            bpm,
            last_note: None,
            seed_counter: seed.wrapping_add(1),
            macros,
            auto_cutoff_oct: 0.0,
            auto_wt_pos: 0.0,
        })
    }

    pub fn note_on(
        &mut self,
        midi_note: f32,
        velocity: f32,
        duration_samples: usize,
        pitch_end: Option<f32>,
        slice_start: Option<f32>,
        slice_end: Option<f32>,
    ) -> usize {
        self.seed_counter = self.seed_counter.wrapping_mul(6364136223846793005).wrapping_add(1);
        let voice = Voice::spawn(
            &self.patch,
            Arc::clone(&self.wt_a),
            Arc::clone(&self.wt_b),
            self.sample.clone(),
            self.sample_rate,
            self.bpm,
            midi_note,
            self.last_note,
            pitch_end,
            duration_samples,
            velocity,
            slice_start,
            slice_end,
            self.seed_counter,
        );
        self.last_note = Some(midi_note);

        let max_poly = self.patch.polyphony.clamp(1, 64);

        // Reuse an inactive slot if available
        if let Some(idx) = self.voices.iter().position(|v| !v.active) {
            self.voices[idx] = voice;
            return idx;
        }

        if self.voices.len() < max_poly {
            self.voices.push(voice);
            self.voices.len() - 1
        } else {
            // Steal oldest voice
            let oldest = self
                .voices
                .iter()
                .enumerate()
                .max_by_key(|(_, v)| v.age)
                .map(|(i, _)| i)
                .unwrap_or(0);
            self.voices[oldest] = voice;
            oldest
        }
    }

    pub fn note_off_voice(&mut self, voice_idx: usize) {
        if let Some(v) = self.voices.get_mut(voice_idx) {
            v.release();
        }
    }

    pub fn set_automation(&mut self, target: &str, value: f32) {
        match target {
            "macro1" => self.macros[0] = value.clamp(0.0, 1.0),
            "macro2" => self.macros[1] = value.clamp(0.0, 1.0),
            "macro3" => self.macros[2] = value.clamp(0.0, 1.0),
            "macro4" => self.macros[3] = value.clamp(0.0, 1.0),
            "filter_cutoff_oct" => self.auto_cutoff_oct = value,
            "osc_a_wt_pos" => self.auto_wt_pos = value,
            _ => {}
        }
    }

    #[inline]
    pub fn next_sample(&mut self) -> (f32, f32) {
        let mut sum_l = 0.0;
        let mut sum_r = 0.0;
        for v in self.voices.iter_mut() {
            if v.active {
                let (l, r) = v.next_sample(
                    &self.patch,
                    &self.macros,
                    self.auto_cutoff_oct,
                    self.auto_wt_pos,
                );
                sum_l += l;
                sum_r += r;
            }
        }
        let g = self.patch.gain;
        self.fx_rack.process(sum_l * g, sum_r * g)
    }
}
