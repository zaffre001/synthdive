"""Harp gestures, individually rolled strings and sampled technique layers."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, envelope, play, resample, roots, sample

ARTICULATIONS = ("glissando", "arpeggio", "harmonic", "mute")
RANGES = {"harmonic": (60, 84), "mute": (43, 65)}
ONE_SHOTS = {"glissando": 7*RATE, "arpeggio": 8*RATE, "mute": 2*RATE}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"harp_techniques.json").read_text(encoding="utf8"))


def validate(event):
    from .engine import fields, hz, number
    common = "voice articulation at duration gain velocity pan "
    style = event["articulation"]
    if style == "arpeggio" and "pitches" in event:
        fields(event, common+"pitches spread direction release attack")
        pitches = event["pitches"]
        if not isinstance(pitches, list) or not 2 <= len(pitches) <= 8:
            raise ValueError("arpeggio requires 2 to 8 pitches")
        for value in pitches:
            hz(value)
        if event.get("direction", "up") not in ("up", "down"):
            raise ValueError("arpeggio direction must be up or down")
        duration = number(event, "duration", .001, 600)
        if number(event, "spread", .001, 600, min(.3, duration*.6)) >= duration:
            raise ValueError("spread must be shorter than duration")
    elif style in ("glissando", "arpeggio"):
        fields(event, common+("speed direction" if style == "glissando" else "speed"))
        if event.get("direction", "up") not in ("up", "down", "up_down"):
            raise ValueError("glissando direction must be up, down or up_down")
        number(event, "speed", .6, 1.6, 1)
    elif style in ("harmonic", "mute"):
        fields(event, common+("pitch attack release" if style == "harmonic" else "pitch"))
        if "pitch" not in event:
            raise ValueError(f"{style} requires a sounding pitch")
    else:
        raise ValueError(f"harp articulation must be one of {ARTICULATIONS}")


def gesture(event, pitch, velocity, take, n, tail, attack, unit, used, adaptations):
    from .engine import hz
    from .sampler import stretch
    style = event["articulation"]

    def read(name, limit, ratio=1):
        if used is not None:
            used.add(name)
        return resample(sample("harp_techniques", name), BANK_RATE/RATE*ratio, limit)

    def pluck(frequency, level, held):
        if used is not None:
            key = min(roots("harp"), key=lambda k: abs(k-69-12*math.log2(frequency/440)))
            used.add(f"harp/{key}_{int(level >= 83)}")
        return play("harp", frequency, level, held, tail, attack)

    if "pitches" in event:
        if adaptations is not None:
            adaptations.add("arpeggio from individual concert harp notes")
        notes = sorted(map(hz, event["pitches"]), reverse=event.get("direction") == "down")
        spread = event.get("spread", min(.3, event["duration"]*.6))
        last = round(spread*unit*RATE)
        if last >= n or last < len(notes)-1:
            raise ValueError("spread must fit distinct attacks inside duration")
        sound = np.zeros((n+tail, 2))
        for i, frequency in enumerate(notes):
            u = i/(len(notes)-1)
            offset = round(last*u)
            level = max(1, velocity-round(7*(1-u)))
            stroke = pluck(frequency, level, n-offset)
            sound[offset:offset+len(stroke)] += stroke
        return sound/math.sqrt(len(notes))

    if style in ("glissando", "arpeggio"):
        name = style
        if style == "glissando":
            direction = event.get("direction", "up")
            choices = [k for k, m in catalog().items() if m.get("direction") == direction]
            name = choices[take % len(choices)]
        speed = event.get("speed", 1)
        sound = read(name, n if speed == 1 else ONE_SHOTS[style])
        if speed != 1:
            sound = stretch(sound, round(len(sound)/speed))[:n]
        return envelope(sound, n, 0, velocity, attack)

    midi = 69+12*math.log2(pitch/440)
    lo, hi = RANGES[style]
    if not lo-.001 <= midi <= hi+.001:
        raise ValueError(f"harp {style} pitch outside MIDI range {lo}–{hi}")
    if style == "harmonic":
        name = "harmonic_loud" if velocity >= 83 else "harmonic_soft"
    else:
        choices = [(m["root"], k) for k, m in catalog().items() if k.startswith("mute_")]
        _, name = min(choices, key=lambda pair: abs(pair[0]-midi))
    ratio = pitch/catalog()[name]["hz"]
    return envelope(read(name, n+tail, ratio), n, tail, velocity, attack)
