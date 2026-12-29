"""Filters, ordered inserts, chorus, echo and reverb send on a summed stereo part."""
import numpy as np

from . import pedals
from .audio import RATE, equalize
from .engine import fields, number

FIELDS = "reverb_send lowpass highpass chain chorus delay delay_feedback delay_mix"


def validate(effects):
    fields(effects, FIELDS)
    if "chain" in effects:
        pedals.validate(effects["chain"])
    number(effects, "reverb_send", 0, 4, 1)
    for name in ("lowpass", "highpass"):
        if name in effects:
            number(effects, name, 20, 20000)
    number(effects, "chorus", 0, 1, 0)
    if "delay" in effects:
        number(effects, "delay", .01, 600)
        number(effects, "delay_feedback", 0, .9, 0)
        number(effects, "delay_mix", 0, 1, .3)
    elif {"delay_feedback", "delay_mix"} & effects.keys():
        raise ValueError("delay_feedback and delay_mix require delay")
    return effects


def apply(bus, effects, unit, loop):
    """Process a part's stereo bus in place. A loop is treated as circular, so tails wrap."""
    frames = len(bus)
    if "lowpass" in effects or "highpass" in effects:
        # 12 dB per octave, no phase shift. A one-shot is padded so nothing wraps to its start.
        size = frames if loop else frames + RATE//4

        def shape(f):
            level = np.ones(len(f))
            if "lowpass" in effects:
                level /= np.sqrt(1 + (f/effects["lowpass"])**4)
            if "highpass" in effects:
                level /= np.sqrt(1 + (effects["highpass"]/np.maximum(f, 1e-9))**4)
            return level

        bus[:] = equalize(np.pad(bus, ((0, size-frames), (0, 0))), shape)[:frames]
    if effects.get("chain"):
        pedals.process(bus, effects["chain"], unit, loop)
    if effects.get("chorus"):
        # One copy per side, 12 to 20 ms late, swept about every 1.7 s. A loop gets whole sweeps.
        sweeps = .6*frames/RATE
        if loop:
            sweeps = max(1, round(sweeps))
        t = np.arange(frames)
        copy = np.empty_like(bus)
        for side in range(2):
            late = RATE*(.016 + .004*np.sin(2*np.pi*sweeps*t/frames + side*np.pi/2))
            copy[:, side] = (np.interp(t-late, t, bus[:, side], period=frames) if loop else
                             np.interp(t-late, t, bus[:, side], left=0))
        # Equal power, so the part keeps its level: at 1 the copy is as loud as the original.
        angle = effects["chorus"]*np.pi/4
        bus *= np.cos(angle)
        bus += np.sin(angle)*copy
    if "delay" in effects:
        step = max(1, round(effects["delay"]*unit*RATE))
        level = effects.get("delay_mix", .3)
        feedback = effects.get("delay_feedback", 0)
        dry = bus.copy()
        echo = 1
        while level >= .001 and echo <= 64 and (loop or echo*step < frames):
            if loop:
                bus += level*np.roll(dry, echo*step, axis=0)
            else:
                bus[echo*step:] += level*dry[:frames-echo*step]
            level *= feedback
            echo += 1
