pub mod dsp;
pub mod engine;
pub mod presets;
pub mod spec;

use crate::engine::analyzer::{analyze_stereo, AudioAnalysis};
use crate::engine::mixer::{render_project, RenderOutput};
use crate::engine::wav_io::{read_wav_stereo, write_wav_stereo_24bit};
use crate::spec::ProjectSpec;

pub fn render_and_write(
    spec: &ProjectSpec,
    output_wav: &str,
) -> Result<(RenderOutput, AudioAnalysis), String> {
    let rendered = render_project(spec)?;
    write_wav_stereo_24bit(output_wav, rendered.sample_rate, &rendered.left, &rendered.right)?;
    let analysis = analyze_stereo(&rendered.left, &rendered.right, rendered.sample_rate);
    Ok((rendered, analysis))
}

pub fn analyze_wav_file(path: &str) -> Result<AudioAnalysis, String> {
    let (sr, left, right) = read_wav_stereo(path)?;
    Ok(analyze_stereo(&left, &right, sr))
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::spec::{NoteEvent, TrackSpec};

    #[test]
    fn test_render_presets_produce_audio() {
        for (name, _, _) in presets::list_presets() {
            let project = ProjectSpec {
                sample_rate: 44100,
                bpm: 120.0,
                duration_beats: Some(1.0),
                tail_sec: 0.25,
                target_lufs: None,
                tracks: vec![TrackSpec {
                    name: name.to_string(),
                    preset: Some(name.to_string()),
                    patch: None,
                    volume_db: 0.0,
                    pan: 0.0,
                    mute: false,
                    solo: false,
                    send_reverb: 0.0,
                    send_delay: 0.0,
                    sidechain_from: None,
                    sidechain_depth: 0.0,
                    notes: vec![NoteEvent {
                        start_beat: 0.0,
                        duration_beat: 0.5,
                        midi_note: 60.0,
                        velocity: 0.9,
                        pitch_end: None,
                        slice_start: None,
                        slice_end: None,
                    }],
                    automations: vec![],
                    fx: vec![],
                }],
                ..Default::default()
            };
            let out = render_project(&project).expect("render should succeed");
            let analysis = analyze_stereo(&out.left, &out.right, out.sample_rate);
            assert!(
                !analysis.is_silent,
                "Preset '{}' rendered silent audio!",
                name
            );
            assert!(
                analysis.peak_dbfs <= -0.5,
                "Preset '{}' exceeded limiter ceiling: {}",
                name,
                analysis.peak_dbfs
            );
        }
    }

    #[test]
    fn test_seamless_loop_boundary() {
        let project = ProjectSpec {
            sample_rate: 44100,
            bpm: 120.0,
            duration_beats: Some(4.0),
            tail_sec: 1.5,
            loop_seamless: true,
            target_lufs: Some(-14.0),
            tracks: vec![TrackSpec {
                name: "pad".into(),
                preset: Some("omnisphere_choir".into()),
                patch: None,
                volume_db: 0.0,
                pan: 0.0,
                mute: false,
                solo: false,
                send_reverb: 0.3,
                send_delay: 0.0,
                sidechain_from: None,
                sidechain_depth: 0.0,
                notes: vec![NoteEvent {
                    start_beat: 0.0,
                    duration_beat: 4.0,
                    midi_note: 60.0,
                    velocity: 0.85,
                    pitch_end: None,
                    slice_start: None,
                    slice_end: None,
                }],
                automations: vec![],
                fx: vec![],
            }],
            ..Default::default()
        };
        let out = render_project(&project).expect("loop render");
        assert_eq!(out.left.len(), 44100 * 2); // 4 beats at 120bpm = 2.0 sec exact
    }
}
