"""Sampling operations: transient onset slicing, rhythmic chop sequencing, and granular instrument creation."""

from __future__ import annotations

import wave
from pathlib import Path
from typing import Any

import numpy as np

from .catalog import ensure_wav


def _read_wav_mono_np(wav_path: str) -> tuple[int, np.ndarray]:
    with wave.open(wav_path, "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())

    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 3:
        # Unpack 24-bit little-endian PCM
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        vals = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        data = vals.astype(np.float32) / 8388608.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sw} bytes")

    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return sr, data


def detect_transients(
    audio_path: str | Path,
    sensitivity: float = 0.5,
    min_slice_ms: float = 90.0,
    max_slices: int = 16,
) -> list[dict[str, float]]:
    """Detect rhythmic/percussive transients in a sample and return normalized slice intervals."""
    wav_path = ensure_wav(audio_path)
    sr, mono = _read_wav_mono_np(wav_path)
    n = len(mono)
    if n < 512:
        return [{"index": 0, "start_norm": 0.0, "end_norm": 1.0, "start_sec": 0.0, "end_sec": n / max(sr, 1)}]

    hop = 256
    win = 512
    num_frames = max(1, (n - win) // hop)
    rms = np.zeros(num_frames, dtype=np.float32)
    for i in range(num_frames):
        seg = mono[i * hop : i * hop + win]
        rms[i] = float(np.sqrt(np.mean(seg * seg) + 1e-12))

    # Positive energy flux (onset strength)
    flux = np.maximum(0.0, np.diff(rms, prepend=rms[0]))
    thresh = float(np.mean(flux) + (2.4 - 1.8 * max(0.0, min(1.0, sensitivity))) * np.std(flux))
    min_gap_frames = max(1, int((min_slice_ms * 0.001 * sr) / hop))

    onsets = [0]
    last = 0
    for i in range(1, num_frames - 1):
        if flux[i] > thresh and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            if i - last >= min_gap_frames:
                onsets.append(i * hop)
                last = i
                if len(onsets) >= max_slices:
                    break

    slices = []
    for idx, s_samp in enumerate(onsets):
        e_samp = onsets[idx + 1] if idx + 1 < len(onsets) else n
        slices.append(
            {
                "index": idx,
                "start_norm": round(s_samp / n, 5),
                "end_norm": round(e_samp / n, 5),
                "start_sec": round(s_samp / sr, 4),
                "end_sec": round(e_samp / sr, 4),
            }
        )
    return slices


def build_granular_instrument(
    sample_path: str | Path,
    name: str = "GranularSampleSynth",
    root_note: float = 60.0,
    grain_size_ms: float = 95.0,
    density: float = 18.0,
    spray: float = 0.25,
    reverse_prob: float = 0.2,
    shimmer: float = 0.35,
    cutoff_hz: float = 4800.0,
) -> dict[str, Any]:
    """Turn any Splice or Freesound WAV into an Omnisphere-style playable granular synthesizer patch."""
    wav_path = ensure_wav(sample_path)
    return {
        "name": name,
        "category": "granular_sample",
        "osc_a": {"enabled": False},
        "osc_b": {"enabled": False},
        "granular": {
            "enabled": True,
            "sample_path": wav_path,
            "mode": "granular",
            "position": 0.25,
            "spray": spray,
            "grain_size_ms": grain_size_ms,
            "density": density,
            "pitch_semitones": 0.0,
            "pitch_jitter": 0.1,
            "reverse_prob": reverse_prob,
            "window": "hann",
            "stereo_spread": 0.9,
            "level": 0.9,
            "root_note": root_note,
            "pitch_track": True,
        },
        "filter": {
            "enabled": True,
            "filter_type": "lp24",
            "cutoff_hz": cutoff_hz,
            "resonance": 0.15,
            "drive": 0.12,
        },
        "amp_env": {"attack": 0.28, "decay": 0.6, "sustain": 0.85, "release": 1.1},
        "lfo_1": {"shape": "sine", "rate_hz": 0.22, "bipolar": True},
        "mod_matrix": [
            {"source": "lfo1", "target": "granular_pos", "amount": 0.28},
            {"source": "lfo1", "target": "filter_cutoff", "amount": 0.6},
        ],
        "fx": [
            {"type": "chorus", "rate_hz": 0.6, "depth": 0.4, "mix": 0.28},
            {"type": "reverb", "size": 0.88, "damping": 0.35, "mix": 0.45, "shimmer": shimmer},
        ],
    }


def build_chopped_track(
    sample_path: str | Path,
    track_name: str = "chopped_sample",
    pattern: list[int] | None = None,
    step_beats: float = 0.5,
    pitch_semitones: float = 0.0,
    sensitivity: float = 0.5,
) -> dict[str, Any]:
    """Slice a Splice/Freesound loop on transients and sequence a rhythmic chopped TrackSpec."""
    wav_path = ensure_wav(sample_path)
    slices = detect_transients(wav_path, sensitivity=sensitivity)
    if pattern is None:
        pattern = [i % len(slices) for i in range(8)]

    notes = []
    for step_idx, slice_idx in enumerate(pattern):
        if slice_idx < 0:
            continue
        sl = slices[slice_idx % len(slices)]
        notes.append(
            {
                "start_beat": step_idx * step_beats,
                "duration_beat": step_beats * 0.95,
                "midi_note": 60.0 + pitch_semitones,
                "velocity": 0.9,
                "slice_start": sl["start_norm"],
                "slice_end": sl["end_norm"],
            }
        )

    patch = {
        "name": f"{track_name}_slicer",
        "category": "sampler",
        "osc_a": {"enabled": False},
        "granular": {
            "enabled": True,
            "sample_path": wav_path,
            "mode": "slice",
            "pitch_track": True,
            "root_note": 60.0,
            "level": 0.95,
        },
        "amp_env": {"attack": 0.002, "decay": 0.05, "sustain": 1.0, "release": 0.04},
    }
    return {
        "name": track_name,
        "patch": patch,
        "volume_db": -1.5,
        "notes": notes,
    }
