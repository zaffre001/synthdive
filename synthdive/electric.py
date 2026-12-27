"""Recorded single-note electric guitar articulations with natural timing."""
from functools import lru_cache
import json
import math

import numpy as np

from . import whammy
from .audio import RATE
from .frets import parse_phrase
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, pluck_dynamics, resample, sample

# Sounding start pitches. Limit extrapolation beyond the available bend takes.
BEND_RANGES = {-2: (59, 82), -1: (42, 84), 1: (41, 83), 2: (57, 82), 3: (66, 81)}
ARTICULATIONS = {"palm_mute": (40, 84), "tremolo_picking": (40, 84), "bend": (41, 84)}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"electric_techniques.json").read_text(encoding="utf8"))


def articulation(event):
    if event.get("voice") == "electric_guitar" and event.get("muted") is True:
        return "palm_mute"
    return event.get("articulation")


def validate(event):
    kind = event.get("articulation")
    if "sustain_curve" in event:
        if (event["voice"] != "electric_guitar" or "string" not in event or
                kind not in (None, "bend") or event.get("muted")):
            raise ValueError("sustain_curve requires a fretted electric guitar note or bend")
        points = event["sustain_curve"]
        duration = event.get("duration")
        if (not isinstance(points, list) or not 2 <= len(points) <= 64 or
                type(duration) not in (int, float) or points[0] != [0, 0, 0]):
            raise ValueError("sustain_curve needs duration and 2–64 points starting at [0, 0, 0]")
        last = -1
        for point in points:
            if (not isinstance(point, list) or len(point) != 3 or
                    not all(type(x) in (float, int) for x in point)):
                raise ValueError("expected [time, cents, dB] in sustain_curve")
            at, cents, db = point
            if not last < at <= duration or not -100 <= cents <= 100 or not -48 <= db <= 6:
                raise ValueError("sustain_curve needs increasing times in duration, ±100 cents and -48 to 6 dB")
            last = at
    if "bend_semitones" in event and kind != "bend":
        raise ValueError("bend_semitones requires bend")
    if "articulation" in event and kind != "pinch_harmonic":
        if not isinstance(kind, str) or kind not in ARTICULATIONS or event["voice"] != "electric_guitar":
            raise ValueError(f"expected electric_guitar with one of {tuple(ARTICULATIONS)}")
        if "pitch" not in event and "string" not in event:
            raise ValueError("supply pitch or string and fret")
        if event.get("muted") and kind != "palm_mute":
            raise ValueError("muted cannot be combined with this articulation")
    amount = event.get("bend_semitones", 2)
    if kind == "bend":
        if type(amount) is not int or amount not in BEND_RANGES:
            raise ValueError(f"bend_semitones must be one of {tuple(BEND_RANGES)}")
    if "bend_release_at" in event and (kind != "bend" or amount < 0):
        raise ValueError("bend_release_at requires an upward bend")
    if articulation(event) in ARTICULATIONS:
        if event.get("moves", []) != []:
            raise ValueError("recorded electric articulations cannot carry moves")
        if "vibrato_cents" in event and (kind != "bend" or amount < 0):
            raise ValueError("only a fretted upward bend can add vibrato")


def sounding_midi(event, pitch, unit, held):
    kind = articulation(event)
    delta = event.get("bend_semitones", 2) if kind == "bend" else 0
    if "string" in event:
        key, _ = parse_phrase(event, unit, held)
        if delta and event["fret"] == 0:
            raise ValueError("a bend needs a fretted note")
        key -= min(0, delta)  # A pre-bend starts above the fretted note.
    else:
        key = 69 + 12*math.log2(pitch/440)
    low, high = BEND_RANGES[delta] if delta else ARTICULATIONS[kind]
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{kind} start pitch outside MIDI range {low}–{high}")
    return key, delta


def shape_sustain(sound, points, unit):
    """Follow finger pressure and damping on the DI, before the amp and echoes."""
    # Use the same smooth interpolation as the tremolo arm, but follow the
    # recorded bend or fretting movement instead of replacing its pitch.
    cents = whammy.motion([(t, c) for t, c, db in points], unit, len(sound))
    db = whammy.motion([(t, db) for t, c, db in points], unit, len(sound))
    samples = np.arange(len(sound))
    pos = np.cumsum(np.exp2(cents/1200))-1
    for channel in sound.T:
        channel[:] = np.interp(pos, samples, channel, right=0)
    sound *= np.power(10., db[:, None]/20)
    # A downward drift reads slightly less of the source release.
    fade = min(round(.004*RATE), len(sound)//2)
    if fade:
        sound[-fade:] *= np.linspace(1, 0, fade)[:, None]


def bend_motion(held, tail, cents, speed, delta, release_at, rate=5.65, delay_ms=None):
    """Preserve the recorded rise, then relax the same sounding string."""
    rise = round(.275*RATE/speed)
    if release_at is not None and not rise <= release_at <= held-round(.065*RATE):
        raise ValueError("bend_release_at must follow the bend and leave at least 65 ms")
    start = rise if delay_ms is None else round(.001*delay_ms*RATE)
    if release_at is not None and start >= release_at:
        start, cents = release_at, 0
    if start >= held+tail:
        return None
    positions = np.arange(held+tail, dtype=float)
    pos = float(start)
    for first in range(start, len(positions), RATE):
        block = positions[first:first+RATE]
        t = (block-start)/RATE
        depth = cents*(1-np.exp(-10*t))*np.exp(-.21*t)
        phase = 2*np.pi*rate*t + .45*np.sin(2*np.pi*1.22*t)
        dip = depth*(1-np.cos(phase))/2
        if release_at is not None:
            width = min(.165*RATE, .72*(held-release_at))
            u = np.clip((block-release_at)/width, 0, 1)
            dip += (100*delta-dip)*u*u*(3-2*u)
        block[:] = pos + np.cumsum(np.exp2(-dip/1200))-1
        pos = block[-1]+1
    return positions


def bent_partial(sound, key, delta, partial):
    """Follow the phase of the recorded string through the bend and vibrato."""
    # The thumb grazes the string just after the pick. Let the partial fade
    # back into the body and bound the FFT even on long sustained notes.
    x = sound[:RATE, 0]
    center = 440*2**((key+delta/2-69)/12)
    size = 1 << (len(x)+RATE//10-1).bit_length()
    frequency = np.fft.fftfreq(size, 1/RATE)
    band = np.exp(-.5*((frequency-center)/(.175*center))**4)
    band[frequency <= 0] = 0
    analytic = np.fft.ifft(2*band*np.fft.fft(x, size))[:len(x)]
    # Multiply phase, retaining the amplitude envelope of the string.
    overtone = (analytic**partial).real/(abs(analytic)**(partial-1)+.002**(partial-1))
    overtone *= min(3., x.std()/max(1e-6, overtone.std()))
    t = np.arange(len(x))/RATE
    wet = .86*np.minimum(1, t/.023)**1.25*(1-.29*np.clip((t-.265)/.2, 0, 1))
    wet *= np.clip((1-t)/.42, 0, 1)
    x[:] = x*(1-.88*wet) + wet*overtone


def select_take(kind, key, delta, string, take):
    choices = [(name, m) for name, m in catalog().items()
               if m["articulation"] == kind and m["bend_semitones"] == delta]

    def distance(item):
        name, meta = item
        penalty = .45 if string and f"_{string}s_" not in name else 0
        return abs(meta["midi"]-key) + penalty

    best = min(map(distance, choices))
    near = [(name, m) for name, m in choices if distance((name, m)) <= best+1e-6]
    return near[take % len(near)]


def play_take(kind, key, delta, string, velocity, held, tail, attack, take, vibrato=0, release_at=None,
              *, vibrato_hz=5.65, vibrato_delay_ms=None, pinch_partial=None):
    name, meta = select_take(kind, key, delta, string, take)
    source = sample("electric_techniques", name)
    step = BANK_RATE/RATE * 2**((key-meta["midi"])/12)
    if kind == "palm_mute":
        # The player already damps the string. Retain the actual pick and decay.
        sound = resample(source[:, None], step, held+tail)
    elif kind == "bend":
        positions = None
        if vibrato or release_at is not None:
            positions = bend_motion(held, tail, vibrato, step*RATE/BANK_RATE, delta, release_at,
                                    vibrato_hz, vibrato_delay_ms)
        sound = looped_sample(source, meta["loop_start"], step, held+tail, decay=.96,
                              decay_start=len(source)/(step*RATE), positions=positions)
    else:
        # Stop the picking hand at note-off. A long release must not add strokes.
        tail = min(tail, round(.024*RATE))
        sound = looped_sample(source, meta["loop_start"], step, held+tail)
    sound = pluck_dynamics(sound, velocity, False, False)
    if pinch_partial:
        bent_partial(sound, key, delta, pinch_partial)
    return envelope(sound, held, tail, velocity, attack), name
