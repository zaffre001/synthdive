"""Recorded thumb slaps, finger pops and damped bass strokes."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .frets import parse_phrase, stroke
from .instruments import BANK_RATE, BANKS, envelope, pluck_dynamics, resample, sample

VOICES = ("finger_bass", "pick_bass")
ARTICULATIONS = {"slap": (26, 43), "pop": (33, 55), "ghost_note": (26, 55)}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"bass_techniques.json").read_text(encoding="utf8"))


def validate(event):
    if event["voice"] not in VOICES:
        raise ValueError("bass articulations require finger_bass or pick_bass")
    if event["articulation"] != "ghost_note" and not ("pitch" in event or "string" in event):
        raise ValueError("slap and pop require pitch or string and fret")
    if event.get("moves", []) != [] or event.get("muted") or {"bend_semitones", "vibrato_cents"} & event.keys():
        raise ValueError("bass articulations cannot carry moves, muted, bend_semitones or vibrato_cents")


def zone(event, pitch, unit, held, velocity):
    style = event["articulation"]
    low, high = ARTICULATIONS[style]
    if "string" in event:
        key, _ = parse_phrase(event, unit, held, high)
    elif "pitch" in event:
        key = 69 + 12*math.log2(pitch/440)
    else:
        key = 28  # Unspecified dead stroke on the low E string.
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{style} outside MIDI range {low}–{high}")
    layer = None
    if style == "ghost_note":
        layer = "p" if velocity < 64 else "f" if velocity < 96 else "x"
    choices = [(name, m) for name, m in catalog().items()
               if m["articulation"] == style and m.get("layer") == layer]
    # An unpitched slap ghost can rotate through all eight takes.
    root = min((m.get("midi", 0) for _, m in choices), key=lambda n: abs(n-key))
    return key, tuple(name for name, m in choices if m.get("midi", 0) == root)


def ring(attack, key, frames):
    """Continue a short attack with a phase-matched body, skipping the pluck."""
    end = min(round(.185*RATE), len(attack)-round(.011*RATE))
    start = round(.56*end)
    if frames <= start:
        return attack[:frames].copy()
    ref = attack[start:end]
    body = stroke("finger_bass", key, frames-start, .095, match=ref).mean(axis=1, keepdims=True)
    overlap = min(len(body), len(ref))
    rms = np.sqrt(np.mean(ref**2))
    body *= min(2., .84*rms/max(.001, np.sqrt(np.mean(body[:overlap]**2))))
    body *= np.exp(-np.arange(len(body))[:, None]/(.72*RATE))
    fade = np.sin(np.linspace(0, np.pi/2, len(ref))[:overlap, None])**2
    body[:overlap] = ref[:overlap]*(1-fade) + body[:overlap]*fade
    return np.concatenate([attack[:start], body])


def play_take(name, key, velocity, held, tail, attack):
    meta = catalog()[name]
    source = sample("bass_techniques", name)[:, None]
    if meta["articulation"] == "ghost_note":
        # Keep the percussive spectrum and natural damping at the recorded speed.
        sound = resample(source, BANK_RATE/RATE, held+tail)
    else:
        pitch = 440*2**((key-69)/12)
        raw = resample(source, BANK_RATE/RATE*pitch/meta["hz"], RATE)
        sound = ring(raw, key, held+tail)
        sound = pluck_dynamics(sound, velocity, False, False)
    return envelope(sound, held, tail, velocity, attack)
