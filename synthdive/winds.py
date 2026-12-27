"""Wind articulations, with explicit attribution of cross-instrument layers."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import (BANK_RATE, BANKS, PROGRAMS, WINDS, endings, envelope, let_go, play,
                          resample, roots, sample, sustain)
from .legato import blend, connected

ARTICULATIONS = ("legato", "staccato", "vibrato", "flutter_tonguing")
FLUTTER = {"horn": "horn", "trumpet": "trumpet", "trombone": "trumpet", "tuba": "tuba",
           "flute": "bamboo_flute", "oboe": "bamboo_flute", "clarinet": "bass_clarinet",
           "bassoon": "bass_clarinet"}
TRANSITIONS = {"horn": "trumpet", "trombone": "trumpet", "tuba": "trumpet",
               "oboe": "clarinet", "bassoon": "clarinet"}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"wind_techniques.json").read_text(encoding="utf8"))


@lru_cache(maxsize=None)
def recordings(voice, style):
    return [(name, m) for name, m in catalog().items()
            if m["voice"] == voice and m["articulation"] == style]


def validate(event):
    if event["articulation"] not in ARTICULATIONS:
        raise ValueError(f"wind articulation must be one of {ARTICULATIONS}")
    if "pitch" not in event or {"string", "fret", "moves", "bend_semitones"} & event.keys():
        raise ValueError("winds require pitch without fretted techniques")


def midi(voice, pitch):
    key = 69 + 12*math.log2(pitch/440)
    low, high = PROGRAMS[voice][:2]
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{voice} pitch outside MIDI range {low}–{high}")
    return key


def select(voice, style, key, velocity, take):
    source = voice
    if style == "flutter_tonguing":
        source = FLUTTER[voice]
    elif voice == "horn" and style == "vibrato":
        source = "trombone"
    choices = recordings(source, style)
    root = min((m["root"] for _, m in choices), key=lambda k: (abs(k-key), k))
    zone = [(name, m) for name, m in choices if m["root"] == root]
    layer = (max if velocity >= 78 else min)(m.get("layer", 1) for _, m in zone)
    matches = [(name, m) for name, m in zone if m.get("layer", 1) == layer]
    if source == "bamboo_flute":
        # Start with the longest breath. Later repetitions use other players.
        matches.sort(key=lambda pair: pair[1]["start_frame"]-pair[1]["end_frame"])
    return matches[take % len(matches)]


def key_off(wave, voice, key, velocity, held):
    """Key-off for a held technique: the voice's recorded ending nearest to the note."""
    root = min(roots(voice), key=lambda k: (abs(k-key), k))
    loud = int(velocity >= 78)
    layer = next((n for n in (loud, 1-loud) if f"{voice}_{root}_{n}" in endings()), None)
    if layer is None:
        return False
    return let_go(wave, voice, root, layer, (BANK_RATE/RATE)*2**((key-root)/12), held)


def report(voice, name, meta, used, adaptations):
    if used is not None:
        used.add(name)
    if adaptations is not None and meta["voice"] != voice:
        adaptations.add(f'{voice}: {meta["articulation"]} from {meta["voice"]}')


def stroke(voice, style, pitch, velocity, held, tail, attack, take, used, adaptations):
    key = midi(voice, pitch)
    name, meta = select(voice, style, key, velocity, take)
    report(voice, name, meta, used, adaptations)
    source = sample(meta.get("bank", "wind_techniques"), meta.get("sample", name))
    shift = key-meta["root"]-meta.get("cents", 0)/100
    step = (BANK_RATE/RATE)*2**(shift/12)
    n = held+tail
    wave = resample(source, step, n)
    if style != "staccato":
        wave = sustain(wave, n)
    # Held tones stop as the player did; a staccato recording already holds its own end.
    ended = style in ("sustain", "vibrato") and key_off(wave, voice, key, velocity, held)
    sound = envelope(wave, held, tail, velocity, attack, ended=ended)
    if style == "flutter_tonguing":
        # Follow the recorded tongue pulses at their original speed on a
        # native sustain. Transposing the recording alone speeds up the trill.
        breath = play(voice, pitch, velocity, held, tail, attack)
        profile = flutter_profile(name)
        pos = np.arange(n)/RATE*500
        start, stop = len(profile)//4, len(profile)*3//4
        pos[pos >= stop] = start+(pos[pos >= stop]-start) % (stop-start)
        breath *= np.interp(pos, np.arange(len(profile)), profile)[:, None]
        level = .80 if voice == meta["voice"] else .48
        # Above an octave, prefer the timing contour to a sped-up recording.
        level *= min(1, (9/max(1, abs(shift)))**2)
        sound = sound*level + breath*math.sqrt(1-level**2)
    elif style == "vibrato" and (voice != meta["voice"] or abs(shift) > 7):
        sound = .62*sound + .78*play(voice, pitch, velocity, held, tail, attack)
    return sound


@lru_cache(maxsize=48)
def flutter_profile(name):
    source = sample("wind_techniques", name)
    hop = BANK_RATE//500
    blocks = source[:len(source)//hop*hop].reshape(-1, hop*2).astype(float)
    rms = np.sqrt(np.mean(blocks**2, axis=1))
    short = np.convolve(rms, np.hanning(7)/3, "same")
    local = np.convolve(np.pad(short, 40, mode="edge"), np.ones(81)/81, "valid")
    # Isolate actual tongue-rate variations from slow crescendos and
    # low brass fundamentals. No periodic oscillator is added.
    movement = short/(local+1)-1
    freq = np.fft.rfftfreq(len(movement), 1/500)
    weight = np.interp(freq, [0, 10, 18, 39, 52], [0, 0, 1, 1, 0])
    pulses = np.fft.irfft(np.fft.rfft(movement)*weight, n=len(movement))
    gain = min(12., .38/max(.001, pulses.std()))
    profile = np.clip(1+gain*pulses, .08, 1.9)
    # Blend the interior loop ends to avoid a step in the air column.
    stop, start = len(profile)*3//4, len(profile)//4
    fade = np.linspace(0, 1, 12)
    profile[stop-12:stop] = (1-fade)*profile[stop-12:stop] + fade*profile[start-12:start]
    return profile


def legato(voice, pitch, velocity, held, tail, attack, incoming, outgoing, used, adaptations):
    key = midi(voice, pitch)

    def body(length, release, onset):
        if voice == "oboe":
            return stroke(voice, "sustain", pitch, velocity, length, release, onset, 0, used, adaptations)
        return play(voice, pitch, velocity, length, release, onset)

    def change(sound, join):
        delta = join.target-key
        for instrument in (voice, TRANSITIONS.get(voice)):
            options = [(name, m) for name, m in recordings(instrument, "legato")
                       if abs(m["target"]-m["root"]-delta) <= .03]
            if options:
                name, meta = min(options, key=lambda pair: abs(pair[1]["root"]-key))
                source = sample("wind_techniques", name)
                depth = 1.15 if instrument == voice else .55
                blend(sound, key, join, velocity, source, meta["root"], meta["cents"], depth)
                report(voice, name, meta, used, adaptations)
                break

    return connected(body, change, held, tail, attack, incoming, outgoing)
