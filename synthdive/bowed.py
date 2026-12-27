"""Recorded bow strokes and connected string lines."""
from dataclasses import dataclass
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import (BANK_RATE, BANKS, PROGRAMS, envelope, interpolate, play,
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


@dataclass(frozen=True)
class Join:
    held: int
    overlap: int
    target: float


def links(lines, loop_frames):
    """Link only unambiguous neighbours on each line, including the loop seam."""
    incoming, outgoing = {}, {}
    for notes in lines.values():
        times = sorted(notes)
        if len(times) < 2:
            continue
        for i, start in enumerate(times):
            if i == len(times)-1 and not loop_frames:
                break
            stop = times[(i+1) % len(times)]
            if len(notes[start]) != 1 or len(notes[stop]) != 1:
                continue
            index, length, _ = notes[start][0]
            other, next_length, target = notes[stop][0]
            distance = stop-start if stop > start else stop+loop_frames-start
            if length+1 < distance:  # Allow one frame of rounding error.
                continue
            if i+2 < len(times) or loop_frames:
                following = times[(i+2) % len(times)]
                next_length = min(next_length, (following-stop if following > stop
                                                else following+loop_frames-stop))
            overlap = min(round(.075*RATE), distance//3, next_length//3)
            if overlap >= 2:
                incoming[other] = overlap
                outgoing[index] = Join(distance, overlap, target)
    return incoming, outgoing


def transition(sound, key, join, velocity, used):
    delta = round(join.target-key)
    if abs(delta) not in (1, 2) or abs(join.target-key-delta) > .03:
        return  # Other intervals use only the continuous bow crossfade.
    choices = [(name, m["root"]) for name, m in catalog().items()
               if m["articulation"] == "legato" and m["target"]-m["root"] == delta]
    name, root = min(choices, key=lambda item: abs(item[1]-key))
    source = sample("string_techniques", name)
    correction = catalog()[name]["cents"]/100
    step = (BANK_RATE/RATE) * 2**((key-root-correction)/12)
    # Pin the measured change to the next note even when transposing the clip.
    width = min(join.overlap, int((len(source)//2-1)/step))
    pos = len(source)//2 + np.arange(-width, width)*step
    change = interpolate(source, pos) * (velocity/90)**1.55
    phase = 1.12*np.sin(np.linspace(0, np.pi, 2*width))[:, None]**2
    x = sound[join.held-width:join.held+width]
    x[:] = x*np.cos(phase) + change*np.sin(phase)
    if used is not None:
        used.add(name)


def legato(pitch, velocity, held, tail, attack, incoming, outgoing, used):
    # Connected notes start inside the sustain, skipping the bow attack.
    skip = round(.24*RATE) if incoming else 0
    if outgoing:
        held, tail = outgoing.held + outgoing.overlap, 0
    sound = play("strings", pitch, velocity, skip+held, tail, 0 if incoming else attack)[skip:]
    if incoming:
        sound[:incoming] *= np.sin(np.linspace(0, math.pi/2, incoming))[:, None]
    if outgoing:
        transition(sound, midi(pitch), outgoing, velocity, used)
        sound[-outgoing.overlap:] *= np.cos(np.linspace(0, math.pi/2, outgoing.overlap))[:, None]
    return sound
