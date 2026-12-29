"""Stereo acoustic instruments. Each bank stores one array per key and dynamic."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import threading

import numpy as np

from .audio import RATE, Memo, convolve, fast_len, workers
from .recordings import bank as bank_file

BANK_RATE = 32000
# MIDI key range, default release time in seconds.
FRETTED = ("acoustic_guitar", "electric_guitar", "finger_bass", "pick_bass")
STRINGS = ("strings", "pizzicato", "spiccato")
WINDS = ("horn", "trumpet", "trombone", "tuba", "flute", "oboe", "clarinet", "bassoon")
PROGRAMS = {
    "piano": (21, 103, .42), "harp": (33, 97, .85), "marimba": (41, 96, .48),
    "strings": (36, 88, .58), "pizzicato": (36, 88, .34), "spiccato": (36, 88, .29),
    "electric_guitar": (40, 84, .28),
    "acoustic_guitar": (40, 84, .32), "finger_bass": (26, 48, .14), "pick_bass": (26, 48, .12),
    "horn": (34, 79, .22), "trumpet": (52, 86, .18), "trombone": (34, 70, .2), "tuba": (28, 62, .22),
    "flute": (59, 96, .2), "oboe": (58, 91, .18), "clarinet": (50, 91, .2), "bassoon": (34, 75, .2),
    "timpani": (38, 57, 1.6), "glockenspiel": (79, 108, 3.5),
}
# Drum map: key, dynamics, alternating takes.
DRUMS = {
    "kick": (36, 4, 2), "cross_stick": (37, 1, 2), "snare": (38, 3, 2),
    "rimshot": (40, 2, 2), "closed_hat": (42, 4, 2), "pedal_hat": (44, 1, 2),
    "open_hat": (46, 1, 2), "low_tom": (45, 3, 2), "high_tom": (50, 3, 2),
    "crash": (49, 3, 1), "ride": (51, 3, 1),
    # Non-GM pieces are keyed by name in the separate articulation bank.
    "snare_ghost": (None, 2, 4), "flam": (None, 2, 4),
    "open_rimshot": (None, 1, 1), "closed_rimshot": (None, 1, 1),
    "snare_roll": (None, 3, 1), "roll_build": (None, 2, 1),
    "loose_hat": (None, 1, 2), "open_close_hat": (None, 1, 1),
}
BANKS = Path(__file__).with_name("banks")
TUNED = Memo(128 << 20)
RECORDED = Memo(64 << 20)
READING = threading.Lock()


@lru_cache(maxsize=24)
def bank(voice):
    """An open bank. Reading the list of what is in it takes longer than reading one recording."""
    return np.load(bank_file(voice))


if hasattr(os, "register_at_fork"):
    # Forked processes would move one shared file position. Each opens its own banks.
    os.register_at_fork(after_in_child=bank.cache_clear)


@lru_cache(maxsize=len(PROGRAMS))
def names(voice):
    return frozenset(bank(voice).files)


def roots(voice):
    return sorted({int(name.split("_")[0]) for name in names(voice)})


def sample(voice, name):
    """The recorded PCM, shared by every note that reads it."""
    def read():
        # An open bank has one file position.
        with READING:
            return bank(voice)[name]
    return RECORDED.share((voice, name), read)


def resample(source, step, limit):
    # Four-point cubic interpolation preserves the attack on transposed notes.
    count = min(limit, math.floor((len(source)-1)/step)+1)
    pos = np.arange(count) * step
    return interpolate(source, pos)


def tuned(voice, name, step, limit):
    """A bank recording read at `step`. The same key at the same length is interpolated once."""
    return TUNED.get((voice, name, step, limit), lambda: resample(sample(voice, name), step, limit))


def looped_sample(source, start, step, frames, decay=None, decay_start=0, positions=None):
    """Read mono samples with an offline crossfade and a non-repeating attack."""
    # Append interpolation guards from the loop rather than the initial attack.
    padded = np.r_[source, source[start:start+2]][:, None]
    sound = np.empty((frames, 1))
    for first in range(0, len(sound), RATE):
        block = sound[first:first+RATE]
        read = np.arange(first, first+len(block)) if positions is None else positions[first:first+len(block)]
        pos = read*step
        wrap = pos >= len(source)
        pos[wrap] = start + (pos[wrap]-start) % (len(source)-start)
        block[:] = interpolate(padded, pos)
        if decay:
            t = np.arange(first, first+len(block))[:, None]/RATE
            block *= np.exp(-np.maximum(0, t-decay_start)/decay)
    return sound


def interpolate(source, pos):
    idx = pos.astype(int)
    if not len(idx):
        return np.empty((0, source.shape[1]))
    u = (pos-idx)[:, None]
    # Convert only the rows this note reads, repeating the first and last row of the source at its edges.
    low = int(idx.min())
    rows = np.clip(np.arange(low-1, int(idx.max())+3), 0, len(source)-1)
    x = np.take(source, rows, axis=0).astype(float)
    x /= 32768
    idx -= low
    a, b, c, d = (np.take(x, idx+i, axis=0) for i in range(4))
    # b + .5*u*((c-a) + u*((2*a-5*b+4*c-d) + u*(3*(b-c)+d-a))), in that order, without the temporaries.
    cubic = b-c
    cubic *= 3
    cubic += d
    cubic -= a
    cubic *= u
    square = 2*a
    square -= 5*b
    square += 4*c
    square -= d
    square += cubic
    square *= u
    c -= a
    c += square
    c *= .5*u
    c += b
    return c


@lru_cache(maxsize=1)
def endings():
    with np.load(bank_file("wind_endings")) as bank:
        return {name: bank[name] for name in bank.files}


def let_go(sound, voice, key, layer, step, held):
    """Key-off: after note-off the held tone gives way to the recorded end of that note.

    Returns False where no ending was recorded, leaving the sound as it was.
    """
    source = endings().get(f"{voice}_{key}_{layer}")
    if source is None or len(sound)-held < 2:
        return False
    clip = resample(source, step, len(sound)-held)
    # Start no louder than the tone is at this moment (vibrato and swells move it around).
    window = round(.02*RATE)
    now = np.sqrt(np.mean(sound[max(0, held-4*window):held]**2))
    loudest = max(np.sqrt(np.mean(clip[i:i+window]**2)) for i in range(0, min(len(clip), 4*window), window//2))
    clip *= min(2, now/max(loudest, 1e-9))
    fade = min(len(clip), round(.04*RATE))
    phase = np.linspace(0, math.pi/2, fade)[:, None]
    sound[held:held+fade] *= np.cos(phase)
    sound[held+fade:] = 0
    sound[held:held+fade] += clip[:fade]*np.sin(phase)
    sound[held+fade:held+len(clip)] = clip[fade:]
    return True


def sustain(sound, length, *, align=False):
    """Overlap the interior of a held bow stroke, leaving its attack intact."""
    if length <= len(sound):
        return sound
    start = len(sound)//4
    end = len(sound)*9//10
    overlap = len(sound)//7
    if align:
        # Match the phase where the two sides have equal gain. A fixed loop
        # offset can cancel a nearly sinusoidal pipe or piccolo at every join.
        overlap = min(overlap, RATE//16)
        width = overlap//2
        search = min(start, RATE//40)
        center = (overlap-width)//2
        ref = sound[end-overlap+center:end-overlap+center+width]
        channel = np.argmax(np.sum(ref**2, axis=0))
        trial = sound[start+center:start+center+width+search, channel]
        corr = np.correlate(trial, ref[:, channel], mode="valid")
        power = np.cumsum(np.r_[0., trial**2])
        start += int(np.argmax(corr / np.sqrt(power[width:]-power[:-width]+1e-12)))
    hop = end-start-overlap
    phase = np.linspace(0, math.pi/2, overlap)[:, None]
    out = np.empty((length, 2))
    out[:end] = sound[:end]
    while end < length:
        out[end-overlap:end] *= np.cos(phase)
        out[end-overlap:end] += sound[start:start+overlap]*np.sin(phase)
        n = min(hop, length-end)
        out[end:end+n] = sound[start+overlap:start+overlap+n]
        end += n
    return out


def pluck_dynamics(sound, velocity, muted, bass):
    # A softer stroke or palm contact suppresses the high partials.
    width = (22 if muted else 12) * (3 if bass else 1)
    smooth = np.cumsum(np.pad(sound, ((width, 0), (0, 0))), axis=0)
    smooth = (smooth[width:] - smooth[:-width])/width
    bright = .22 if muted else (velocity/127)**1.4
    sound = bright*sound + (1-bright)*smooth
    if muted:
        sound *= np.exp(-np.arange(len(sound))[:, None]/(.062*RATE))
    return sound


@lru_cache(maxsize=1)
def drum_catalog():
    return json.loads((BANKS/"drum_techniques.json").read_text(encoding="utf8"))


def flam_take(gap, take):
    candidates = [(name, abs(meta["gap_ms"]-gap))
                  for name, meta in drum_catalog().items() if meta["piece"] == "flam"]
    best = min(delta for _, delta in candidates)
    matches = [name for name, delta in candidates if delta == best]
    return matches[take % len(matches)]


def drum(piece, velocity, take, limit, *, flam_ms=None, extend=False, used=None):
    key, layers, takes = DRUMS[piece]
    layer = (velocity-1)*layers//127
    if key is None:
        name = f"{piece}_{layer}_{take % takes}"
        if piece == "flam" and flam_ms is not None:
            name = flam_take(flam_ms, take)
        bank = "drum_techniques"
        if used is not None:
            used.add(name)
    else:
        bank, name = "drums", f"{key}_{layer}_{take % takes}"
    # Tune the large concert drum lower and damp it for a shorter kick.
    step = (BANK_RATE/RATE)*(.74 if key == 36 else 1)
    sound = tuned(bank, name, step, limit)
    if key == 36:
        sound *= np.exp(-np.arange(len(sound))[:, None]/(.16*RATE))
    if piece == "snare_roll" and extend and len(sound) < limit:
        # Repeat only the continuous middle, without replaying the initial hit.
        sound = sustain(sound, limit)
    fade_seconds = .032 if piece in ("snare_roll", "roll_build") else .009
    fade = min(len(sound)//2, int(fade_seconds*RATE))
    if fade:
        sound[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return sound*(velocity/90)**1.35


def play(voice, pitch, velocity, held, tail, attack, take=0, muted=False):
    low, high, _ = PROGRAMS[voice]
    midi = 69 + 12*math.log2(pitch/440)
    if not low-.001 <= midi <= high+.001:
        raise ValueError(f"{voice} pitch outside MIDI range {low}–{high}")
    key = min(roots(voice), key=lambda k: abs(k-midi))
    step = (BANK_RATE/RATE) * 2**((midi-key)/12)
    if voice in FRETTED:
        name = f"{key}_0"
    elif voice in STRINGS:
        name = f"{key}_{int(velocity >= 78)}_{take % 2}"
    elif voice == "timpani":
        # The lowest drum has one dynamic.
        name = f"{key}_{int(velocity >= 84)}_{take % 2}"
        if name not in names(voice):
            name = f"{key}_0_{take % 2}"
    elif voice in WINDS:
        name = f"{key}_0_0"
    elif voice == "harp":
        name = f"{key}_{int(velocity >= 83)}"
    else:
        layer = int(velocity >= 58) + int(velocity >= 98)
        if voice == "marimba" and key >= 89:
            layer = max(1, layer)
        name = f"{key}_{layer}"
    if voice == "strings" or f"{key}_1_0" in names(voice) and voice in WINDS:
        # Equal-power blend between two independently bowed or blown performances.
        blend = min(1, max(0, (velocity-52)/50)) * math.pi/2
        sound = np.zeros((held+tail, 2))
        ended = voice in WINDS
        for layer, level in enumerate((math.cos(blend), math.sin(blend))):
            if level > 1e-8:
                stroke = sustain(tuned(voice, f"{key}_{layer}_0", step, held+tail), held+tail)
                ended = ended and let_go(stroke, voice, key, layer, step, held)
                sound += level*stroke
    elif voice in WINDS:
        # One recorded dynamic: quieter breath loses its upper partials.
        sound = sustain(tuned(voice, name, step, held+tail), held+tail)
        ended = let_go(sound, voice, key, 0, step, held)
        smooth = np.cumsum(np.pad(sound, ((16, 0), (0, 0))), axis=0)
        bright = (velocity/127)**1.4
        sound = bright*sound + (1-bright)*(smooth[16:] - smooth[:-16])/16
    else:
        sound = tuned(voice, name, step, held+tail)
    if voice in FRETTED:
        sound = pluck_dynamics(sound, velocity, muted, voice.endswith("_bass"))
    damper = None
    if voice == "piano" and key <= 84 and len(sound) > held:
        damper = tuned(voice, name+"_off", step, len(sound)-held)
    return envelope(sound, held, tail, velocity, attack, damper, voice in WINDS and ended)


def envelope(sound, held, tail, velocity, attack, damper=None, ended=False):
    fade = min(len(sound)//2, max(2, round(attack*RATE)))
    sound[:fade] *= np.linspace(0, 1, fade)[:, None]
    if len(sound) > held:
        # Damp after note-off. A separate close-mic recording adds damper noise.
        u = np.arange(len(sound)-held) / tail
        # A recorded ending dies away by itself and is only brought to zero by the end of the release.
        sound[held:] *= (1-u**3 if ended else (1-u)**3)[:, None]
        if damper is not None:
            ramp = np.minimum(1, np.arange(len(damper))/(.004*RATE))
            sound[held:held+len(damper)] += damper * (ramp*(1-u[:len(damper)])**2)[:, None]
    n = min(len(sound)//2, round(.006*RATE))
    if n:
        sound[-n:] *= np.linspace(1, 0, n)[:, None]
    return sound * (velocity/90)**1.55


def add_room(mix, amount, loop, decay=None, send=None):
    """Stereo response with optional RT60 in seconds. Circular convolution preserves loop tails.

    The room hears `send` when given (parts can send more or less of themselves), else the mix.
    """
    frames = len(mix)
    rng = np.random.default_rng(231)
    size = int(1.65*RATE) if decay is None else round((.026+1.15*decay)*RATE)
    t = np.arange(size)/RATE
    dry = (mix if send is None else send).mean(axis=1)
    # A loop is convolved past its end at a length that transforms quickly, then wrapped.
    over = min(size, frames)-1 if loop else 0
    length = fast_len(frames+over if loop else frames+size-1)
    spectrum = np.fft.rfft(dry, n=length)

    def hear(side, ir):
        if decay is None:
            ir *= np.exp(-4.8*t)
        else:
            # High frequencies die away faster than the body of the hall.
            dark = np.convolve(ir, np.hanning(23)/11, mode="same")
            age = np.maximum(t-.026, 0)/decay
            ir = (dark + (ir-dark)*np.exp(-4*age)) * np.exp(-math.log(1000)*age)
        ir[:int(.026*RATE)] = 0
        ir = np.convolve(ir, [.12, .23, .30, .23, .12], mode="same")
        ir /= np.linalg.norm(ir)
        ir[int((.013+.005*side)*RATE)] += .44
        if loop and size > frames:
            ir = np.bincount(np.arange(size) % frames, weights=ir)
        wet = np.fft.irfft(spectrum*np.fft.rfft(ir, n=length), n=length)
        if loop:
            wet[:over] += wet[frames:frames+over]
        else:
            fade = min(frames//2, int(.05*RATE))
            wet[frames-fade:frames] *= np.linspace(1, 0, fade)
        mix[:, side] += amount*wet[:frames]

    noise = [rng.standard_normal(size) for _ in range(2)]
    with ThreadPoolExecutor(min(2, workers())) as ears:
        list(ears.map(hear, range(2), noise))


def electric_amp(sound, drive):
    """Pre-emphasis into soft clipping, followed by a small speaker rolloff."""
    if not drive or len(sound) < 65:
        return sound
    kernel = np.hanning(65)
    kernel /= kernel.sum()
    low = np.column_stack([convolve(c, kernel, "same") for c in sound.T])
    edges = sound + .95*(sound-low)
    clipped = np.tanh(edges*(2+30*drive)) * .20
    cabinet = np.hanning(13)
    cabinet /= cabinet.sum()
    wet = np.column_stack([np.convolve(c, cabinet, "same") for c in clipped.T])
    return sound*(1-drive) + wet*drive
