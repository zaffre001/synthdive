use crate::spec::ModRoute;

#[derive(Debug, Default, Clone, Copy)]
pub struct ModSources {
    pub env1: f32,
    pub env2: f32,
    pub env3: f32,
    pub lfo1: f32,
    pub lfo2: f32,
    pub lfo3: f32,
    pub velocity: f32,
    pub note: f32, // normalized (-1..1 around C4)
    pub macros: [f32; 4],
    pub random: f32,
}

#[derive(Debug, Default, Clone, Copy)]
pub struct ModValues {
    pub osc_a_wt_pos: f32,
    pub osc_a_warp: f32,
    pub osc_a_pitch: f32,
    pub osc_a_level: f32,
    pub osc_b_wt_pos: f32,
    pub osc_b_warp: f32,
    pub osc_b_pitch: f32,
    pub osc_b_level: f32,
    pub granular_pos: f32,
    pub granular_pitch: f32,
    pub granular_density: f32,
    pub fm_index: f32,
    pub fm_ratio: f32,
    pub filter_cutoff: f32, // in octaves
    pub filter_res: f32,
    pub filter_drive: f32,
    pub formant_morph: f32,
    pub pitch: f32, // global pitch in semitones
    pub pan: f32,
    pub amp_level: f32,
}

#[inline]
pub fn evaluate_mod_matrix(routes: &[ModRoute], src: &ModSources) -> ModValues {
    let mut out = ModValues::default();
    for r in routes {
        let s = match r.source.as_str() {
            "env1" | "amp_env" => src.env1,
            "env2" => src.env2,
            "env3" => src.env3,
            "lfo1" => src.lfo1,
            "lfo2" => src.lfo2,
            "lfo3" => src.lfo3,
            "velocity" => src.velocity,
            "note" => src.note,
            "macro1" => src.macros[0],
            "macro2" => src.macros[1],
            "macro3" => src.macros[2],
            "macro4" => src.macros[3],
            "random" => src.random,
            _ => 0.0,
        };
        let delta = s * r.amount;
        match r.target.as_str() {
            "osc_a_wt_pos" => out.osc_a_wt_pos += delta,
            "osc_a_warp" => out.osc_a_warp += delta,
            "osc_a_pitch" => out.osc_a_pitch += delta,
            "osc_a_level" => out.osc_a_level += delta,
            "osc_b_wt_pos" => out.osc_b_wt_pos += delta,
            "osc_b_warp" => out.osc_b_warp += delta,
            "osc_b_pitch" => out.osc_b_pitch += delta,
            "osc_b_level" => out.osc_b_level += delta,
            "granular_pos" => out.granular_pos += delta,
            "granular_pitch" => out.granular_pitch += delta,
            "granular_density" => out.granular_density += delta,
            "fm_index" => out.fm_index += delta,
            "fm_ratio" => out.fm_ratio += delta,
            "filter_cutoff" => out.filter_cutoff += delta,
            "filter_res" => out.filter_res += delta,
            "filter_drive" => out.filter_drive += delta,
            "formant_morph" => out.formant_morph += delta,
            "pitch" | "master_pitch" => out.pitch += delta,
            "pan" | "amp_pan" => out.pan += delta,
            "amp_level" => out.amp_level += delta,
            _ => {}
        }
    }
    out
}
