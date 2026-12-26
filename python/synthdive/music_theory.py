"""Music theory helpers and procedural multi-track Game BGM composer for AI Agents."""

from __future__ import annotations

import random
from typing import Any

from .models import Automation, Note, Project, Track

NOTE_MAP = {
    "C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4,
    "F": 5, "F#": 6, "GB": 6, "G": 7, "G#": 8, "AB": 8, "A": 9,
    "A#": 10, "BB": 10, "B": 11,
}
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

SCALES: dict[str, list[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "natural_minor": [0, 2, 3, 5, 7, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "pentatonic_minor": [0, 3, 5, 7, 10],
    "pentatonic_major": [0, 2, 4, 7, 9],
    "hirajoshi": [0, 2, 3, 7, 8],
}

BGM_STYLES = [
    "cyberpunk_action",
    "fantasy_rpg_town",
    "epic_boss_battle",
    "ethereal_ambient",
    "retro_chiptune",
    "dark_dungeon",
]


def name_to_midi(name: str) -> int:
    s = name.strip().upper()
    if len(s) >= 2 and s[1] in ("#", "B"):
        pitch, oct_str = s[:2], s[2:]
    else:
        pitch, oct_str = s[:1], s[1:]
    octave = int(oct_str) if oct_str else 4
    return (octave + 1) * 12 + NOTE_MAP[pitch]


def midi_to_name(midi: int) -> str:
    return f"{NOTE_NAMES[midi % 12]}{(midi // 12) - 1}"


def scale_notes(root_midi: int, scale: str, octaves: int = 2) -> list[int]:
    intervals = SCALES.get(scale, SCALES["minor"])
    out: list[int] = []
    for o in range(octaves):
        for iv in intervals:
            out.append(root_midi + o * 12 + iv)
    return out


def build_triad(root_midi: int, scale: str, degree: int, add_seventh: bool = False) -> list[int]:
    intervals = SCALES.get(scale, SCALES["minor"])
    n = len(intervals)

    def deg_pitch(d: int) -> int:
        oct_shift, idx = divmod(d, n)
        return root_midi + oct_shift * 12 + intervals[idx]

    chord = [deg_pitch(degree), deg_pitch(degree + 2), deg_pitch(degree + 4)]
    if add_seventh:
        chord.append(deg_pitch(degree + 6))
    return chord


def compose_game_bgm(
    style: str = "cyberpunk_action",
    key: str = "D",
    bpm: float | None = None,
    bars: int = 8,
    seed: int = 42,
    loop_seamless: bool = True,
    sample_drum_path: str | None = None,
) -> dict[str, Any]:
    """Compose a complete multi-track seamless-looping instrumental Game BGM ProjectSpec."""
    rng = random.Random(seed)
    root_pc = NOTE_MAP.get(key.strip().upper(), 2)
    root_bass = 36 + root_pc  # C2..B2
    root_mid = 60 + root_pc   # C4..B4
    total_beats = bars * 4.0

    # Style profiles
    profiles: dict[str, dict[str, Any]] = {
        "cyberpunk_action": {
            "bpm": 128.0,
            "scale": "minor",
            "prog": [0, 5, 2, 6],  # i - VI - III - VII
            "pad": "omnisphere_choir",
            "bass": "reese_bass",
            "arp": "cyber_pluck",
            "lead": "supersaw_lead",
            "drums": "electronic",
        },
        "fantasy_rpg_town": {
            "bpm": 102.0,
            "scale": "lydian",
            "prog": [0, 4, 5, 3],
            "pad": "ethereal_strings",
            "bass": "warm_analog_pad",
            "arp": "crystal_bell",
            "lead": "fm_epiano",
            "drums": "light",
        },
        "epic_boss_battle": {
            "bpm": 144.0,
            "scale": "harmonic_minor",
            "prog": [0, 5, 3, 4],
            "pad": "omnisphere_choir",
            "bass": "reese_bass",
            "arp": "cyber_pluck",
            "lead": "supersaw_lead",
            "drums": "taiko_action",
        },
        "ethereal_ambient": {
            "bpm": 82.0,
            "scale": "dorian",
            "prog": [0, 3, 5, 4],
            "pad": "celestial_glass",
            "bass": "warm_analog_pad",
            "arp": "crystal_bell",
            "lead": "omnisphere_choir",
            "drums": "none",
        },
        "retro_chiptune": {
            "bpm": 138.0,
            "scale": "major",
            "prog": [0, 4, 5, 3],
            "pad": "warm_analog_pad",
            "bass": "acid_303",
            "arp": "chiptune_pulse",
            "lead": "chiptune_pulse",
            "drums": "electronic",
        },
        "dark_dungeon": {
            "bpm": 92.0,
            "scale": "phrygian",
            "prog": [0, 1, 0, 4],
            "pad": "dungeon_drone",
            "bass": "reese_bass",
            "arp": "crystal_bell",
            "lead": "ethereal_strings",
            "drums": "taiko_sparse",
        },
    }
    prof = profiles.get(style, profiles["cyberpunk_action"])
    eff_bpm = bpm or prof["bpm"]
    scale = prof["scale"]
    prog = prof["prog"]

    tracks: list[Track] = []

    # 1. Drums / Percussion
    drum_mode = prof["drums"]
    has_kick = False
    if drum_mode in ("electronic", "taiko_action"):
        has_kick = True
        kick_notes: list[Note] = []
        snare_notes: list[Note] = []
        hat_notes: list[Note] = []
        for bar in range(bars):
            b0 = bar * 4.0
            for beat in range(4):
                kick_notes.append(Note(b0 + beat, 0.35, 36, 0.95))
                if beat in (1, 3):
                    snare_notes.append(Note(b0 + beat, 0.25, 50, 0.85))
            # Syncopated extra kick at bar end
            if bar % 2 == 1:
                kick_notes.append(Note(b0 + 3.5, 0.25, 36, 0.78))
            # 16th/8th hi-hats with velocity groove
            for step in range(8):
                vel = 0.72 if step % 2 == 0 else 0.42
                hat_notes.append(Note(b0 + step * 0.5, 0.15, 72, vel))

        tracks.append(Track(name="kick", preset="punchy_kick", volume_db=-1.5, notes=kick_notes))
        tracks.append(
            Track(name="snare", preset="cyber_snare", volume_db=-4.0, send_reverb=0.18, notes=snare_notes)
        )
        tracks.append(Track(name="hihat", preset="crisp_hihat", volume_db=-8.5, pan=0.18, notes=hat_notes))

    if drum_mode in ("taiko_action", "taiko_sparse"):
        taiko_notes = []
        for bar in range(bars):
            b0 = bar * 4.0
            taiko_notes.append(Note(b0, 0.8, 38, 0.95))
            if drum_mode == "taiko_action":
                taiko_notes.append(Note(b0 + 1.5, 0.6, 41, 0.75))
                taiko_notes.append(Note(b0 + 2.5, 0.6, 38, 0.85))
                taiko_notes.append(Note(b0 + 3.5, 0.4, 43, 0.8))
            else:
                taiko_notes.append(Note(b0 + 2.5, 0.9, 36, 0.65))
        tracks.append(
            Track(name="taiko", preset="cinematic_taiko", volume_db=-3.5, send_reverb=0.35, notes=taiko_notes)
        )

    # Optional external Splice / Freesound sample percussion layer!
    if sample_drum_path:
        sample_notes = [Note(bar * 4.0, 4.0, 60, 0.85) for bar in range(bars)]
        sample_patch = {
            "name": "SpliceSampleLayer",
            "osc_a": {"enabled": False},
            "granular": {
                "enabled": True,
                "sample_path": sample_drum_path,
                "mode": "sampler",
                "pitch_track": False,
                "loop_sample": True,
                "level": 0.85,
            },
            "amp_env": {"attack": 0.002, "decay": 0.1, "sustain": 1.0, "release": 0.05},
        }
        tracks.append(Track(name="splice_layer", patch=sample_patch, volume_db=-5.0, notes=sample_notes))

    # 2. Omnisphere-style Atmospheric Pad / Chords
    pad_notes: list[Note] = []
    for bar in range(bars):
        deg = prog[bar % len(prog)]
        chord = build_triad(root_mid - 12, scale, deg, add_seventh=(style in ("ethereal_ambient", "fantasy_rpg_town")))
        for pitch in chord:
            pad_notes.append(Note(bar * 4.0, 3.9, pitch, 0.68))

    pad_auto = Automation(
        target="filter_cutoff_oct",
        points=[(0.0, -0.4), (total_beats * 0.5, 0.55), (total_beats, -0.4)],
    )
    tracks.append(
        Track(
            name="pad",
            preset=prof["pad"],
            volume_db=-7.5,
            send_reverb=0.35,
            sidechain_from="kick" if has_kick else None,
            sidechain_depth=0.45 if has_kick else 0.0,
            notes=pad_notes,
            automations=[pad_auto],
        )
    )

    # 3. Bassline
    bass_notes: list[Note] = []
    for bar in range(bars):
        deg = prog[bar % len(prog)]
        chord = build_triad(root_bass, scale, deg)
        root_n = chord[0]
        b0 = bar * 4.0
        if style in ("cyberpunk_action", "epic_boss_battle", "retro_chiptune"):
            # Driving 8th-note bass groove
            for step in range(8):
                n = root_n + (12 if step in (3, 7) else 0)
                vel = 0.9 if step % 2 == 0 else 0.72
                bass_notes.append(Note(b0 + step * 0.5, 0.42, n, vel))
        else:
            bass_notes.append(Note(b0, 3.8, root_n, 0.8))

    tracks.append(
        Track(
            name="bass",
            preset=prof["bass"],
            volume_db=-4.5,
            sidechain_from="kick" if has_kick else None,
            sidechain_depth=0.55 if has_kick else 0.0,
            notes=bass_notes,
        )
    )

    # 4. Arpeggio / Pluck Layer
    arp_notes: list[Note] = []
    step_len = 0.25 if style in ("cyberpunk_action", "epic_boss_battle", "retro_chiptune") else 0.5
    steps_per_bar = int(4.0 / step_len)
    for bar in range(bars):
        deg = prog[bar % len(prog)]
        chord = build_triad(root_mid, scale, deg)
        arp_seq = chord + [chord[0] + 12, chord[2], chord[1]]
        b0 = bar * 4.0
        for s in range(steps_per_bar):
            if style == "dark_dungeon" and s % 3 != 0:
                continue
            note_pitch = arp_seq[s % len(arp_seq)]
            vel = 0.78 if s % 4 == 0 else 0.55
            arp_notes.append(Note(b0 + s * step_len, step_len * 0.8, note_pitch, vel))

    tracks.append(
        Track(
            name="arp",
            preset=prof["arp"],
            volume_db=-8.0,
            pan=-0.22,
            send_delay=0.25,
            send_reverb=0.2,
            notes=arp_notes,
        )
    )

    # 5. Expressive Melody Lead (enters gently or runs motif across bars)
    if style != "dark_dungeon":
        melody_notes: list[Note] = []
        pool = scale_notes(root_mid, scale, octaves=2)
        # Create a memorable 2-bar motif and vary it across the piece
        motif_rhythms = [0.0, 0.75, 1.5, 2.0, 3.0, 4.0, 5.5, 6.5]
        motif_idx = [rng.randint(2, len(pool) - 3) for _ in motif_rhythms]
        for half in range(max(1, bars // 2)):
            base_b = half * 8.0
            for k, beat_off in enumerate(motif_rhythms):
                t = base_b + beat_off
                if t >= total_beats - 0.5:
                    break
                idx = motif_idx[k]
                if half % 2 == 1 and k >= 5:
                    idx = min(len(pool) - 1, idx + rng.choice([-1, 1, 2]))
                dur = 0.65 if k % 2 == 0 else 0.9
                melody_notes.append(Note(t, dur, pool[idx], 0.82))

        tracks.append(
            Track(
                name="lead",
                preset=prof["lead"],
                volume_db=-7.0,
                pan=0.16,
                send_delay=0.28,
                send_reverb=0.28,
                notes=melody_notes,
            )
        )

    project = Project(
        bpm=eff_bpm,
        duration_beats=total_beats,
        tail_sec=2.5,
        loop_seamless=loop_seamless,
        target_lufs=-14.0,
        seed=seed,
        tracks=tracks,
        master_fx=[
            {"type": "eq", "low_db": 1.0, "low_hz": 90.0, "mid_db": -0.5, "mid_hz": 400.0, "mid_q": 0.9, "high_db": 1.5, "high_hz": 8000.0},
            {"type": "compressor", "threshold_db": -12.0, "ratio": 2.5, "attack_ms": 15.0, "release_ms": 140.0, "makeup_db": 1.5},
        ],
    )
    return project.to_dict()
