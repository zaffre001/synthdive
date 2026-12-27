"""Play recorded pinch harmonics by sounding pitch, independent of fret pitch."""
from functools import lru_cache
import json
import math

from . import whammy
from .audio import RATE
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, sample

PINCH_RANGES = {"electric_guitar": (76, 93), "finger_bass": (57, 72), "pick_bass": (57, 72)}


@lru_cache(maxsize=1)
def takes():
    return json.loads((BANKS/"harmonics.json").read_text(encoding="utf8"))


def pinch(voice, pitch, velocity, held, tail, attack, take, event=None, unit=1):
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
    step = BANK_RATE*pitch/(RATE*root)
    if event and "whammy" in event:
        sound = whammy.play(event, unit, source, start, step, held+tail, decay=5.5)
    else:
        sound = looped_sample(source, start, step, held+tail, decay=5.5)
    return envelope(sound, held, tail, velocity, attack), name
