"""Recorded single-note electric guitar articulations with natural timing."""
from functools import lru_cache
import json
import math

from .audio import RATE
from .frets import parse_phrase
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, pluck_dynamics, resample, sample

# Sounding start pitches. Limit extrapolation beyond the available bend takes.
BEND_RANGES = {-2: (59, 82), -1: (42, 84), 1: (41, 83), 2: (57, 82), 3: (66, 81)}
ARTICULATIONS = {"palm_mute": (40, 84), "tremolo_picking": (40, 84), "bend": (41, 84)}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"electric_techniques.json").read_text(encoding="utf8"))


def articulation(event):
    if event.get("voice") == "electric_guitar" and event.get("muted") is True:
        return "palm_mute"
    return event.get("articulation")


def validate(event):
    kind = event.get("articulation")
    if "bend_semitones" in event and kind != "bend":
        raise ValueError("bend_semitones requires bend")
    if "articulation" in event and kind != "pinch_harmonic":
        if not isinstance(kind, str) or kind not in ARTICULATIONS or event["voice"] != "electric_guitar":
            raise ValueError(f"expected electric_guitar with one of {tuple(ARTICULATIONS)}")
        if "pitch" not in event and "string" not in event:
            raise ValueError("supply pitch or string and fret")
        if event.get("muted") and kind != "palm_mute":
            raise ValueError("muted cannot be combined with this articulation")
    if kind == "bend":
        amount = event.get("bend_semitones", 2)
        if type(amount) is not int or amount not in BEND_RANGES:
            raise ValueError(f"bend_semitones must be one of {tuple(BEND_RANGES)}")
    if articulation(event) in ARTICULATIONS and (event.get("moves", []) != [] or "vibrato_cents" in event):
        raise ValueError("recorded electric articulations cannot carry moves or vibrato_cents")


def sounding_midi(event, pitch, unit, held):
    kind = articulation(event)
    delta = event.get("bend_semitones", 2) if kind == "bend" else 0
    if "string" in event:
        key, _ = parse_phrase(event, unit, held)
        if delta and event["fret"] == 0:
            raise ValueError("a bend needs a fretted note")
        key -= min(0, delta)  # A pre-bend starts above the fretted note.
    else:
        key = 69 + 12*math.log2(pitch/440)
    low, high = BEND_RANGES[delta] if delta else ARTICULATIONS[kind]
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{kind} start pitch outside MIDI range {low}–{high}")
    return key, delta


def play_take(kind, key, delta, string, velocity, held, tail, attack, take):
    choices = [(name, m) for name, m in catalog().items()
               if m["articulation"] == kind and m["bend_semitones"] == delta]

    def distance(item):
        name, meta = item
        penalty = .45 if string and f"_{string}s_" not in name else 0
        return abs(meta["midi"]-key) + penalty

    best = min(map(distance, choices))
    near = [(name, m) for name, m in choices if distance((name, m)) <= best+1e-6]
    name, meta = near[take % len(near)]
    source = sample("electric_techniques", name)
    step = BANK_RATE/RATE * 2**((key-meta["midi"])/12)
    if kind == "palm_mute":
        # The player already damps the string. Retain the actual pick and decay.
        sound = resample(source[:, None], step, held+tail)
    elif kind == "bend":
        sound = looped_sample(source, meta["loop_start"], step, held+tail,
                              decay=.96, decay_start=len(source)/(step*RATE))
    else:
        # Stop the picking hand at note-off. A long release must not add strokes.
        tail = min(tail, round(.024*RATE))
        sound = looped_sample(source, meta["loop_start"], step, held+tail)
    sound = pluck_dynamics(sound, velocity, False, False)
    return envelope(sound, held, tail, velocity, attack), name
