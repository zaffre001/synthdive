use crate::spec::*;

/// Built-in studio factory presets spanning Serum-style leads/basses/plucks,
/// Omnisphere-style cinematic pads/textures, game drums, and procedural SFX.
pub fn list_presets() -> Vec<(&'static str, &'static str, &'static str)> {
    vec![
        // Serum-style Wavetable BGM Instruments
        ("supersaw_lead", "lead", "Lush 7-voice detuned Serum supersaw lead with Hyper/Dimension & delay"),
        ("cyber_pluck", "pluck", "Punchy FM-warped wavetable pluck for game arps & action BGM"),
        ("reese_bass", "bass", "Heavy moving Reese wavetable bass with sub & ladder filter"),
        ("acid_303", "bass", "Resonant squelchy acid bassline with envelope filter sweep"),
        ("chiptune_pulse", "lead", "Retro 8-bit/16-bit PWM pulse lead for indie/arcade games"),
        ("fm_epiano", "keys", "Warm crystalline FM electric piano for RPG towns & chill BGM"),
        ("crystal_bell", "keys", "Sparkling inharmonic FM + wavetable bell for fantasy melodies"),
        // Omnisphere-style Granular / Cinematic Pads & Textures
        ("omnisphere_choir", "pad", "Ethereal Omnisphere-style granular choir pad with octave-up shimmer reverb"),
        ("celestial_glass", "pad", "Crystalline granular glass harp cloud with reverse grains & shimmer"),
        ("dungeon_drone", "texture", "Dark ominous bowed-metal & sub granular drone for boss/horror ambience"),
        ("ethereal_strings", "pad", "Wide evolving string ensemble pad with lush stereo reverb"),
        ("warm_analog_pad", "pad", "Rich detuned analog poly-pad with slow phaser movement"),
        // Game Percussion & Drums (Synthesized)
        ("punchy_kick", "drums", "Tight electronic/game kick drum with pitch-drop sub & click transient"),
        ("cyber_snare", "drums", "Crisp layered body + filtered noise snare for action BGM"),
        ("crisp_hihat", "drums", "Metallic 6-oscillator + highpassed noise hi-hat"),
        ("cinematic_taiko", "drums", "Deep booming orchestral/boss battle taiko hit with hall reverb"),
        // Game SFX Archetypes
        ("sfx_laser", "sfx", "Sci-fi plasma laser beam with rapid FM + pitch drop"),
        ("sfx_explosion", "sfx", "Multi-layered cinematic explosion (sub boom + brown/white noise + distortion)"),
        ("sfx_magic_cast", "sfx", "Sparkling granular + shimmer bell spell cast"),
        ("sfx_ui_confirm", "sfx", "Clean modern game UI confirmation chime"),
        ("sfx_sword_slash", "sfx", "Metallic resonant comb + breath noise blade whoosh"),
        ("sfx_coin_pickup", "sfx", "Bright retro-modern collectible coin chime"),
    ]
}

pub fn get_preset(name: &str) -> Option<PatchSpec> {
    let mut p = PatchSpec::default();
    p.name = name.to_string();

    match name {
        "supersaw_lead" => {
            p.category = "lead".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.5, // Saw
                unison_voices: 7,
                unison_detune: 0.28,
                unison_blend: 0.82,
                unison_spread: 0.9,
                level: 0.85,
                ..Default::default()
            };
            p.osc_b = WavetableOscSpec {
                enabled: true,
                wavetable: "analog_warm".into(),
                wt_pos: 0.7,
                octave: 1,
                unison_voices: 4,
                unison_detune: 0.18,
                level: 0.35,
                ..Default::default()
            };
            p.sub = SubOscSpec {
                enabled: true,
                wave: BasicWave::Saw,
                octave: -1,
                level: 0.35,
                direct_out: false,
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Lp24,
                cutoff_hz: 2600.0,
                resonance: 0.18,
                drive: 0.2,
                key_track: 0.5,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec {
                attack: 0.008,
                decay: 0.3,
                sustain: 0.85,
                release: 0.35,
                ..EnvelopeSpec::default_amp()
            };
            p.env_2 = EnvelopeSpec {
                attack: 0.004,
                decay: 0.35,
                sustain: 0.25,
                release: 0.25,
                ..EnvelopeSpec::default_mod()
            };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 2.2 },
                ModRoute { source: "lfo1".into(), target: "pitch".into(), amount: 0.08 },
            ];
            p.lfo_1 = LfoSpec { rate_hz: 5.5, ..Default::default() };
            p.gain = 0.65;
            p.fx = vec![
                FxSpec::HyperDimension { mix: 0.38, detune: 0.3, size: 0.5 },
                FxSpec::Eq { low_db: -2.0, low_hz: 140.0, mid_db: 1.5, mid_hz: 2400.0, mid_q: 1.0, high_db: 2.5, high_hz: 7000.0 },
                FxSpec::Delay(DelayParams { sync_beats_l: Some(0.5), sync_beats_r: Some(0.75), feedback: 0.35, ping_pong: true, lowpass_hz: 4500.0, mix: 0.22, ..Default::default() }),
                FxSpec::Reverb(ReverbParams { size: 0.72, damping: 0.45, mix: 0.24, ..Default::default() }),
            ];
        }
        "cyber_pluck" => {
            p.category = "pluck".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "digital_fm".into(),
                wt_pos: 0.35,
                warp_mode: WarpMode::BendPlus,
                warp_amount: 0.25,
                unison_voices: 4,
                unison_detune: 0.14,
                unison_spread: 0.7,
                level: 0.85,
                ..Default::default()
            };
            p.osc_b = WavetableOscSpec {
                enabled: true,
                wavetable: "basic_shapes".into(),
                wt_pos: 0.72,
                octave: 1,
                level: 0.3,
                ..Default::default()
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Lp24,
                cutoff_hz: 420.0,
                resonance: 0.25,
                drive: 0.25,
                key_track: 0.6,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec {
                attack: 0.002,
                decay: 0.24,
                sustain: 0.0,
                release: 0.18,
                curve: 2.6,
                ..EnvelopeSpec::default_amp()
            };
            p.env_2 = EnvelopeSpec {
                attack: 0.001,
                decay: 0.16,
                sustain: 0.0,
                release: 0.12,
                curve: 3.0,
                ..EnvelopeSpec::default_mod()
            };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 4.5 },
                ModRoute { source: "env2".into(), target: "osc_a_wt_pos".into(), amount: 0.45 },
                ModRoute { source: "velocity".into(), target: "filter_cutoff".into(), amount: 1.2 },
            ];
            p.gain = 0.78;
            p.fx = vec![
                FxSpec::Delay(DelayParams { sync_beats_l: Some(0.375), sync_beats_r: Some(0.5), feedback: 0.38, ping_pong: true, lowpass_hz: 5200.0, mix: 0.25, ..Default::default() }),
                FxSpec::Reverb(ReverbParams { size: 0.65, damping: 0.4, mix: 0.2, ..Default::default() }),
            ];
        }
        "reese_bass" => {
            p.category = "bass".into();
            p.polyphony = 2;
            p.glide_ms = 45.0;
            p.osc_a = WavetableOscSpec {
                wavetable: "reese_growl".into(),
                wt_pos: 0.35,
                warp_mode: WarpMode::BendPm,
                warp_amount: 0.3,
                unison_voices: 6,
                unison_detune: 0.32,
                unison_blend: 0.85,
                unison_spread: 0.65,
                level: 0.85,
                ..Default::default()
            };
            p.osc_b = WavetableOscSpec {
                enabled: true,
                wavetable: "basic_shapes".into(),
                wt_pos: 0.5,
                fine_cents: -14.0,
                unison_voices: 3,
                unison_detune: 0.2,
                level: 0.55,
                ..Default::default()
            };
            p.sub = SubOscSpec {
                enabled: true,
                wave: BasicWave::Sine,
                octave: 0,
                level: 0.75,
                direct_out: true,
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Ladder,
                cutoff_hz: 520.0,
                resonance: 0.32,
                drive: 0.45,
                key_track: 0.35,
                ..Default::default()
            };
            p.lfo_1 = LfoSpec { shape: LfoShape::Sine, sync_beats: Some(4.0), ..Default::default() };
            p.amp_env = EnvelopeSpec { attack: 0.015, decay: 0.2, sustain: 0.9, release: 0.2, ..EnvelopeSpec::default_amp() };
            p.mod_matrix = vec![
                ModRoute { source: "lfo1".into(), target: "osc_a_wt_pos".into(), amount: 0.35 },
                ModRoute { source: "lfo1".into(), target: "filter_cutoff".into(), amount: 1.1 },
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 1.5 },
            ];
            p.gain = 0.72;
            p.fx = vec![
                FxSpec::Distortion { mode: "tube".into(), drive: 0.38, mix: 0.65, tone_hz: 3200.0 },
                FxSpec::Chorus { rate_hz: 0.6, depth: 0.35, mix: 0.22 },
                FxSpec::Compressor { threshold_db: -12.0, ratio: 4.0, attack_ms: 8.0, release_ms: 90.0, makeup_db: 2.0 },
            ];
        }
        "acid_303" => {
            p.category = "bass".into();
            p.polyphony = 1;
            p.glide_ms = 55.0;
            p.osc_a = WavetableOscSpec {
                wavetable: "acid_squelch".into(),
                wt_pos: 0.4,
                level: 0.9,
                ..Default::default()
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Ladder,
                cutoff_hz: 280.0,
                resonance: 0.72,
                drive: 0.5,
                key_track: 0.5,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.003, decay: 0.25, sustain: 0.4, release: 0.08, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.002, decay: 0.18, sustain: 0.0, release: 0.08, curve: 3.0, ..EnvelopeSpec::default_mod() };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 4.2 },
                ModRoute { source: "env2".into(), target: "osc_a_wt_pos".into(), amount: 0.45 },
            ];
            p.fx = vec![
                FxSpec::Distortion { mode: "tube".into(), drive: 0.45, mix: 0.6, tone_hz: 4500.0 },
            ];
        }
        "chiptune_pulse" => {
            p.category = "lead".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.78,
                warp_mode: WarpMode::Pwm,
                warp_amount: 0.4,
                unison_voices: 1,
                level: 0.8,
                ..Default::default()
            };
            p.lfo_1 = LfoSpec { rate_hz: 3.5, ..Default::default() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp12, cutoff_hz: 9000.0, resonance: 0.1, ..Default::default() };
            p.amp_env = EnvelopeSpec { attack: 0.002, decay: 0.15, sustain: 0.75, release: 0.08, ..EnvelopeSpec::default_amp() };
            p.mod_matrix = vec![ModRoute { source: "lfo1".into(), target: "osc_a_warp".into(), amount: 0.3 }];
            p.fx = vec![
                FxSpec::Distortion { mode: "bitcrush".into(), drive: 0.2, mix: 0.35, tone_hz: 10000.0 },
                FxSpec::Delay(DelayParams { sync_beats_l: Some(0.25), sync_beats_r: Some(0.5), feedback: 0.25, ping_pong: true, lowpass_hz: 6000.0, mix: 0.18, ..Default::default() }),
            ];
        }
        "fm_epiano" => {
            p.category = "keys".into();
            p.osc_a = WavetableOscSpec { enabled: false, ..Default::default() };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 14.0,
                mod_index: 2.2,
                feedback: 0.05,
                mod_decay: 0.18,
                level: 0.65,
                pan: 0.0,
            };
            p.osc_b = WavetableOscSpec {
                enabled: true,
                wavetable: "basic_shapes".into(),
                wt_pos: 0.05,
                level: 0.55,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.003, decay: 1.4, sustain: 0.25, release: 0.45, curve: 2.2, ..EnvelopeSpec::default_amp() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp12, cutoff_hz: 5500.0, resonance: 0.05, ..Default::default() };
            p.fx = vec![
                FxSpec::Chorus { rate_hz: 1.1, depth: 0.45, mix: 0.35 },
                FxSpec::Reverb(ReverbParams { size: 0.68, damping: 0.5, mix: 0.25, ..Default::default() }),
            ];
        }
        "crystal_bell" => {
            p.category = "keys".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "bell_harmonics".into(),
                wt_pos: 0.65,
                unison_voices: 3,
                unison_detune: 0.08,
                unison_spread: 0.7,
                level: 0.55,
                ..Default::default()
            };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 3.5,
                mod_index: 4.5,
                feedback: 0.0,
                mod_decay: 0.45,
                level: 0.6,
                pan: 0.0,
            };
            p.amp_env = EnvelopeSpec { attack: 0.002, decay: 1.6, sustain: 0.05, release: 0.9, curve: 2.4, ..EnvelopeSpec::default_amp() };
            p.fx = vec![
                FxSpec::Delay(DelayParams { sync_beats_l: Some(0.5), sync_beats_r: Some(0.75), feedback: 0.42, ping_pong: true, lowpass_hz: 7000.0, mix: 0.28, ..Default::default() }),
                FxSpec::Reverb(ReverbParams { size: 0.85, damping: 0.3, mix: 0.38, shimmer: 0.35, ..Default::default() }),
            ];
        }
        "omnisphere_choir" => {
            p.category = "pad".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "vocal_formant".into(),
                wt_pos: 0.3,
                unison_voices: 5,
                unison_detune: 0.16,
                unison_spread: 0.9,
                level: 0.42,
                ..Default::default()
            };
            p.granular = GranularLayerSpec {
                enabled: true,
                soundsource: Some("choir_pad".into()),
                mode: GranularMode::Granular,
                position: 0.3,
                spray: 0.25,
                grain_size_ms: 140.0,
                density: 18.0,
                pitch_jitter: 0.08,
                reverse_prob: 0.15,
                stereo_spread: 0.95,
                level: 0.85,
                ..Default::default()
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Lp12,
                cutoff_hz: 3600.0,
                resonance: 0.12,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.65, decay: 0.8, sustain: 0.88, release: 1.4, ..EnvelopeSpec::default_amp() };
            p.lfo_1 = LfoSpec { rate_hz: 0.18, ..Default::default() };
            p.lfo_2 = LfoSpec { rate_hz: 0.27, ..Default::default() };
            p.mod_matrix = vec![
                ModRoute { source: "lfo1".into(), target: "granular_pos".into(), amount: 0.25 },
                ModRoute { source: "lfo2".into(), target: "osc_a_wt_pos".into(), amount: 0.3 },
                ModRoute { source: "lfo1".into(), target: "filter_cutoff".into(), amount: 0.7 },
            ];
            p.gain = 0.72;
            p.fx = vec![
                FxSpec::Chorus { rate_hz: 0.45, depth: 0.5, mix: 0.35 },
                FxSpec::Reverb(ReverbParams { size: 0.92, damping: 0.32, mix: 0.52, shimmer: 0.42, pre_delay_ms: 35.0, width: 1.2 }),
            ];
        }
        "celestial_glass" => {
            p.category = "pad".into();
            p.osc_a = WavetableOscSpec { enabled: false, ..Default::default() };
            p.granular = GranularLayerSpec {
                enabled: true,
                soundsource: Some("glass_harp".into()),
                mode: GranularMode::Granular,
                position: 0.4,
                spray: 0.35,
                grain_size_ms: 110.0,
                density: 22.0,
                pitch_jitter: 0.15,
                reverse_prob: 0.35,
                stereo_spread: 1.0,
                level: 0.9,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.45, decay: 0.7, sustain: 0.8, release: 1.5, ..EnvelopeSpec::default_amp() };
            p.lfo_1 = LfoSpec { rate_hz: 0.22, ..Default::default() };
            p.mod_matrix = vec![ModRoute { source: "lfo1".into(), target: "granular_pos".into(), amount: 0.3 }];
            p.fx = vec![
                FxSpec::Delay(DelayParams { sync_beats_l: Some(0.75), sync_beats_r: Some(1.0), feedback: 0.48, ping_pong: true, lowpass_hz: 6000.0, mix: 0.32, ..Default::default() }),
                FxSpec::Reverb(ReverbParams { size: 0.94, damping: 0.25, mix: 0.55, shimmer: 0.52, pre_delay_ms: 28.0, width: 1.25 }),
            ];
        }
        "dungeon_drone" => {
            p.category = "texture".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "reese_growl".into(),
                wt_pos: 0.2,
                octave: -1,
                unison_voices: 4,
                unison_detune: 0.25,
                level: 0.5,
                ..Default::default()
            };
            p.granular = GranularLayerSpec {
                enabled: true,
                soundsource: Some("bowed_metal".into()),
                mode: GranularMode::Granular,
                position: 0.35,
                spray: 0.3,
                grain_size_ms: 220.0,
                density: 12.0,
                pitch_semitones: -12.0,
                reverse_prob: 0.4,
                stereo_spread: 0.95,
                level: 0.8,
                ..Default::default()
            };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp24, cutoff_hz: 950.0, resonance: 0.35, drive: 0.3, ..Default::default() };
            p.amp_env = EnvelopeSpec { attack: 1.1, decay: 1.0, sustain: 0.9, release: 2.0, ..EnvelopeSpec::default_amp() };
            p.lfo_1 = LfoSpec { rate_hz: 0.11, ..Default::default() };
            p.mod_matrix = vec![
                ModRoute { source: "lfo1".into(), target: "filter_cutoff".into(), amount: 1.4 },
                ModRoute { source: "lfo1".into(), target: "granular_pos".into(), amount: 0.3 },
            ];
            p.fx = vec![
                FxSpec::Phaser { rate_hz: 0.15, depth: 0.6, feedback: 0.5, mix: 0.35 },
                FxSpec::Reverb(ReverbParams { size: 0.95, damping: 0.55, mix: 0.58, shimmer: 0.15, pre_delay_ms: 40.0, width: 1.2 }),
            ];
        }
        "ethereal_strings" => {
            p.category = "pad".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "strings_ensemble".into(),
                wt_pos: 0.45,
                unison_voices: 6,
                unison_detune: 0.2,
                unison_spread: 0.85,
                level: 0.65,
                ..Default::default()
            };
            p.granular = GranularLayerSpec {
                enabled: true,
                soundsource: Some("ethereal_strings".into()),
                mode: GranularMode::Granular,
                position: 0.3,
                spray: 0.2,
                grain_size_ms: 150.0,
                density: 16.0,
                stereo_spread: 0.9,
                level: 0.55,
                ..Default::default()
            };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp12, cutoff_hz: 4800.0, resonance: 0.1, ..Default::default() };
            p.amp_env = EnvelopeSpec { attack: 0.45, decay: 0.6, sustain: 0.88, release: 1.1, ..EnvelopeSpec::default_amp() };
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.86, damping: 0.38, mix: 0.42, shimmer: 0.18, ..Default::default() }),
            ];
        }
        "warm_analog_pad" => {
            p.category = "pad".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "analog_warm".into(),
                wt_pos: 0.55,
                unison_voices: 5,
                unison_detune: 0.18,
                unison_spread: 0.85,
                level: 0.75,
                ..Default::default()
            };
            p.osc_b = WavetableOscSpec {
                enabled: true,
                wavetable: "analog_warm".into(),
                wt_pos: 0.35,
                octave: -1,
                unison_voices: 3,
                unison_detune: 0.12,
                level: 0.45,
                ..Default::default()
            };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Ladder, cutoff_hz: 1600.0, resonance: 0.22, drive: 0.18, ..Default::default() };
            p.amp_env = EnvelopeSpec { attack: 0.4, decay: 0.8, sustain: 0.85, release: 1.2, ..EnvelopeSpec::default_amp() };
            p.lfo_1 = LfoSpec { rate_hz: 0.25, ..Default::default() };
            p.mod_matrix = vec![ModRoute { source: "lfo1".into(), target: "filter_cutoff".into(), amount: 0.8 }];
            p.fx = vec![
                FxSpec::Phaser { rate_hz: 0.25, depth: 0.45, feedback: 0.35, mix: 0.28 },
                FxSpec::Reverb(ReverbParams { size: 0.82, damping: 0.45, mix: 0.38, ..Default::default() }),
            ];
        }
        "punchy_kick" => {
            p.category = "drums".into();
            p.polyphony = 4;
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.04, // Pure punchy sine + subtle tri harmonics
                phase: 0.0,
                phase_rand: 0.0,
                level: 1.0,
                ..Default::default()
            };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::White,
                level: 0.25,
                lowpass_hz: 4500.0,
                highpass_hz: 600.0,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.001, hold: 0.01, decay: 0.22, sustain: 0.0, release: 0.05, curve: 2.2, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.0005, decay: 0.055, sustain: 0.0, release: 0.02, curve: 3.5, ..EnvelopeSpec::default_mod() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp24, cutoff_hz: 180.0, resonance: 0.15, drive: 0.35, ..Default::default() };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "pitch".into(), amount: 30.0 }, // +2.5 oct fast punch sweep
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 5.5 },
            ];
            p.gain = 0.95;
            p.fx = vec![
                FxSpec::Distortion { mode: "tube".into(), drive: 0.25, mix: 0.45, tone_hz: 5000.0 },
                FxSpec::Compressor { threshold_db: -10.0, ratio: 4.0, attack_ms: 2.0, release_ms: 60.0, makeup_db: 2.0 },
            ];
        }
        "cyber_snare" => {
            p.category = "drums".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.15,
                phase_rand: 0.0,
                level: 0.7,
                ..Default::default()
            };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::White,
                level: 0.85,
                lowpass_hz: 11000.0,
                highpass_hz: 900.0,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.001, decay: 0.19, sustain: 0.0, release: 0.08, curve: 2.5, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.0005, decay: 0.045, sustain: 0.0, release: 0.02, curve: 3.0, ..EnvelopeSpec::default_mod() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp12, cutoff_hz: 7500.0, resonance: 0.15, drive: 0.3, ..Default::default() };
            p.mod_matrix = vec![ModRoute { source: "env2".into(), target: "osc_a_pitch".into(), amount: 14.0 }];
            p.fx = vec![
                FxSpec::Distortion { mode: "soft_clip".into(), drive: 0.3, mix: 0.4, tone_hz: 9000.0 },
                FxSpec::Reverb(ReverbParams { size: 0.45, damping: 0.6, mix: 0.18, ..Default::default() }),
            ];
        }
        "crisp_hihat" => {
            p.category = "drums".into();
            p.osc_a = WavetableOscSpec { enabled: false, ..Default::default() };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::Metallic,
                level: 0.9,
                lowpass_hz: 16000.0,
                highpass_hz: 5200.0,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.001, decay: 0.065, sustain: 0.0, release: 0.03, curve: 3.0, ..EnvelopeSpec::default_amp() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Hp12, cutoff_hz: 5500.0, resonance: 0.25, ..Default::default() };
            p.gain = 1.25;
        }
        "cinematic_taiko" => {
            p.category = "drums".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "analog_warm".into(),
                wt_pos: 0.2,
                unison_voices: 3,
                unison_detune: 0.15,
                level: 0.9,
                ..Default::default()
            };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::Brown,
                level: 0.55,
                lowpass_hz: 1200.0,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.004, decay: 0.55, sustain: 0.0, release: 0.3, curve: 2.0, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.002, decay: 0.12, sustain: 0.0, release: 0.05, curve: 3.0, ..EnvelopeSpec::default_mod() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp24, cutoff_hz: 450.0, resonance: 0.2, drive: 0.35, ..Default::default() };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "pitch".into(), amount: 12.0 },
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 3.0 },
            ];
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.85, damping: 0.5, mix: 0.4, ..Default::default() }),
            ];
        }
        "sfx_laser" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "digital_fm".into(),
                wt_pos: 0.65,
                warp_mode: WarpMode::Sync,
                warp_amount: 0.4,
                unison_voices: 2,
                unison_detune: 0.1,
                level: 0.85,
                ..Default::default()
            };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 2.75,
                mod_index: 6.0,
                feedback: 0.2,
                mod_decay: 0.22,
                level: 0.65,
                pan: 0.0,
            };
            p.amp_env = EnvelopeSpec { attack: 0.002, decay: 0.28, sustain: 0.0, release: 0.12, curve: 2.0, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.001, decay: 0.24, sustain: 0.0, release: 0.05, curve: 2.4, ..EnvelopeSpec::default_mod() };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "pitch".into(), amount: 34.0 },
                ModRoute { source: "env2".into(), target: "osc_a_wt_pos".into(), amount: 0.35 },
            ];
            p.fx = vec![
                FxSpec::Distortion { mode: "soft_clip".into(), drive: 0.35, mix: 0.5, tone_hz: 8000.0 },
                FxSpec::Delay(DelayParams { time_l_ms: 45.0, time_r_ms: 68.0, feedback: 0.32, ping_pong: true, lowpass_hz: 6000.0, mix: 0.22, ..Default::default() }),
            ];
        }
        "sfx_explosion" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "monster_wobble".into(),
                wt_pos: 0.5,
                octave: -2,
                level: 0.7,
                ..Default::default()
            };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::Brown,
                level: 1.0,
                lowpass_hz: 4500.0,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.004, hold: 0.05, decay: 1.35, sustain: 0.0, release: 0.45, curve: 1.8, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.002, decay: 0.85, sustain: 0.0, release: 0.2, curve: 2.4, ..EnvelopeSpec::default_mod() };
            p.filter = FilterSpec { enabled: true, filter_type: FilterType::Lp24, cutoff_hz: 160.0, resonance: 0.3, drive: 0.65, ..Default::default() };
            p.mod_matrix = vec![
                ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 5.8 },
                ModRoute { source: "env2".into(), target: "pitch".into(), amount: 18.0 },
            ];
            p.fx = vec![
                FxSpec::Distortion { mode: "tube".into(), drive: 0.6, mix: 0.7, tone_hz: 3800.0 },
                FxSpec::Reverb(ReverbParams { size: 0.82, damping: 0.55, mix: 0.35, ..Default::default() }),
            ];
        }
        "sfx_magic_cast" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "bell_harmonics".into(),
                wt_pos: 0.6,
                unison_voices: 4,
                unison_detune: 0.2,
                level: 0.5,
                ..Default::default()
            };
            p.granular = GranularLayerSpec {
                enabled: true,
                soundsource: Some("crystal_bell".into()),
                mode: GranularMode::Granular,
                position: 0.2,
                spray: 0.35,
                grain_size_ms: 65.0,
                density: 28.0,
                pitch_semitones: 12.0,
                pitch_jitter: 2.0,
                reverse_prob: 0.4,
                stereo_spread: 1.0,
                level: 0.85,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.08, decay: 0.9, sustain: 0.0, release: 0.6, curve: 1.8, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.15, decay: 0.6, sustain: 0.0, release: 0.3, ..EnvelopeSpec::default_mod() };
            p.mod_matrix = vec![ModRoute { source: "env2".into(), target: "pitch".into(), amount: 7.0 }];
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.9, damping: 0.25, mix: 0.52, shimmer: 0.55, ..Default::default() }),
            ];
        }
        "sfx_ui_confirm" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.18,
                unison_voices: 2,
                unison_detune: 0.05,
                level: 0.75,
                ..Default::default()
            };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 2.0,
                mod_index: 1.8,
                mod_decay: 0.08,
                level: 0.45,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.002, decay: 0.18, sustain: 0.0, release: 0.12, curve: 2.6, ..EnvelopeSpec::default_amp() };
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.55, damping: 0.35, mix: 0.22, ..Default::default() }),
            ];
        }
        "sfx_sword_slash" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec { enabled: false, ..Default::default() };
            p.noise = NoiseOscSpec {
                enabled: true,
                noise_type: NoiseType::White,
                level: 0.95,
                lowpass_hz: 12000.0,
                highpass_hz: 300.0,
                ..Default::default()
            };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 4.17,
                mod_index: 5.0,
                mod_decay: 0.14,
                level: 0.35,
                ..Default::default()
            };
            p.filter = FilterSpec {
                enabled: true,
                filter_type: FilterType::Comb,
                cutoff_hz: 650.0,
                resonance: 0.78,
                drive: 0.25,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.012, decay: 0.24, sustain: 0.0, release: 0.12, curve: 2.2, ..EnvelopeSpec::default_amp() };
            p.env_2 = EnvelopeSpec { attack: 0.008, decay: 0.2, sustain: 0.0, release: 0.08, ..EnvelopeSpec::default_mod() };
            p.mod_matrix = vec![ModRoute { source: "env2".into(), target: "filter_cutoff".into(), amount: 2.8 }];
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.5, damping: 0.4, mix: 0.2, ..Default::default() }),
            ];
        }
        "sfx_coin_pickup" => {
            p.category = "sfx".into();
            p.osc_a = WavetableOscSpec {
                wavetable: "basic_shapes".into(),
                wt_pos: 0.65,
                level: 0.7,
                ..Default::default()
            };
            p.fm = FmOperatorSpec {
                enabled: true,
                carrier_ratio: 1.0,
                mod_ratio: 3.0,
                mod_index: 2.5,
                mod_decay: 0.12,
                level: 0.5,
                ..Default::default()
            };
            p.amp_env = EnvelopeSpec { attack: 0.001, decay: 0.26, sustain: 0.0, release: 0.12, curve: 2.5, ..EnvelopeSpec::default_amp() };
            p.fx = vec![
                FxSpec::Reverb(ReverbParams { size: 0.6, damping: 0.3, mix: 0.24, shimmer: 0.2, ..Default::default() }),
            ];
        }
        _ => return None,
    }

    Some(p)
}
