"""Steinway pedal-down recordings with independent key and damper releases."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, PROGRAMS, envelope, resample, roots, sample

ARTICULATIONS = ("sustain_pedal", "key_release", "pedal_noise", "glissando")
# Upper bounds on the take lengths, including the slowest allowed glissando.
ONE_SHOTS = {"key_release": RATE//2, "pedal_noise": 2*RATE, "glissando": 7*RATE}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"piano_techniques.json").read_text(encoding="utf8"))


def validate(event):
    from .engine import fields, number
    common = "voice articulation at duration gain velocity pan line "
    style = event.get("articulation")
    if "line" in event and (not isinstance(event["line"], str) or not event["line"].strip()):
        raise ValueError("piano line must be a non-empty name")
    if "articulation" not in event:
        fields(event, common+"pitch attack release key_release")
        number(event, "key_release", 0, 4, 0)
    elif style == "sustain_pedal":
        fields(event, common+"pedal_noise")
        number(event, "pedal_noise", 0, 4, 1)
    elif style == "key_release":
        fields(event, common+"pitch")
        if "pitch" not in event:
            raise ValueError("key_release requires pitch")
    elif style == "pedal_noise":
        fields(event, common+"action")
        if event.get("action") not in ("down", "up"):
            raise ValueError("pedal_noise requires action down or up")
    elif style == "glissando":
        fields(event, common+"direction speed")
        if event.get("direction", "up") not in ("up", "down"):
            raise ValueError("glissando direction must be up or down")
        number(event, "speed", .6, 1.6, 1)
    else:
        raise ValueError(f"piano articulation must be one of {ARTICULATIONS}")


def prepare_pedals(pedals, period):
    """Order intervals per keyboard and include adjacent passes for loop notes."""
    for line, spans in pedals.items():
        spans.sort()
        if period:
            spans = [(a+shift, b+shift) for shift in (-period, 0, period) for a, b in spans]
        if any(stop > start+1 for (_, stop), (start, _) in zip(spans, spans[1:])):
            raise ValueError(f"Overlapping sustain pedals on piano line {line or 'default'}")
        pedals[line] = spans


def windows(spans, offset, held):
    # A pedal can catch a key already down. Never recapture a damped note.
    return [(max(0, start-offset), stop-offset) for start, stop in spans
            if start < offset+held and stop > offset]


def midi(pitch):
    value = 69+12*math.log2(pitch/440)
    lo, hi = PROGRAMS["piano"][:2]
    if not lo-.001 <= value <= hi+.001:
        raise ValueError(f"piano pitch outside MIDI range {lo}–{hi}")
    return value


def read(name, used, step=BANK_RATE/RATE, limit=120*RATE):
    info = catalog()[name]
    if used is not None:
        used.add(name)
    return resample(sample(info["bank"], info.get("sample", name)), step, limit)


def fade(sound):
    n = min(len(sound)//2, round(.006*RATE))
    if n:
        sound[:n] *= np.linspace(0, 1, n)[:, None]
        sound[-n:] *= np.linspace(1, 0, n)[:, None]
    return sound


def gesture(event, pitch, velocity, take, n, limit, used):
    """Pedal controls play both edges once, independently of chord size."""
    style = event["articulation"]
    if style == "sustain_pedal":
        level = event.get("pedal_noise", 1)
        if not level:
            return np.empty((0, 2))
        down = fade(read(f"pedal_down_{take%4}", used, limit=limit))
        sound = down*level
        if n < limit:
            up = fade(read(f"pedal_up_{take%4}", used, limit=limit-n))
            sound = np.pad(sound, ((0, max(0, n+len(up)-len(sound))), (0, 0)))
            sound[n:n+len(up)] += up*level
    elif style == "key_release":
        sound = fade(read(f"key_release_{round(midi(pitch))}", used, limit=n))
        return sound*(velocity/90)**.8
    elif style == "pedal_noise":
        sound = fade(read(f"pedal_{event['action']}_{take%4}", used, limit=n))
    else:
        from .sampler import stretch
        direction = event.get("direction", "up")
        names = [name for name, meta in catalog().items() if meta.get("direction") == direction]
        signal = read(names[take % len(names)], used)
        speed = event.get("speed", 1)
        if speed != 1:
            signal = stretch(signal, round(len(signal)/speed))
        sound = fade(signal[:n])
    return sound*(velocity/90)**1.25


def note(pitch, velocity, held, tail, attack, spans, key_level, limit, used):
    """Release the key at note-off and damp the strings at the later pedal lift."""
    key = midi(pitch)
    root = min(roots("piano"), key=lambda k: abs(k-key))
    layer = int(velocity >= 58) + int(velocity >= 98)
    step = (BANK_RATE/RATE)*2**((key-root)/12)
    stop = max(held, spans[-1][1]) if spans else held
    length = min(limit, stop+tail)
    sound = np.zeros((length, 2))
    if not spans or spans[0][0] > 0 or spans[0][1] < held:
        dry = resample(sample("piano", f"{root}_{layer}"), step, length)
        sound[:len(dry)] = dry
    if spans:
        # Run both takes from the original attack, even when the foot arrives
        # late. Crossfade at each pedal change without striking the key again.
        wet = read(f"sustain_{root}_{layer}", used, step, length)
        for start, end in spans:
            last = min(len(wet), end if end < held else length)
            if last <= start:
                continue
            phase = np.full((last-start, 1), math.pi/2)
            width = min(len(phase)//2, round(.045*RATE))
            if width and start:
                phase[:width, 0] = np.linspace(0, math.pi/2, width)
            if width and end < held:
                phase[-width:, 0] = np.linspace(math.pi/2, 0, width)
            sound[start:last] *= np.cos(phase)
            sound[start:last] += wet[start:last]*np.sin(phase)
    damper = None
    if root <= 84 and length > stop:
        damper = read(f"damper_{root}_{layer}", used, step, length-stop)
        damper *= math.exp(-max(0, stop-held)/(RATE*3))
    sound = envelope(sound, stop, length-stop, velocity, attack, damper)
    if key_level and held < limit:
        noise = fade(read(f"key_release_{round(key)}", used, limit=limit-held))
        if held+len(noise) > len(sound):
            sound = np.pad(sound, ((0, held+len(noise)-len(sound)), (0, 0)))
        sound[held:held+len(noise)] += noise*key_level*(velocity/90)**.8
    return sound
