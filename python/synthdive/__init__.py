"""SynthDive — Rust-powered Sound Engine for AI Agents (Game SFX & BGM)."""

from .engine import RenderResult, SynthDiveEngine
from .models import Automation, Note, PatchBuilder, Project, Track
from .music_theory import compose_game_bgm, midi_to_name, name_to_midi
from .sfx_recipes import SFX_TYPES, build_sfx_project

__all__ = [
    "SynthDiveEngine",
    "RenderResult",
    "Project",
    "Track",
    "Note",
    "Automation",
    "PatchBuilder",
    "compose_game_bgm",
    "midi_to_name",
    "name_to_midi",
    "SFX_TYPES",
    "build_sfx_project",
]
