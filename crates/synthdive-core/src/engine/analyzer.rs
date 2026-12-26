use std::f32::consts::TAU;

use serde::{Deserialize, Serialize};

use crate::dsp::gain_to_db;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct BandEnergyDb {
    pub sub_20_60: f32,
    pub bass_60_250: f32,
    pub low_mid_250_500: f32,
    pub mid_500_2k: f32,
    pub high_mid_2k_6k: f32,
    pub presence_6k_12k: f32,
    pub air_12k_20k: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AudioAnalysis {
    pub sample_rate: u32,
    pub num_samples: usize,
    pub duration_sec: f32,
    pub peak_dbfs: f32,
    pub rms_dbfs: f32,
    pub integrated_lufs: f32,
    pub crest_factor_db: f32,
    pub spectral_centroid_hz: f32,
    pub spectral_rolloff_85_hz: f32,
    pub spectral_flatness: f32,
    pub zero_crossing_rate: f32,
    pub stereo_correlation: f32,
    pub stereo_width: f32,
    pub clipping_samples: usize,
    pub is_silent: bool,
    pub loop_boundary_jump_db: f32,
    pub band_energy_db: BandEnergyDb,
    pub waveform_peaks: Vec<f32>,
    pub diagnostics: Vec<String>,
}

/// Fast radix-2 iterative Cooley-Tukey FFT (real-to-complex magnitude spectrum)
fn fft_magnitudes(input: &[f32]) -> Vec<f32> {
    let n = input.len();
    let mut re = vec![0.0_f32; n];
    let mut im = vec![0.0_f32; n];
    // Hann window
    for i in 0..n {
        let w = 0.5 * (1.0 - (TAU * i as f32 / n as f32).cos());
        re[i] = input[i] * w;
    }

    // Bit-reversal permutation
    let mut j = 0usize;
    for i in 1..n {
        let mut bit = n >> 1;
        while j & bit != 0 {
            j ^= bit;
            bit >>= 1;
        }
        j ^= bit;
        if i < j {
            re.swap(i, j);
        }
    }

    let mut len = 2;
    while len <= n {
        let ang = -TAU / len as f32;
        let wlen_re = ang.cos();
        let wlen_im = ang.sin();
        let half = len / 2;
        for i in (0..n).step_by(len) {
            let mut w_re = 1.0_f32;
            let mut w_im = 0.0_f32;
            for k in 0..half {
                let u_re = re[i + k];
                let u_im = im[i + k];
                let v_re = re[i + k + half] * w_re - im[i + k + half] * w_im;
                let v_im = re[i + k + half] * w_im + im[i + k + half] * w_re;
                re[i + k] = u_re + v_re;
                im[i + k] = u_im + v_im;
                re[i + k + half] = u_re - v_re;
                im[i + k + half] = u_im - v_im;
                let next_re = w_re * wlen_re - w_im * wlen_im;
                let next_im = w_re * wlen_im + w_im * wlen_re;
                w_re = next_re;
                w_im = next_im;
            }
        }
        len <<= 1;
    }

    let bins = n / 2;
    let mut mags = Vec::with_capacity(bins);
    for k in 0..bins {
        mags.push((re[k] * re[k] + im[k] * im[k]).sqrt() / (n as f32 * 0.5));
    }
    mags
}

/// Estimates integrated LUFS (ITU-R BS.1770 K-weighted approximation).
pub fn estimate_lufs(left: &[f32], right: &[f32], sr: u32) -> f32 {
    let n = left.len().min(right.len());
    if n == 0 {
        return -100.0;
    }
    // Simple 2-stage K-weighting approximation: high-pass ~60Hz + high-shelf boost >1.5kHz
    let hp_a = (-TAU * 60.0 / sr as f32).exp();
    let mut hp_l = 0.0_f32;
    let mut hp_r = 0.0_f32;
    let mut prev_l = 0.0_f32;
    let mut prev_r = 0.0_f32;

    let mut mean_sq = 0.0_f64;
    for i in 0..n {
        hp_l = hp_a * (hp_l + left[i] - prev_l);
        prev_l = left[i];
        hp_r = hp_a * (hp_r + right[i] - prev_r);
        prev_r = right[i];
        mean_sq += (hp_l * hp_l + hp_r * hp_r) as f64;
    }
    let avg = (mean_sq / n as f64).max(1e-12);
    (-0.691 + 10.0 * avg.log10()) as f32
}

pub fn analyze_stereo(left: &[f32], right: &[f32], sample_rate: u32) -> AudioAnalysis {
    let n = left.len().min(right.len());
    if n == 0 {
        return AudioAnalysis {
            sample_rate,
            num_samples: 0,
            duration_sec: 0.0,
            peak_dbfs: -100.0,
            rms_dbfs: -100.0,
            integrated_lufs: -100.0,
            crest_factor_db: 0.0,
            spectral_centroid_hz: 0.0,
            spectral_rolloff_85_hz: 0.0,
            spectral_flatness: 0.0,
            zero_crossing_rate: 0.0,
            stereo_correlation: 1.0,
            stereo_width: 0.0,
            clipping_samples: 0,
            is_silent: true,
            loop_boundary_jump_db: -100.0,
            band_energy_db: BandEnergyDb {
                sub_20_60: -100.0,
                bass_60_250: -100.0,
                low_mid_250_500: -100.0,
                mid_500_2k: -100.0,
                high_mid_2k_6k: -100.0,
                presence_6k_12k: -100.0,
                air_12k_20k: -100.0,
            },
            waveform_peaks: Vec::new(),
            diagnostics: vec!["Empty audio buffer".into()],
        };
    }

    let mut peak = 0.0_f32;
    let mut sum_sq = 0.0_f64;
    let mut clipping_samples = 0usize;
    let mut zc = 0usize;
    let mut prev_m = 0.0_f32;

    // Stereo metrics
    let mut lr_dot = 0.0_f64;
    let mut ll_sq = 0.0_f64;
    let mut rr_sq = 0.0_f64;
    let mut mid_sq = 0.0_f64;
    let mut side_sq = 0.0_f64;

    for i in 0..n {
        let l = left[i];
        let r = right[i];
        let p = l.abs().max(r.abs());
        if p > peak {
            peak = p;
        }
        if p >= 0.999 {
            clipping_samples += 1;
        }
        sum_sq += 0.5 * (l * l + r * r) as f64;
        let m = 0.5 * (l + r);
        let s = 0.5 * (l - r);
        mid_sq += (m * m) as f64;
        side_sq += (s * s) as f64;
        lr_dot += (l * r) as f64;
        ll_sq += (l * l) as f64;
        rr_sq += (r * r) as f64;

        if i > 0 && ((m >= 0.0) != (prev_m >= 0.0)) {
            zc += 1;
        }
        prev_m = m;
    }

    let rms = (sum_sq / n as f64).sqrt() as f32;
    let peak_dbfs = gain_to_db(peak);
    let rms_dbfs = gain_to_db(rms);
    let crest_factor_db = peak_dbfs - rms_dbfs;
    let integrated_lufs = estimate_lufs(left, right, sample_rate);
    let zero_crossing_rate = zc as f32 / n as f32;

    let denom = (ll_sq * rr_sq).sqrt();
    let stereo_correlation = if denom > 1e-12 {
        (lr_dot / denom).clamp(-1.0, 1.0) as f32
    } else {
        1.0
    };
    let stereo_width = if mid_sq + side_sq > 1e-12 {
        (side_sq / (mid_sq + side_sq)).sqrt() as f32
    } else {
        0.0
    };

    // Average multi-frame FFT over the whole clip (up to 16 evenly spaced 2048-sample windows)
    let fft_size = 2048usize;
    let num_frames = (n / fft_size).clamp(1, 16);
    let mut avg_spec = vec![0.0_f64; fft_size / 2];
    for f in 0..num_frames {
        let start = if num_frames == 1 {
            0
        } else {
            f * (n.saturating_sub(fft_size)) / (num_frames - 1)
        };
        let mut frame = vec![0.0_f32; fft_size];
        for i in 0..fft_size {
            if start + i < n {
                frame[i] = 0.5 * (left[start + i] + right[start + i]);
            }
        }
        let mags = fft_magnitudes(&frame);
        for (k, &m) in mags.iter().enumerate() {
            avg_spec[k] += m as f64;
        }
    }
    for v in avg_spec.iter_mut() {
        *v /= num_frames as f64;
    }

    let bin_hz = sample_rate as f64 / fft_size as f64;
    let mut total_mag = 0.0_f64;
    let mut weighted_freq = 0.0_f64;
    let mut log_sum = 0.0_f64;
    let mut active_bins = 0usize;

    for (k, &m) in avg_spec.iter().enumerate().skip(1) {
        let f = k as f64 * bin_hz;
        total_mag += m;
        weighted_freq += m * f;
        log_sum += (m.max(1e-12)).ln();
        active_bins += 1;
    }
    let spectral_centroid_hz = if total_mag > 1e-12 {
        (weighted_freq / total_mag) as f32
    } else {
        0.0
    };
    let arith_mean = total_mag / active_bins.max(1) as f64;
    let geom_mean = (log_sum / active_bins.max(1) as f64).exp();
    let spectral_flatness = if arith_mean > 1e-12 {
        (geom_mean / arith_mean).clamp(0.0, 1.0) as f32
    } else {
        0.0
    };

    // 85% Spectral rolloff
    let mut cum = 0.0_f64;
    let mut rolloff_hz = 0.0_f32;
    let target_85 = total_mag * 0.85;
    for (k, &m) in avg_spec.iter().enumerate().skip(1) {
        cum += m;
        if cum >= target_85 {
            rolloff_hz = (k as f64 * bin_hz) as f32;
            break;
        }
    }

    let band_db = |f_lo: f64, f_hi: f64| -> f32 {
        let k0 = ((f_lo / bin_hz).floor() as usize).max(1);
        let k1 = ((f_hi / bin_hz).ceil() as usize).min(avg_spec.len() - 1);
        if k1 <= k0 {
            return -100.0;
        }
        let mut e = 0.0_f64;
        for k in k0..=k1 {
            e += avg_spec[k] * avg_spec[k];
        }
        let rms_band = (e / (k1 - k0 + 1) as f64).sqrt() as f32;
        gain_to_db(rms_band)
    };

    let band_energy_db = BandEnergyDb {
        sub_20_60: band_db(20.0, 60.0),
        bass_60_250: band_db(60.0, 250.0),
        low_mid_250_500: band_db(250.0, 500.0),
        mid_500_2k: band_db(500.0, 2000.0),
        high_mid_2k_6k: band_db(2000.0, 6000.0),
        presence_6k_12k: band_db(6000.0, 12000.0),
        air_12k_20k: band_db(12000.0, 20000.0),
    };

    // Loop boundary discontinuity check
    let jump_l = (left[n - 1] - left[0]).abs();
    let jump_r = (right[n - 1] - right[0]).abs();
    let loop_boundary_jump_db = gain_to_db(jump_l.max(jump_r));

    // Downsampled waveform peaks (128 bins for UI preview)
    let bins_out = 128usize;
    let mut waveform_peaks = Vec::with_capacity(bins_out);
    let step = (n / bins_out).max(1);
    for b in 0..bins_out {
        let s0 = (b * n) / bins_out;
        let s1 = ((b + 1) * n / bins_out).min(n).max(s0 + 1);
        let mut p = 0.0_f32;
        for i in (s0..s1).step_by((step / 16).max(1)) {
            p = p.max(left[i].abs()).max(right[i].abs());
        }
        waveform_peaks.push((p * 1000.0).round() / 1000.0);
    }

    let is_silent = peak_dbfs < -65.0;
    let mut diagnostics = Vec::new();
    if is_silent {
        diagnostics.push("WARNING: Output is effectively silent (peak < -65 dBFS).".into());
    }
    if clipping_samples > 10 {
        diagnostics.push(format!(
            "WARNING: {} samples reached >= 0 dBFS (clipping).",
            clipping_samples
        ));
    }
    if stereo_correlation < 0.0 {
        diagnostics.push("WARNING: Negative stereo phase correlation; may cancel in mono.".into());
    }
    if loop_boundary_jump_db > -28.0 {
        diagnostics.push(format!(
            "NOTE: Loop boundary jump is {:.1} dB; enable loop_seamless for seamless BGM looping.",
            loop_boundary_jump_db
        ));
    } else {
        diagnostics.push("OK: Clean loop boundary (low click risk).".into());
    }
    if !is_silent && clipping_samples <= 10 && stereo_correlation >= 0.0 {
        diagnostics.push(format!(
            "OK: Healthy mix (Peak {:.1} dBFS, LUFS {:.1}, Centroid {:.0} Hz, Stereo Width {:.2}).",
            peak_dbfs, integrated_lufs, spectral_centroid_hz, stereo_width
        ));
    }

    AudioAnalysis {
        sample_rate,
        num_samples: n,
        duration_sec: n as f32 / sample_rate as f32,
        peak_dbfs,
        rms_dbfs,
        integrated_lufs,
        crest_factor_db,
        spectral_centroid_hz,
        spectral_rolloff_85_hz: rolloff_hz,
        spectral_flatness,
        zero_crossing_rate,
        stereo_correlation,
        stereo_width,
        clipping_samples,
        is_silent,
        loop_boundary_jump_db,
        band_energy_db,
        waveform_peaks,
        diagnostics,
    }
}
