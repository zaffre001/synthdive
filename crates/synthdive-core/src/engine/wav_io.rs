use std::fs::File;
use std::io::{BufReader, BufWriter, Read, Write};

/// Reads PCM (16-bit, 24-bit, 32-bit int) or IEEE float (32-bit) WAV files into stereo f32 buffers.
pub fn read_wav_stereo(path: &str) -> Result<(u32, Vec<f32>, Vec<f32>), String> {
    let file = File::open(path).map_err(|e| format!("Failed to open WAV '{}': {}", path, e))?;
    let mut reader = BufReader::new(file);
    let mut data = Vec::new();
    reader
        .read_to_end(&mut data)
        .map_err(|e| format!("Failed to read WAV '{}': {}", path, e))?;

    if data.len() < 44 || &data[0..4] != b"RIFF" || &data[8..12] != b"WAVE" {
        return Err(format!("Invalid WAV header in '{}'", path));
    }

    let mut pos = 12usize;
    let mut audio_format = 1u16;
    let mut channels = 1u16;
    let mut sample_rate = 44100u32;
    let mut bits_per_sample = 16u16;
    let mut pcm_data: Option<&[u8]> = None;

    while pos + 8 <= data.len() {
        let chunk_id = &data[pos..pos + 4];
        let chunk_size = u32::from_le_bytes(data[pos + 4..pos + 8].try_into().unwrap()) as usize;
        pos += 8;
        let end = (pos + chunk_size).min(data.len());
        if chunk_id == b"fmt " && chunk_size >= 16 {
            audio_format = u16::from_le_bytes(data[pos..pos + 2].try_into().unwrap());
            channels = u16::from_le_bytes(data[pos + 2..pos + 4].try_into().unwrap());
            sample_rate = u32::from_le_bytes(data[pos + 4..pos + 8].try_into().unwrap());
            bits_per_sample = u16::from_le_bytes(data[pos + 14..pos + 16].try_into().unwrap());
            // WAVE_FORMAT_EXTENSIBLE (0xFFFE) -> check subformat GUID first 2 bytes
            if audio_format == 0xFFFE && chunk_size >= 26 {
                audio_format = u16::from_le_bytes(data[pos + 24..pos + 26].try_into().unwrap());
            }
        } else if chunk_id == b"data" {
            pcm_data = Some(&data[pos..end]);
            break;
        }
        pos = end + (chunk_size % 2);
    }

    let raw = pcm_data.ok_or_else(|| format!("No data chunk in WAV '{}'", path))?;
    let bytes_per_sample = (bits_per_sample / 8) as usize;
    if bytes_per_sample == 0 || channels == 0 {
        return Err(format!("Unsupported WAV format in '{}'", path));
    }
    let frame_size = bytes_per_sample * channels as usize;
    let num_frames = raw.len() / frame_size;

    let mut left = Vec::with_capacity(num_frames);
    let mut right = Vec::with_capacity(num_frames);

    let decode_sample = |slice: &[u8]| -> f32 {
        match (audio_format, bits_per_sample) {
            (1, 16) => i16::from_le_bytes([slice[0], slice[1]]) as f32 / 32768.0,
            (1, 24) => {
                let sign = if slice[2] & 0x80 != 0 { 0xFF } else { 0x00 };
                let v = i32::from_le_bytes([slice[0], slice[1], slice[2], sign]);
                v as f32 / 8_388_608.0
            }
            (1, 32) => {
                let v = i32::from_le_bytes([slice[0], slice[1], slice[2], slice[3]]);
                v as f32 / 2_147_483_648.0
            }
            (3, 32) => f32::from_le_bytes([slice[0], slice[1], slice[2], slice[3]]),
            _ => 0.0,
        }
    };

    for f in 0..num_frames {
        let base = f * frame_size;
        let s0 = decode_sample(&raw[base..base + bytes_per_sample]);
        let s1 = if channels >= 2 {
            decode_sample(&raw[base + bytes_per_sample..base + 2 * bytes_per_sample])
        } else {
            s0
        };
        left.push(s0);
        right.push(s1);
    }

    Ok((sample_rate, left, right))
}

/// Writes high-precision 24-bit stereo PCM WAV (universal DAW & Game Engine standard).
pub fn write_wav_stereo_24bit(
    path: &str,
    sample_rate: u32,
    left: &[f32],
    right: &[f32],
) -> Result<(), String> {
    let n = left.len().min(right.len());
    if let Some(parent) = std::path::Path::new(path).parent() {
        if !parent.as_os_str().is_empty() {
            std::fs::create_dir_all(parent)
                .map_err(|e| format!("Failed to create output dir: {}", e))?;
        }
    }
    let file = File::create(path).map_err(|e| format!("Failed to create WAV '{}': {}", path, e))?;
    let mut w = BufWriter::new(file);

    let channels: u16 = 2;
    let bits_per_sample: u16 = 24;
    let block_align = channels * (bits_per_sample / 8);
    let byte_rate = sample_rate * block_align as u32;
    let data_bytes = (n * block_align as usize) as u32;
    let riff_size = 36 + data_bytes;

    let write_err = |e: std::io::Error| format!("WAV write error: {}", e);

    w.write_all(b"RIFF").map_err(write_err)?;
    w.write_all(&riff_size.to_le_bytes()).map_err(write_err)?;
    w.write_all(b"WAVE").map_err(write_err)?;
    w.write_all(b"fmt ").map_err(write_err)?;
    w.write_all(&16u32.to_le_bytes()).map_err(write_err)?;
    w.write_all(&1u16.to_le_bytes()).map_err(write_err)?; // PCM
    w.write_all(&channels.to_le_bytes()).map_err(write_err)?;
    w.write_all(&sample_rate.to_le_bytes()).map_err(write_err)?;
    w.write_all(&byte_rate.to_le_bytes()).map_err(write_err)?;
    w.write_all(&block_align.to_le_bytes()).map_err(write_err)?;
    w.write_all(&bits_per_sample.to_le_bytes()).map_err(write_err)?;
    w.write_all(b"data").map_err(write_err)?;
    w.write_all(&data_bytes.to_le_bytes()).map_err(write_err)?;

    for i in 0..n {
        let sl = (left[i].clamp(-1.0, 1.0) * 8_388_607.0).round() as i32;
        let sr = (right[i].clamp(-1.0, 1.0) * 8_388_607.0).round() as i32;
        let bl = sl.to_le_bytes();
        let br = sr.to_le_bytes();
        w.write_all(&[bl[0], bl[1], bl[2], br[0], br[1], br[2]])
            .map_err(write_err)?;
    }
    w.flush().map_err(write_err)?;
    Ok(())
}
