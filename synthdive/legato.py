"""Timeline and crossfades shared by bowed and wind legato lines."""
from dataclasses import dataclass
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, interpolate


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


def blend(sound, key, join, velocity, source, root, cents, depth):
    step = (BANK_RATE/RATE) * 2**((key-root-cents/100)/12)
    # Pin the measured change to the next note even when transposing the clip.
    width = min(join.overlap, int((len(source)//2-1)/step))
    pos = len(source)//2 + np.arange(-width, width)*step
    change = interpolate(source, pos) * (velocity/90)**1.55
    phase = depth*np.sin(np.linspace(0, np.pi, 2*width))[:, None]**2
    x = sound[join.held-width:join.held+width]
    x[:] = x*np.cos(phase) + change*np.sin(phase)


def connected(body, transition, held, tail, attack, incoming, outgoing):
    # Skip the second attack, leaving space for the end of the previous note.
    skip = round(.24*RATE) if incoming else 0
    if outgoing:
        held, tail = outgoing.held + outgoing.overlap, 0
    sound = body(skip+held, tail, 0 if incoming else attack)[skip:]
    if incoming:
        sound[:incoming] *= np.sin(np.linspace(0, math.pi/2, incoming))[:, None]
    if outgoing:
        transition(sound, outgoing)
        sound[-outgoing.overlap:] *= np.cos(np.linspace(0, math.pi/2, outgoing.overlap))[:, None]
    return sound
