"""CC0 everyday recordings. A score slices, repitches, filters and layers them."""
from functools import lru_cache
import json
import math
from pathlib import Path

import numpy as np

from .audio import RATE
from .recordings import bank as bank_file

BANK_RATE = 32000
BANKS = Path(__file__).with_name("banks")
FIELDS = ("at duration voice clip start rate reverse lowpass highpass lowpass_end highpass_end "
          "resonance swell swell_depth swell_cutoff decay attack release gain pan")
# Synthesized raw material, shaped like the recordings by moving filters and swells.
NOISE = {"white_noise": 0, "pink_noise": .5}


@lru_cache(maxsize=1)
def catalog():
    """Clip name -> seconds, ambient flag, hit times and source credit."""
    clips = json.loads((BANKS / "foley.json").read_text(encoding="utf8"))
    for name in NOISE:
        clips[name] = dict(seconds=8.0, ambient=True, hits=[], category="electronic", title=name, author="synthdive",
                           source="generated", license="CC0 1.0")
    return clips


@lru_cache(maxsize=64)
def clip(name):
    if name in NOISE:
        spectrum = np.fft.rfft(np.random.default_rng(len(name)).standard_normal(8*BANK_RATE))
        spectrum[1:] /= np.arange(1, len(spectrum))**NOISE[name]
        sound = np.fft.irfft(spectrum)
        return .25 * sound / sound.std()
    with np.load(bank_file("foley")) as bank:
        return bank[name].astype(float) / 32768


def hit(name, index=0):
    """Clip time of a detected transient, backed off to keep its leading edge."""
    return max(0, catalog()[name]["hits"][index] - .004)


def value(event, key, low, high, default=None):
    x = event.get(key, default)
    if type(x) not in (float, int) or not low <= x <= high:
        raise ValueError(f"{key} must be a number in [{low}, {high}]")
    return x


def sweep(sound, low, low_end, high, high_end, peak, octaves, size=1024, hop=256):
    """Filter whose cutoffs glide over the event, applied in overlapping windows."""
    total = len(sound)
    window = np.hanning(size+1)[:size]
    padded = np.pad(sound, (size, size))
    starts = np.arange(0, len(padded)-size+1, hop)
    centre = np.clip(starts - size//2, 0, total-1)
    u = centre / max(1, total-1)
    shift = 2.0**octaves[centre]
    low_t = np.clip(low * (low_end/low)**u * shift, 20, 20000)[:, None]
    high_t = np.clip(high * (high_end/high)**u * (shift if high > 20 or high_end > 20 else 1),
                     20, 20000)[:, None]
    freq = np.maximum(np.fft.rfftfreq(size, 1/RATE), 1e-9)[None]
    shape = 1 / np.sqrt((1 + (freq/low_t)**8) * (1 + (high_t/freq)**8))
    # Resonance: a narrow boost of up to 24 dB riding on the low-pass cutoff.
    shape *= 1 + (10**(1.2*peak)-1) * np.exp(-.5*(np.log2(freq/low_t)/.12)**2)
    frames = np.fft.irfft(np.fft.rfft(padded[starts[:, None]+np.arange(size)]*window)*shape, n=size)
    out = np.zeros(len(padded))
    norm = np.zeros(len(padded))
    for start, frame in zip(starts, frames*window):
        out[start:start+size] += frame
        norm[start:start+size] += window*window
    return (out / np.maximum(norm, 1e-9))[size:size+total]


def add_clip(mix, event, length, unit, loop):
    """Mix one foley event in place and return the frames it produced."""
    if event.keys() - set(FIELDS.split()):
        raise ValueError(f"foley fields: {FIELDS}")
    name = event.get("clip")
    if not isinstance(name, str) or name not in catalog():
        raise ValueError(f"clip must be one of {tuple(catalog())}")
    info = catalog()[name]
    frames = len(mix)
    offset = round(value(event, "at", 0, length, 0)*unit*RATE)
    if offset >= frames:
        raise ValueError("Event outside project")
    rate = value(event, "rate", .25, 4, 1)
    reverse = event.get("reverse", False)
    if type(reverse) is not bool:
        raise ValueError("reverse must be a boolean")
    step = rate * BANK_RATE / RATE
    source = clip(name)[round(value(event, "start", 0, info["seconds"]-.002, 0)*BANK_RATE):]
    available = int((len(source)-1) / step)
    tail = round(RATE * value(event, "release", 0, 3, .02))
    if "duration" in event:
        n = round(value(event, "duration", .001, length)*unit*RATE)
        if not loop and offset+n > frames+1:
            raise ValueError("Event outside project")
    else:
        n = max(1, available-tail)
    if not loop:
        n = min(n, frames-offset)
        tail = min(tail, frames-offset-n)
    total = n + tail
    if info["ambient"] and total > available:
        # Crossfade the end of the bed into its start and repeat it.
        fade = min(len(source)//4, BANK_RATE//4)
        u = np.linspace(0, math.pi/2, fade)
        body = source[fade:].copy()
        body[-fade:] = body[-fade:]*np.cos(u) + source[:fade]*np.sin(u)
        source = np.tile(body, math.ceil((total*step+2) / len(body)))
    total = min(total, int((len(source)-1) / step))
    span = source[:int(total*step)+2]
    sound = np.interp(np.arange(total)*step, np.arange(len(span)), span[::-1] if reverse else span)
    low = value(event, "lowpass", 20, 20000, 20000)
    high = value(event, "highpass", 20, 20000, 20)
    low_end = value(event, "lowpass_end", 20, 20000, low)
    high_end = value(event, "highpass_end", 20, 20000, high)
    peak = value(event, "resonance", 0, 1, 0)
    rate_hz = value(event, "swell", .02, 20, .02)
    depth = value(event, "swell_depth", 0, 1, .5) if "swell" in event else 0
    bend = value(event, "swell_cutoff", 0, 4, 0)
    if {"swell_depth", "swell_cutoff"} & event.keys() and "swell" not in event:
        raise ValueError("swell_depth and swell_cutoff require swell")
    # The swell starts at its trough and rolls in, like a wave or a gust.
    wave = .5 - .5*np.cos(2*math.pi*rate_hz*np.arange(total)/RATE)
    if (low, high, peak, bend) != (low_end, high_end, 0, 0):
        sound = sweep(sound, low, low_end, high, high_end, peak, bend*(wave-.5))
    elif low < 20000 or high > 20:
        # Zero-phase fourth-order slopes keep layered transients aligned.
        freq = np.maximum(np.fft.rfftfreq(total, 1/RATE), 1e-9)
        shape = 1 / np.sqrt((1 + (freq/low)**8) * (1 + (high/freq)**8))
        sound = np.fft.irfft(np.fft.rfft(sound)*shape, n=total)
    sound = sound * (1 - depth*(1-wave))
    if "decay" in event:
        sound *= np.exp(-np.arange(total) / (RATE*value(event, "decay", .001, 10, None)))
    fade = min(total//2, max(2, round(value(event, "attack", 0, 10, .001)*RATE)))
    sound[:fade] *= np.linspace(0, 1, fade)
    if total > n:
        sound[n:] *= (1 - np.arange(total-n)/tail)**2
    end = min(total//2, round(.003*RATE))
    sound[-end:] *= np.linspace(1, 0, end)
    pan = (value(event, "pan", -1, 1, 0)+1)*math.pi/4
    stereo = sound[:, None] * (value(event, "gain", 0, 4, 1) * np.array([math.cos(pan), math.sin(pan)]))
    while len(stereo):
        count = min(len(stereo), frames-offset)
        mix[offset:offset+count] += stereo[:count]
        if not loop:
            break
        stereo = stereo[count:]
        offset = 0
    return total
