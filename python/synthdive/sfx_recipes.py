"""Parametric Game SFX recipe engine (multi-layer synthesis + optional sample layering)."""

from __future__ import annotations

import random
from typing import Any

from .models import Note, PatchBuilder, Project, Track

SFX_TYPES = [
    "laser",
    "explosion",
    "impact",
    "sword_slash",
    "magic_cast",
    "ui_confirm",
    "ui_cancel",
    "ui_hover",
    "coin_pickup",
    "powerup",
    "footstep",
    "hit_damage",
    "portal_warp",
    "ambient_drone",
]


def build_sfx_project(
    sfx_type: str,
    variation: int = 0,
    intensity: float = 0.75,
    pitch_shift: float = 0.0,
    duration_scale: float = 1.0,
    sample_layer_path: str | None = None,
    sample_rate: int = 44100,
) -> dict[str, Any]:
    """Generate a tailored multi-layered Game SFX ProjectSpec with deterministic variations."""
    rng = random.Random(1009 + variation * 7919)
    inten = max(0.1, min(1.0, intensity))
    dur_s = max(0.25, min(4.0, duration_scale))
    jitter = rng.uniform(-1.5, 1.5) if variation > 0 else 0.0
    p_off = pitch_shift + jitter

    tracks: list[Track] = []
    duration_sec = 1.0 * dur_s
    tail_sec = 0.4 * dur_s

    if sfx_type == "laser":
        duration_sec = 0.45 * dur_s
        patch = (
            PatchBuilder("LaserSFX", "sfx")
            .osc_a(
                wavetable="digital_fm",
                wt_pos=0.45 + 0.35 * inten,
                warp_mode="sync",
                warp_amount=0.35 + 0.3 * inten,
                unison_voices=2,
                unison_detune=0.12,
                level=0.9,
            )
            .fm(mod_ratio=2.5 + rng.uniform(-0.3, 0.5), mod_index=4.0 + 5.0 * inten, mod_decay=0.18 * dur_s, level=0.65)
            .amp_env(attack=0.001, decay=0.28 * dur_s, sustain=0.0, release=0.08, curve=2.2)
            .add_fx("distortion", mode="tube", drive=0.25 + 0.35 * inten, mix=0.55, tone_hz=9000.0)
            .add_fx("delay", time_l_ms=38.0, time_r_ms=54.0, feedback=0.28, ping_pong=True, mix=0.2)
            .build()
        )
        tracks.append(
            Track(
                name="laser",
                patch=patch,
                notes=[Note(0.0, 0.35 * dur_s, 86 + p_off, 0.95, pitch_end=44 + p_off)],
            )
        )

    elif sfx_type == "explosion":
        duration_sec = 1.8 * dur_s
        tail_sec = 0.8
        # Layer 1: Sub boom body
        boom = (
            PatchBuilder("ExplosionBoom", "sfx")
            .osc_a(wavetable="basic_shapes", wt_pos=0.08, level=0.95)
            .noise(noise_type="brown", level=0.95, lowpass_hz=900.0 + 1800.0 * inten)
            .filter(filter_type="lp24", cutoff_hz=120.0, resonance=0.3, drive=0.55 + 0.3 * inten)
            .amp_env(attack=0.003, hold=0.04, decay=1.4 * dur_s, sustain=0.0, release=0.4, curve=1.8)
            .env_2(attack=0.002, decay=0.65 * dur_s, sustain=0.0, release=0.2, curve=2.5)
            .mod("env2", "filter_cutoff", 5.5)
            .mod("env2", "pitch", 18.0)
            .add_fx("distortion", mode="tube", drive=0.5 + 0.35 * inten, mix=0.75, tone_hz=3500.0)
            .build()
        )
        # Layer 2: Debris crackle transient
        debris = (
            PatchBuilder("ExplosionDebris", "sfx")
            .osc_a(enabled=False)
            .noise(noise_type="crackle", level=0.9, lowpass_hz=9500.0, highpass_hz=600.0)
            .amp_env(attack=0.001, decay=0.9 * dur_s, sustain=0.0, release=0.3, curve=2.2)
            .add_fx("reverb", size=0.82, damping=0.5, mix=0.4)
            .build()
        )
        tracks.append(Track(name="boom", patch=boom, volume_db=0.0, notes=[Note(0.0, 1.2 * dur_s, 34 + p_off, 1.0)]))
        tracks.append(Track(name="debris", patch=debris, volume_db=-4.5, notes=[Note(0.0, 0.9 * dur_s, 60, 0.9)]))

    elif sfx_type == "impact":
        duration_sec = 0.7 * dur_s
        tracks.append(
            Track(
                name="sub_thump",
                preset="punchy_kick",
                volume_db=0.0,
                notes=[Note(0.0, 0.4 * dur_s, 36 + p_off, 1.0)],
            )
        )
        tracks.append(
            Track(
                name="body_hit",
                preset="cinematic_taiko",
                volume_db=-3.0,
                notes=[Note(0.0, 0.5 * dur_s, 43 + p_off, 0.9 * inten)],
            )
        )

    elif sfx_type == "sword_slash":
        duration_sec = 0.55 * dur_s
        slash = (
            PatchBuilder("SwordSlash", "sfx")
            .osc_a(enabled=False)
            .noise(noise_type="white", level=1.0, lowpass_hz=12000.0, highpass_hz=350.0)
            .fm(mod_ratio=3.8 + rng.uniform(-0.4, 0.6), mod_index=5.5 * inten, mod_decay=0.14 * dur_s, level=0.45)
            .filter(filter_type="comb", cutoff_hz=520.0 + rng.uniform(-80, 120), resonance=0.78, drive=0.25)
            .amp_env(attack=0.015 * dur_s, decay=0.26 * dur_s, sustain=0.0, release=0.1, curve=2.2)
            .env_2(attack=0.01 * dur_s, decay=0.22 * dur_s, sustain=0.0, release=0.08)
            .mod("env2", "filter_cutoff", 2.8)
            .add_fx("reverb", size=0.5, damping=0.4, mix=0.22)
            .build()
        )
        tracks.append(
            Track(name="slash", patch=slash, notes=[Note(0.0, 0.35 * dur_s, 68 + p_off, 0.95, pitch_end=55 + p_off)])
        )

    elif sfx_type == "magic_cast":
        duration_sec = 1.6 * dur_s
        tail_sec = 1.0
        notes = [
            Note(0.0, 0.35 * dur_s, 64 + p_off, 0.75),
            Note(0.12 * dur_s, 0.4 * dur_s, 71 + p_off, 0.85),
            Note(0.24 * dur_s, 0.6 * dur_s, 76 + p_off, 0.95),
            Note(0.38 * dur_s, 0.8 * dur_s, 83 + p_off, 0.9),
        ]
        tracks.append(Track(name="magic", preset="sfx_magic_cast", notes=notes))

    elif sfx_type == "ui_confirm":
        duration_sec = 0.55 * dur_s
        tracks.append(
            Track(
                name="ui_confirm",
                preset="sfx_ui_confirm",
                notes=[
                    Note(0.0, 0.14 * dur_s, 72 + p_off, 0.8),
                    Note(0.14 * dur_s, 0.25 * dur_s, 79 + p_off, 0.95),
                ],
            )
        )

    elif sfx_type == "ui_cancel":
        duration_sec = 0.45 * dur_s
        tracks.append(
            Track(
                name="ui_cancel",
                preset="sfx_ui_confirm",
                notes=[
                    Note(0.0, 0.14 * dur_s, 67 + p_off, 0.8),
                    Note(0.14 * dur_s, 0.22 * dur_s, 60 + p_off, 0.85),
                ],
            )
        )

    elif sfx_type == "ui_hover":
        duration_sec = 0.22 * dur_s
        tracks.append(
            Track(
                name="ui_hover",
                preset="sfx_ui_confirm",
                notes=[Note(0.0, 0.08 * dur_s, 84 + p_off, 0.65)],
            )
        )

    elif sfx_type == "coin_pickup":
        duration_sec = 0.65 * dur_s
        tracks.append(
            Track(
                name="coin",
                preset="sfx_coin_pickup",
                notes=[
                    Note(0.0, 0.14 * dur_s, 83 + p_off, 0.9),
                    Note(0.14 * dur_s, 0.35 * dur_s, 88 + p_off, 1.0),
                ],
            )
        )

    elif sfx_type == "powerup":
        duration_sec = 1.2 * dur_s
        arp_pitches = [60, 64, 67, 72, 76, 79, 84]
        notes = [Note(i * 0.12 * dur_s, 0.22 * dur_s, p + p_off, 0.75 + i * 0.035) for i, p in enumerate(arp_pitches)]
        tracks.append(Track(name="powerup", preset="crystal_bell", notes=notes))

    elif sfx_type == "footstep":
        duration_sec = 0.28 * dur_s
        step_patch = (
            PatchBuilder("Footstep", "sfx")
            .osc_a(wavetable="basic_shapes", wt_pos=0.1, level=0.45)
            .noise(noise_type="pink", level=0.95, lowpass_hz=1800.0 + rng.uniform(-300, 600), highpass_hz=120.0)
            .filter(filter_type="bp12", cutoff_hz=650.0 + rng.uniform(-120, 180), resonance=0.35)
            .amp_env(attack=0.003, decay=0.11 * dur_s, sustain=0.0, release=0.04, curve=2.8)
            .build()
        )
        tracks.append(Track(name="footstep", patch=step_patch, notes=[Note(0.0, 0.14 * dur_s, 42 + p_off, 0.85)]))

    elif sfx_type == "hit_damage":
        duration_sec = 0.45 * dur_s
        dmg = (
            PatchBuilder("HitDamage", "sfx")
            .osc_a(wavetable="monster_wobble", wt_pos=0.65, level=0.85)
            .noise(noise_type="white", level=0.6, lowpass_hz=4500.0)
            .filter(filter_type="lp24", cutoff_hz=1400.0, resonance=0.45, drive=0.6)
            .amp_env(attack=0.001, decay=0.22 * dur_s, sustain=0.0, release=0.08, curve=2.6)
            .add_fx("distortion", mode="bitcrush", drive=0.35 + 0.3 * inten, mix=0.6, tone_hz=6000.0)
            .build()
        )
        tracks.append(
            Track(name="hit", patch=dmg, notes=[Note(0.0, 0.25 * dur_s, 54 + p_off, 1.0, pitch_end=33 + p_off)])
        )

    elif sfx_type == "portal_warp":
        duration_sec = 2.0 * dur_s
        tail_sec = 0.9
        warp = (
            PatchBuilder("PortalWarp", "sfx")
            .osc_a(wavetable="vocal_formant", wt_pos=0.2, unison_voices=5, unison_detune=0.28, level=0.65)
            .granular(soundsource="bowed_metal", mode="granular", position=0.25, spray=0.35, grain_size_ms=95.0, density=22.0, reverse_prob=0.5, level=0.8)
            .filter(filter_type="formant", cutoff_hz=1200.0, resonance=0.55, formant_morph=0.2)
            .amp_env(attack=0.35 * dur_s, decay=1.2 * dur_s, sustain=0.0, release=0.5)
            .lfo_1(rate_hz=2.5, shape="sine")
            .mod("lfo1", "formant_morph", 0.45)
            .mod("lfo1", "osc_a_wt_pos", 0.4)
            .add_fx("phaser", rate_hz=0.8, depth=0.8, feedback=0.65, mix=0.55)
            .add_fx("reverb", size=0.92, damping=0.28, mix=0.55, shimmer=0.48)
            .build()
        )
        tracks.append(
            Track(name="portal", patch=warp, notes=[Note(0.0, 1.6 * dur_s, 48 + p_off, 0.95, pitch_end=60 + p_off)])
        )

    else:
        # ambient_drone fallback
        duration_sec = 3.5 * dur_s
        tail_sec = 1.2
        tracks.append(
            Track(
                name="drone",
                preset="dungeon_drone",
                notes=[
                    Note(0.0, 3.2 * dur_s, 45 + p_off, 0.85),
                    Note(0.0, 3.2 * dur_s, 52 + p_off, 0.65),
                ],
            )
        )

    # Optional Splice / Freesound sample layered directly into the SFX!
    if sample_layer_path:
        layer_patch = {
            "name": "SampleOverlay",
            "osc_a": {"enabled": False},
            "granular": {
                "enabled": True,
                "sample_path": sample_layer_path,
                "mode": "sampler",
                "pitch_semitones": pitch_shift,
                "pitch_track": False,
                "level": 0.75,
            },
            "amp_env": {"attack": 0.002, "decay": duration_sec, "sustain": 0.5, "release": 0.2},
        }
        tracks.append(Track(name="sample_layer", patch=layer_patch, volume_db=-3.5, notes=[Note(0.0, duration_sec, 60, 0.9)]))

    # Note: bpm=60 => 1 beat == 1 second for clean SFX timing!
    project = Project(
        bpm=60.0,
        sample_rate=sample_rate,
        duration_sec=duration_sec,
        tail_sec=tail_sec,
        loop_seamless=(sfx_type == "ambient_drone"),
        target_lufs=-11.0,
        seed=1009 + variation,
        tracks=tracks,
    )
    return project.to_dict()
