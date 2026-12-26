"""Play recorded pinch harmonics by sounding pitch, independent of fret pitch."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, envelope, interpolate, sample

PINCH_RANGES = {"electric_guitar": (76, 93), "finger_bass": (57, 72), "pick_bass": (57, 72)}


@lru_cache(maxsize=1)
def takes():
    return json.loads((BANKS/"harmonics.json").read_text(encoding="utf8"))


def pinch(voice, pitch, velocity, held, tail, attack, take):
    low, high = PINCH_RANGES[voice]
    midi = 69 + 12*math.log2(pitch/440)
    if not low-.001 <= midi <= high+.001:
        raise ValueError(f"pinch_harmonic pitch outside MIDI range {low}–{high}")
    family = "bass" if voice.endswith("_bass") else "guitar"
    bank = takes()
    choices = [k for k in bank if k.startswith(family+"-")]
    root = min((bank[k]["hz"] for k in choices), key=lambda f: abs(math.log2(pitch/f)))
    choices = [k for k in choices if bank[k]["hz"] == root]
    name = choices[take % len(choices)]
    source = sample("harmonics", name)
    start = bank[name]["loop_start"]
    # Append interpolation guards from the loop rather than the initial attack.
    padded = np.r_[source, source[start:start+2]][:, None]
    step = BANK_RATE*pitch/(RATE*root)
    sound = np.empty((held+tail, 1))
    for first in range(0, len(sound), RATE):
        block = sound[first:first+RATE]
        pos = np.arange(first, first+len(block))*step
        wrap = pos >= len(source)
        pos[wrap] = start + (pos[wrap]-start) % (len(source)-start)
        block[:] = interpolate(padded, pos)
        block *= np.exp(-np.arange(first, first+len(block))[:, None]/(RATE*5.5))
    return envelope(sound, held, tail, velocity, attack), name
