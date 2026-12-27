"""Per-note string pressure and optional pluck response for the WAV sampler."""
from dataclasses import dataclass
import math

import numpy as np

from .audio import RATE
from .engine import fields, number
from .instruments import interpolate

VIBRATO = {"light": 15, "lean": 32, "sing": 54, "settle": 37}
FALL = {"soft": 23, "settle": 14, "fall": 62}
SHAPES = ("off", *VIBRATO, "push", "rise", "soft", "fall")


def ease(t, start, end):
    u = np.clip((t-start)/(end-start), 0, 1)
    return u*u*(3-2*u)


@dataclass(frozen=True)
class Nonghyeon:
    shape: str
    depth: float
    speed: float

    @classmethod
    def parse(cls, value):
        if isinstance(value, str):
            value = {"shape": value}
        try:
            fields(value, "shape depth speed")
            shape = value.get("shape")
            if shape not in SHAPES:
                raise ValueError(f"shape must be one of {SHAPES}")
            depth = number(value, "depth", 0, 2, 1)
            speed = number(value, "speed", .25, 4, 1)
        except ValueError as exc:
            raise ValueError(f"nonghyeon: {exc}") from exc
        return cls(shape, depth, speed) if shape != "off" and depth else None

    def cents(self, t, pitch):
        """Time is in seconds since the pluck, independent of tempo and source rate."""
        t = t*self.speed
        shape = self.shape
        bend = np.zeros_like(t)
        if shape in VIBRATO:
            # A delayed, accelerating oscillation biased toward string tension.
            cycles = (4.35 + .59*math.log2(pitch/293.66))*t + 1.09*t*t
            pressure = .38 + .74*np.sin(2*np.pi*cycles-2.4)
            bend += VIBRATO[shape]*ease(t, .048, .185)*np.exp(-1.46*t)*pressure
        if shape == "push":
            bend += 143*ease(t, .095, .254)*(1-ease(t, .32, .64))
        if shape == "rise":
            bend -= 61*(1-ease(t, .009, .079))
        if shape == "lean":
            bend -= 22*(1-ease(t, .015, .061))
        if shape in FALL:
            bend -= FALL[shape]*ease(t, .118, .35)
        return bend*self.depth

    def positions(self, frames, pitch):
        """Integrate playback speed once for both channels, starting at frame zero."""
        pos = np.empty(frames)
        for start in range(0, frames, RATE):
            block = pos[start:start+RATE]
            t = np.arange(start, start+len(block))/RATE
            block[:] = np.exp2(self.cents(t, pitch)/1200)
        np.cumsum(pos, out=pos)
        pos -= pos[0]
        return pos


def bend(sound, positions):
    """Interpolate in bounded blocks and leave silence past the end of a one-shot."""
    out = np.zeros((len(positions), sound.shape[1]))
    count = np.searchsorted(positions, len(sound)-1)
    for start in range(0, count, RATE):
        pos = positions[start:min(count, start+RATE)]
        first = max(0, int(pos[0])-1)
        source = sound[first:int(pos[-1])+3]
        out[start:start+len(pos)] = interpolate(source*32768, pos-first)
    return out


def shape_pluck(sound, velocity):
    """Round softer attacks and lift the decaying body of a plucked note."""
    blend = np.clip((99-velocity)/52, 0, 1)*.68
    kernel = np.hanning(13)
    if blend and len(sound) >= len(kernel):
        for y in sound.T:
            y += blend*(np.convolve(y, kernel/kernel.sum(), mode="same")-y)
    ramp = min(len(sound), round(.26*RATE))
    sound[:ramp] *= (1 + .95*ease(np.arange(ramp)/RATE, .025, .26))[:, None]
    sound[ramp:] *= 1.95
