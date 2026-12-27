"""Tremolo arm motion on one picked string or its sounding harmonic."""
import numpy as np

from .audio import RATE
from .instruments import looped_sample


def validate(event):
    if (event["voice"] != "electric_guitar" or
            event.get("articulation") not in ("picking", "pinch_harmonic")):
        raise ValueError("whammy requires electric guitar picking or pinch_harmonic")
    if event.get("moves", []) != [] or "vibrato_cents" in event:
        raise ValueError("put the arm vibrato in whammy without moves or vibrato_cents")
    points = event["whammy"]
    if not isinstance(points, list) or not 2 <= len(points) <= 512:
        raise ValueError("whammy requires 2–512 [time, semitones] points")
    duration = event.get("duration")
    if type(duration) not in (int, float):
        raise ValueError("whammy requires duration")
    last = -1
    for point in points:
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError("expected [time, semitones] in whammy")
        at, pitch = point
        if type(at) not in (int, float) or not (0 <= at <= duration and at > last):
            raise ValueError("whammy times must increase within duration")
        if type(pitch) not in (int, float) or not -36 <= pitch <= 7:
            raise ValueError("whammy pitch must be between -36 and +7 semitones")
        last = at
    if points[0] != [0, 0]:
        raise ValueError("whammy must begin at [0, 0]")


def motion(points, unit, frames):
    """Smooth monotone Hermite segments. Brake at reversals without overshoot."""
    times, values = np.asarray(points, dtype=float).T
    ticks = np.rint(times*unit*RATE).astype(int)
    spans = np.diff(ticks)
    if np.any(spans < 1):
        raise ValueError("whammy points must be at least one sample apart")
    secants = np.diff(values)/spans
    slope = np.zeros_like(values)
    for i in range(1, len(values)-1):
        left, right = secants[i-1:i+1]
        if left*right > 0:
            a, b = spans[i-1:i+1]
            slope[i] = 3*(a+b)/((2*b+a)/left+(b+2*a)/right)
    curve = np.full(frames, values[-1])
    for i, span in enumerate(spans):
        # Bound temporary arrays even for a slow sweep across a long note.
        for start in range(ticks[i], ticks[i+1], RATE):
            block = curve[start:min(start+RATE, ticks[i+1])]
            t = (np.arange(len(block))+start-ticks[i])/span
            block[:] = (values[i] + (values[i+1]-values[i])*t*t*(3-2*t)
                        + span*t*(1-t)*((1-t)*slope[i]-t*slope[i+1]))
    return curve


def contact(x, slack, amount):
    """Short metallic chatter from fret contact under a slack string."""
    # Only the string is slowed by the arm. Keep collision resonances at
    # fixed frequencies on the output clock, with no repeated pick sample.
    load = slack**2 * np.maximum(0, x-.015)
    clicks = np.diff(load, prepend=0)
    t = np.arange(540)/RATE
    ring = np.exp(-t/.0025)*(np.sin(2*np.pi*1745*t) + .64*np.sin(2*np.pi*3274*t+.8)
                            + .4*np.sin(2*np.pi*5053*t))
    ring -= ring.mean()
    x += amount*np.tanh(8*np.convolve(clicks, ring)[:len(x)])


def play(event, unit, source, start, step, frames, decay, decay_start=0):
    """Time-warp the DI only. The envelope, amp and echoes run in real time."""
    harmonic = event["articulation"] == "pinch_harmonic"
    ratio = motion(event["whammy"], unit, frames)
    np.exp2(ratio/12, out=ratio)
    slack = np.clip((.67-ratio)/.5, 0, 1)
    # At the bottom, low string tension makes pitch less stable. Higher
    # partials drift slightly sharp relative to the string's fundamental.
    for first in range(0, frames, RATE):
        block = slack[first:first+RATE]
        if not block.any():
            continue
        t = (np.arange(len(block))+first)/RATE
        wobble = (.96*np.sin(2*np.pi*9.7*t) + .53*np.sin(2*np.pi*15.7*t+.31)
                  + .22*np.sin(2*np.pi*33.2*t))
        ratio[first:first+RATE] *= np.exp2((wobble+(.73 if harmonic else -.36))*block**3/12)
    # Integrate playback speed rather than jumping to a new sample position.
    positions = np.empty(frames)
    positions[0] = 0
    np.cumsum(ratio[:-1], out=positions[1:])
    sound = looped_sample(source, start, step, frames, decay=decay,
                          decay_start=decay_start, positions=positions)
    if slack.any():
        x = sound[:, 0]
        if harmonic:
            x *= 1-.77*slack
        else:
            x -= slack*(.2*x+.65*np.maximum(x-.026, 0))
        contact(x, slack, .067 if harmonic else .172)
    return sound
