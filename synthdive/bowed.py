"""Recorded bow strokes and connected string lines."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .legato import blend, connected
from .instruments import (BANK_RATE, BANKS, PROGRAMS, envelope, play,
                          resample, sample, sustain)

ARTICULATIONS = dict.fromkeys(("legato", "staccato", "tremolo", "vibrato"), PROGRAMS["strings"][:2])


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"string_techniques.json").read_text(encoding="utf8"))


def validate(event):
    style = event["articulation"]
    if not isinstance(style, str) or style not in ARTICULATIONS:
        raise ValueError(f"strings articulation must be one of {tuple(ARTICULATIONS)}")
    if "pitch" not in event or {"bend_semitones", "string", "fret", "moves"} & event.keys():
        raise ValueError("bowed strings require pitch without fretted techniques")


def midi(pitch):
    key = 69 + 12*math.log2(pitch/440)
    low, high = PROGRAMS["strings"][:2]
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"strings pitch outside MIDI range {low}–{high}")
    return key


def stroke(style, pitch, velocity, held, tail, attack, take, used):
    key = midi(pitch)
    options = [(name, m) for name, m in catalog().items() if m["articulation"] == style]
    root = min((m["root"] for _, m in options), key=lambda k: (abs(k-key), k))
    rr = take % 2 if style == "staccato" else 0
    layers = {m["layer"]: name for name, m in options if m["root"] == root and m["take"] == rr}
    step = (BANK_RATE/RATE) * 2**((key-root)/12)
    # Keep solo vibrato coherent and short strokes discrete. Only blend sections.
    if style != "tremolo" or len(layers) == 1:
        name = layers[int(velocity >= 78)] if len(layers) == 2 else next(iter(layers.values()))
        weights = [(name, 1.)]
    else:
        angle = min(1, max(0, (velocity-52)/50)) * math.pi/2
        weights = [(layers[0], math.cos(angle)), (layers[1], math.sin(angle))]
    sound = None
    for name, level in weights:
        if level < 1e-8:
            continue
        wave = resample(sample("string_techniques", name), step, held+tail)
        if style != "staccato":
            wave = sustain(wave, held+tail)
        if used is not None:
            used.add(name)
        sound = level*wave if sound is None else sound + level*wave
    return envelope(sound, held, tail, velocity, attack)


def transition(sound, key, join, velocity, used):
    delta = round(join.target-key)
    if abs(delta) not in (1, 2) or abs(join.target-key-delta) > .03:
        return  # Other intervals use only the continuous bow crossfade.
    choices = [(name, m["root"]) for name, m in catalog().items()
               if m["articulation"] == "legato" and m["target"]-m["root"] == delta]
    name, root = min(choices, key=lambda item: abs(item[1]-key))
    source = sample("string_techniques", name)
    blend(sound, key, join, velocity, source, root, catalog()[name]["cents"], 1.12)
    if used is not None:
        used.add(name)


def legato(pitch, velocity, held, tail, attack, incoming, outgoing, used):
    def body(length, release, onset):
        return play("strings", pitch, velocity, length, release, onset)

    def change(sound, join):
        transition(sound, midi(pitch), join, velocity, used)

    return connected(body, change, held, tail, attack, incoming, outgoing)
