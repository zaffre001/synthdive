"""Python SDK bridge to the native Rust `synthdive-dsp` binary."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class RenderResult:
    output_path: str
    wav_path: str
    analysis: dict[str, Any]
    elapsed_ms: float


def find_dsp_binary() -> Path:
    """Locate the compiled Rust `synthdive-dsp` executable."""
    env_bin = os.environ.get("SYNTHDIVE_DSP_BIN")
    if env_bin and Path(env_bin).is_file():
        return Path(env_bin)

    # Walk upwards from this file to find workspace target/
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        for profile in ("release", "debug"):
            cand = parent / "target" / profile / "synthdive-dsp"
            if cand.is_file():
                return cand

    which = shutil.which("synthdive-dsp")
    if which:
        return Path(which)

    raise FileNotFoundError(
        "Could not find `synthdive-dsp` binary. Build it first with `cargo build --release`."
    )


class SynthDiveEngine:
    """High-level Python interface to the SynthDive Rust DSP engine."""

    def __init__(self, dsp_binary: str | Path | None = None):
        self.dsp_binary = Path(dsp_binary) if dsp_binary else find_dsp_binary()

    def _run_dsp(self, args: list[str], stdin_data: str | None = None) -> dict[str, Any]:
        proc = subprocess.run(
            [str(self.dsp_binary), *args],
            input=stdin_data,
            text=True,
            capture_output=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"synthdive-dsp failed (code {proc.returncode}): {proc.stderr.strip()}"
            )
        return json.loads(proc.stdout)

    def list_presets(self) -> dict[str, Any]:
        """Return built-in presets, Serum wavetables, and Omnisphere soundsources."""
        return self._run_dsp(["presets"])

    def get_preset_spec(self, name: str) -> dict[str, Any]:
        """Return the full editable JSON PatchSpec of a built-in preset."""
        return self._run_dsp(["preset-spec", "--name", name])

    def render(
        self,
        spec: dict[str, Any],
        output_path: str | Path,
        export_format: str | None = None,
    ) -> RenderResult:
        """Render a ProjectSpec dict to WAV (or OGG/MP3/FLAC via ffmpeg) and return audio analysis."""
        out = Path(output_path).expanduser().resolve()
        out.parent.mkdir(parents=True, exist_ok=True)

        fmt = (export_format or out.suffix.lstrip(".") or "wav").lower()
        wav_target = out if fmt == "wav" else out.with_suffix(".wav")

        t0 = time.perf_counter()
        payload = json.dumps(spec)
        res = self._run_dsp(["render", "--spec", "-", "--out", str(wav_target)], stdin_data=payload)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        final_path = wav_target
        if fmt != "wav":
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                raise RuntimeError(f"ffmpeg is required to export format '{fmt}'")
            final_path = out if out.suffix.lower() == f".{fmt}" else out.with_suffix(f".{fmt}")
            codec_candidates: list[list[str]] = {
                "ogg": [
                    ["-c:a", "libvorbis", "-q:a", "6"],
                    ["-c:a", "libopus", "-b:a", "192k"],
                    ["-c:a", "vorbis", "-strict", "-2", "-q:a", "5"],
                ],
                "mp3": [["-c:a", "libmp3lame", "-b:a", "256k"]],
                "flac": [["-c:a", "flac"]],
            }.get(fmt, [[]])
            last_err = ""
            converted = False
            for codec_args in codec_candidates:
                conv = subprocess.run(
                    [ffmpeg, "-y", "-v", "error", "-i", str(wav_target), *codec_args, str(final_path)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if conv.returncode == 0:
                    converted = True
                    break
                last_err = conv.stderr.strip()
            if not converted:
                raise RuntimeError(f"ffmpeg conversion failed: {last_err}")

        return RenderResult(
            output_path=str(final_path),
            wav_path=str(wav_target),
            analysis=res["analysis"],
            elapsed_ms=round(elapsed_ms, 2),
        )

    def analyze(self, audio_path: str | Path) -> dict[str, Any]:
        """Analyze a WAV (or any ffmpeg-decodable audio file) and return loudness/spectral/stereo diagnostics."""
        src = Path(audio_path).expanduser().resolve()
        if not src.is_file():
            raise FileNotFoundError(f"Audio file not found: {src}")

        if src.suffix.lower() == ".wav":
            return self._run_dsp(["analyze", "--input", str(src)])

        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is required to analyze non-WAV audio files")
        with tempfile.TemporaryDirectory() as td:
            tmp_wav = Path(td) / "temp.wav"
            subprocess.run(
                [ffmpeg, "-y", "-v", "error", "-i", str(src), "-ac", "2", "-ar", "44100", str(tmp_wav)],
                check=True,
            )
            return self._run_dsp(["analyze", "--input", str(tmp_wav)])

    def audition_patch(
        self,
        output_path: str | Path,
        preset: str | None = None,
        patch: dict[str, Any] | None = None,
        notes: list[dict[str, Any]] | None = None,
        bpm: float = 120.0,
        tail_sec: float = 1.5,
    ) -> RenderResult:
        """Quickly audition a preset or custom PatchSpec with a default chord/arpeggio."""
        if notes is None:
            notes = [
                {"start_beat": 0.0, "duration_beat": 1.0, "midi_note": 60, "velocity": 0.85},
                {"start_beat": 1.0, "duration_beat": 1.0, "midi_note": 64, "velocity": 0.85},
                {"start_beat": 2.0, "duration_beat": 1.0, "midi_note": 67, "velocity": 0.85},
                {"start_beat": 3.0, "duration_beat": 2.0, "midi_note": 72, "velocity": 0.9},
            ]
        max_beat = max((n["start_beat"] + n["duration_beat"] for n in notes), default=4.0)
        spec: dict[str, Any] = {
            "sample_rate": 44100,
            "bpm": bpm,
            "duration_beats": max_beat,
            "tail_sec": tail_sec,
            "target_lufs": -14.0,
            "tracks": [
                {
                    "name": "audition",
                    "preset": preset,
                    "patch": patch,
                    "notes": notes,
                }
            ],
        }
        return self.render(spec, output_path)
