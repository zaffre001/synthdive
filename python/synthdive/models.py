"""Typed builders for SynthDive ProjectSpec, TrackSpec, NoteEvent, and PatchSpec."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Note:
    start_beat: float
    duration_beat: float
    midi_note: float
    velocity: float = 0.85
    pitch_end: float | None = None
    slice_start: float | None = None
    slice_end: float | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "start_beat": self.start_beat,
            "duration_beat": self.duration_beat,
            "midi_note": self.midi_note,
            "velocity": self.velocity,
        }
        if self.pitch_end is not None:
            d["pitch_end"] = self.pitch_end
        if self.slice_start is not None:
            d["slice_start"] = self.slice_start
        if self.slice_end is not None:
            d["slice_end"] = self.slice_end
        return d


@dataclass
class Automation:
    target: str
    points: list[tuple[float, float]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "target": self.target,
            "points": [{"beat": b, "value": v} for b, v in self.points],
        }


@dataclass
class Track:
    name: str
    preset: str | None = None
    patch: dict[str, Any] | None = None
    volume_db: float = 0.0
    pan: float = 0.0
    mute: bool = False
    solo: bool = False
    send_reverb: float = 0.0
    send_delay: float = 0.0
    sidechain_from: str | None = None
    sidechain_depth: float = 0.0
    notes: list[Note] = field(default_factory=list)
    automations: list[Automation] = field(default_factory=list)
    fx: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "name": self.name,
            "volume_db": self.volume_db,
            "pan": self.pan,
            "mute": self.mute,
            "solo": self.solo,
            "send_reverb": self.send_reverb,
            "send_delay": self.send_delay,
            "sidechain_depth": self.sidechain_depth,
            "notes": [n.to_dict() for n in self.notes],
            "automations": [a.to_dict() for a in self.automations],
            "fx": self.fx,
        }
        if self.preset is not None:
            d["preset"] = self.preset
        if self.patch is not None:
            d["patch"] = self.patch
        if self.sidechain_from is not None:
            d["sidechain_from"] = self.sidechain_from
        return d


@dataclass
class Project:
    bpm: float = 120.0
    sample_rate: int = 44100
    duration_beats: float | None = None
    duration_sec: float | None = None
    tail_sec: float = 1.5
    loop_seamless: bool = False
    target_lufs: float | None = -14.0
    seed: int = 42
    tracks: list[Track] = field(default_factory=list)
    master_fx: list[dict[str, Any]] = field(default_factory=list)
    send_reverb: dict[str, Any] | None = None
    send_delay: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "sample_rate": self.sample_rate,
            "bpm": self.bpm,
            "tail_sec": self.tail_sec,
            "loop_seamless": self.loop_seamless,
            "seed": self.seed,
            "tracks": [t.to_dict() for t in self.tracks],
            "master_fx": self.master_fx,
        }
        if self.duration_beats is not None:
            d["duration_beats"] = self.duration_beats
        if self.duration_sec is not None:
            d["duration_sec"] = self.duration_sec
        if self.target_lufs is not None:
            d["target_lufs"] = self.target_lufs
        if self.send_reverb is not None:
            d["send_reverb"] = self.send_reverb
        if self.send_delay is not None:
            d["send_delay"] = self.send_delay
        return d


class PatchBuilder:
    """Fluent builder for designing custom Serum + Omnisphere hybrid patches."""

    def __init__(self, name: str = "CustomPatch", category: str = "synth"):
        self._spec: dict[str, Any] = {
            "name": name,
            "category": category,
            "osc_a": {"enabled": True, "wavetable": "basic_shapes", "wt_pos": 0.5},
            "osc_b": {"enabled": False},
            "sub": {"enabled": False},
            "noise": {"enabled": False},
            "granular": {"enabled": False},
            "fm": {"enabled": False},
            "filter": {"enabled": True, "filter_type": "lp24", "cutoff_hz": 8000.0, "resonance": 0.15},
            "mod_matrix": [],
            "fx": [],
        }

    def osc_a(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["osc_a"] = {"enabled": True, **self._spec["osc_a"], **kwargs}
        return self

    def osc_b(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["osc_b"] = {"enabled": True, **self._spec["osc_b"], **kwargs}
        return self

    def sub(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["sub"] = {"enabled": True, **kwargs}
        return self

    def noise(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["noise"] = {"enabled": True, **kwargs}
        return self

    def granular(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["granular"] = {"enabled": True, **kwargs}
        return self

    def fm(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["fm"] = {"enabled": True, **kwargs}
        return self

    def filter(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["filter"] = {"enabled": True, **self._spec["filter"], **kwargs}
        return self

    def amp_env(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["amp_env"] = kwargs
        return self

    def env_2(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["env_2"] = kwargs
        return self

    def lfo_1(self, **kwargs: Any) -> "PatchBuilder":
        self._spec["lfo_1"] = kwargs
        return self

    def mod(self, source: str, target: str, amount: float) -> "PatchBuilder":
        self._spec["mod_matrix"].append({"source": source, "target": target, "amount": amount})
        return self

    def add_fx(self, fx_type: str, **kwargs: Any) -> "PatchBuilder":
        self._spec["fx"].append({"type": fx_type, **kwargs})
        return self

    def build(self) -> dict[str, Any]:
        return dict(self._spec)
