"""Iowa marimba recordings. A double is the last two attacks of a real roll."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, PROGRAMS, envelope, resample, sample, sustain

ARTICULATIONS = ("single_stroke", "double_stroke", "roll", "dead_stroke")
# Upper bounds including transposition. Only explicit roll durations extend a take.
ONE_SHOTS = dict(single_stroke=4*RATE, double_stroke=3*RATE, roll=13*RATE, dead_stroke=RATE)


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"marimba_techniques.json").read_text(encoding="utf8"))


def validate(event):
    from .engine import fields, number
    style = event["articulation"]
    if style not in ARTICULATIONS:
        raise ValueError(f"marimba articulation must be one of {ARTICULATIONS}")
    fields(event, "voice articulation at pitch velocity gain pan attack duration release"
           + (" gap_ms" if style == "double_stroke" else ""))
    if "pitch" not in event:
        raise ValueError("marimba strokes require pitch")
    if "release" in event and "duration" not in event:
        raise ValueError("release needs a duration to start from")
    if "gap_ms" in event:
        number(event, "gap_ms", 60, 180)


def select(style, pitch, velocity):
    midi = 69+12*math.log2(pitch/440)
    low, high = PROGRAMS["marimba"][:2]
    if not low-.001 <= midi <= high+.001:
        raise ValueError(f"marimba pitch outside MIDI range {low}–{high}")
    if style == "dead_stroke":
        dynamic = "pp" if velocity < 76 else "ff"
    elif style == "double_stroke":
        dynamic = "mf" if velocity < 98 else "ff"
    else:
        dynamic = "pp" if velocity < 58 else "mf" if velocity < 98 else "ff"
    choices = ((name, meta) for name, meta in catalog().items()
               if meta["articulation"] == style and meta["dynamic"] == dynamic)
    return min(choices, key=lambda item: abs(item[1]["root"]-midi))


def retime_pair(sound, gap, requested):
    """Move the second attack and its decay together, stretching only the gap."""
    from .sampler import stretch_interval
    if gap == requested:
        return sound
    # Both attacks have a 7 ms lead-in. Leave the first transient intact.
    start = RATE//40
    overlap = RATE//250
    if gap <= start+overlap or gap+overlap >= len(sound):
        raise ValueError("Double stroke is missing its second attack")
    middle = stretch_interval(sound[start:gap+overlap], requested-start+overlap)
    u = np.linspace(0, 1, overlap)[:, None]
    middle[-overlap:] += (sound[gap:gap+overlap]-middle[-overlap:])*u
    return np.concatenate((sound[:start], middle, sound[gap+overlap:]))


def timed_roll(sound, last, held, tail):
    """Stop the alternating strikes at note-off and retain the bar's recorded decay."""
    body = sound[:last]
    if held > len(body):
        body = sustain(body, held)
    if not tail:
        return body[:held]
    # The decay starts after the final impact, so no new hit can occur in release.
    ring = sound[last+RATE//25:last+RATE//25+tail]
    fade = min(held//2, len(ring)//3, RATE//40)
    out = np.concatenate((body[:held], ring))
    if fade:
        phase = np.linspace(0, 1, fade)[:, None]
        ending = sound[last+RATE//25-fade:last+RATE//25]
        out[held-fade:held] += (ending-out[held-fade:held])*phase
    return out


def stroke(event, pitch, velocity, held, tail, attack, used, adaptations):
    style = event["articulation"]
    name, meta = select(style, pitch, velocity)
    if used is not None:
        used.add(name)
    pcm = sample("marimba_techniques", meta["sample"])[meta.get("offset", 0):]
    ratio = pitch/meta["hz"]
    step = BANK_RATE/RATE*ratio
    if style == "double_stroke":
        if adaptations is not None:
            adaptations.add("double_stroke from the last two consecutive hits of a marimba roll")
        sound = resample(pcm, step, ONE_SHOTS[style])
        if "gap_ms" in event:
            sound = retime_pair(sound, round(meta["gap_ms"]*RATE/(1000*ratio)),
                                round(event["gap_ms"]*RATE/1000))
        # Fade in the small residual vibration preceding the first impact.
        attack = max(attack, .006/ratio)
        sound = sound[:held+tail]
    elif style == "roll" and "duration" in event:
        last = round(meta["last_ms"]*RATE/(1000*ratio))
        sound = resample(pcm, step, last+RATE//25+tail)
        sound = timed_roll(sound, last, held, tail)
    else:
        sound = resample(pcm, step, held+tail)
    return envelope(sound, held, tail, velocity, attack, ended=style == "roll")
