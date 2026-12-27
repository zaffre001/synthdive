"""Shinyguitar DI plucks, dead strokes and strummed fifths."""
from functools import lru_cache
import json
import math

import numpy as np

from . import whammy
from .audio import RATE
from .frets import GUITAR, fret_pitch, render_phrase, string_id
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, pluck_dynamics, resample, sample

RANGES = {"picking": (40, 84), "ghost_note": (40, 84), "power_chord": (40, 77)}
ROOTS = (40, *range(42, 85, 3))
ONE_SHOTS = {"ghost_note": round(.16*RATE)}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"picking.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def cabinet():
    """Short speaker response with a low-mid cut and upper-mid pick presence."""
    freq = np.fft.rfftfreq(385, 1/RATE)
    db = np.interp(freq, [0, 68, 145, 360, 500, 800, 1100, 2000, 2800, 4100, 5800, 20000],
                         [-38, -5, -2, -8, -10, -8, -3, 6, 7, 0, -10, -35])
    return np.fft.fftshift(np.fft.irfft(10**(db/20), 385))*np.hanning(385)


def speaker(sound, drive):
    if not drive or len(sound) < len(cabinet()):
        return sound
    amount = min(1., drive/.55)
    wet = np.column_stack([np.convolve(channel, cabinet(), "same") for channel in sound.T])
    # Taper the edges exposed by the centered filter at note boundaries.
    wet[:16] *= np.linspace(0, 1, 16)[:, None]
    wet[-48:] *= np.linspace(1, 0, 48)[:, None]
    return sound*(1-amount) + wet*amount


def voicing(event):
    """Resolve the sounding keys, or the string of a dead stroke (None for a rake)."""
    from .engine import fields, hz, number
    style = event["articulation"]
    chord = style == "power_chord"
    common = "voice articulation at duration gain pan drive velocity release attack pitch string fret"
    if style == "picking":
        common += " whammy"
    if style == "picking" and "string" in event:
        common += " moves vibrato_cents"
    fields(event, common + (" direction strum_ms include_octave" if chord else ""))
    if chord:
        if event.get("direction", "down") not in ("down", "up"):
            raise ValueError("power_chord direction must be down or up")
        if type(event.get("include_octave", True)) is not bool:
            raise ValueError("include_octave must be a boolean")
        if "strum_ms" in event:
            number(event, "strum_ms", 0, 80)

    string = event.get("string")
    if "string" in event or "fret" in event:
        string_id(event)
        key = fret_pitch(event, event.get("fret"))
    elif "pitch" in event:
        key = 69+12*math.log2(hz(event["pitch"])/440)
    elif style == "ghost_note":
        return (None,)
    else:
        raise ValueError(f"{style} requires pitch or string and fret")

    low, high = RANGES[style]
    if chord and event.get("include_octave", True):
        high = 72
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{style} root outside MIDI range {low}–{high}")
    if style == "ghost_note":
        # A written pitch selects a string, never retunes a percussive hit.
        return (string or next(i for i, base in enumerate(GUITAR, 1) if key >= base-.001),)
    if not chord:
        return (key,)
    keys = (key, key+7, key+12) if event.get("include_octave", True) else (key, key+7)
    if string is not None:
        # The G to B interval changes the usual two-fret reach to three.
        if string < len(keys) or any(k-GUITAR[string-1-i] > 20 for i, k in enumerate(keys)):
            raise ValueError("power_chord needs adjacent strings within 20 frets")
    return keys


def ghost_zone(string, velocity):
    if string is not None:
        return string
    return "soft" if velocity <= 64 else "medium" if velocity <= 96 else "hard"


def play(event, keys, velocity, held, tail, attack, takes, used, unit=1, transitions=None):
    def choose(prefix, count):
        # Keep each sample zone's alternation independent, including chord voices.
        take = takes.get(prefix, 0)
        takes[prefix] = take+1
        return 1+take % count

    def read(name):
        if used is not None:
            used.add(name)
        return sample("picking", name)

    def pick(key, level, length):
        root = min(ROOTS, key=lambda k: abs(k-key))
        prefix = f"{root}_vl{1+(level-1)//32}"
        rr = choose(prefix, 4)
        name = f"{prefix}_rr{rr}"
        meta = catalog()[name]
        source = read(name)
        step = BANK_RATE/RATE*2**((key-root-meta["cents"]/100)/12)
        def initial(frames, positions=None):
            return looped_sample(source, meta["loop_start"], step, frames, decay=1.45,
                                 decay_start=len(source)/(step*RATE), positions=positions)

        if event.get("moves", []) != [] or event.get("vibrato_cents"):
            # One pick for the whole run, without damper noise at each move.
            return render_phrase(event, unit, held, tail, level, attack, transitions, initial)
        if "whammy" in event:
            sound = whammy.play(event, unit, source, meta["loop_start"], step, length+tail,
                                decay=1.45, decay_start=len(source)/(step*RATE))
        else:
            sound = initial(length+tail)
        damper = None
        if tail:
            release = read(f"{root}_release_rr{rr}")
            damper = resample(release[:, None], BANK_RATE/RATE, tail)
            damper *= math.exp(-length/(1.4*RATE))
        return envelope(sound, length, tail, level, attack, damper)

    if event["articulation"] == "ghost_note":
        prefix = f"ghost_{ghost_zone(keys[0], velocity)}"
        source = read(f"{prefix}_rr{choose(prefix, 5)}")
        sound = resample(source[:, None], BANK_RATE/RATE, held+tail)
        sound = pluck_dynamics(sound, velocity, False, False)
        return envelope(sound, held, tail, velocity, attack)
    if len(keys) == 1:
        return pick(keys[0], velocity, held)

    # Faster strokes under a harder pick. All strings are lifted together.
    gap = (10-5*velocity/127)*(len(keys)-1)
    spread = round(event.get("strum_ms", gap)*RATE/1000)
    if "strum_ms" not in event:
        spread = min(spread, held//2)
    if spread >= held-1:
        raise ValueError("strum_ms must fit inside duration")
    if event.get("direction") == "up":
        keys = keys[::-1]
    sound = np.zeros((held+tail, 1))
    for i, key in enumerate(keys):
        start = round(spread*i/(len(keys)-1))
        sound[start:] += pick(key, max(1, velocity-5*i), held-start)
    # Sum the pickup signal before the engine's single amp/speaker stage.
    return sound/math.sqrt(len(keys))
