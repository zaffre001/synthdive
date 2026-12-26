"""Map isolated player transitions into the surrounding note bodies."""
from functools import lru_cache

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, interpolate, sample


@lru_cache(maxsize=1)
def zones():
    with np.load(BANKS/"transitions.npz") as bank:
        return tuple((name, family, kind, int(a), int(b)) for name in bank.files
                     for family, kind, a, b in [name.split("-")])


def select_take(voice, kind, origin, target):
    # Bass pull-offs currently use the lowest guitar take transposed down.
    family = "bass" if voice.endswith("_bass") and kind != "pull_off" else "guitar"
    choices = [row for row in zones() if row[1:3] == (family, kind)
               and (row[4]-row[3])*(target-origin) > 0]
    return min(choices, key=lambda z: abs(z[4]-target) + abs(z[3]-origin)
               + 2*abs(z[4]-z[3]-(target-origin)))


def insert_take(sound, voice, move, origin, limit, path):
    """Crossfade through the performed gesture; keep the requested note timing."""
    name, family, kind, a, b = select_take(voice, move.technique, origin, move.target)
    source = sample("transitions", name)
    slide = kind == "slide"
    # The bank's contact / mid-slide marker is at 110 ms.
    center = (move.start+move.end)//2 if slide else move.start
    start = max(move.start, center-round(.095*RATE))
    stop = min(limit, center+round(.135*RATE))
    t = np.arange(start, stop)-center
    if slide:
        desired = np.interp(t+center-move.start, np.arange(len(path)), path) + origin
        span = .16 if family == "bass" else .055
    else:
        desired = np.full(len(t), move.target)
        span = .006
    # Index the recording by cycles, not by elapsed seconds. This retains its
    # fret noises while adapting a recorded interval to a different destination.
    source_time = np.arange(len(source))/BANK_RATE-.110
    progress = np.clip(source_time/span+.5, 0, 1)
    recorded = a + (b-a)*progress
    cycles = np.cumsum(np.exp2((recorded-a)/12))/BANK_RATE
    cycles -= cycles[round(.110*BANK_RATE)]
    wanted = np.cumsum(np.exp2((desired-a)/12))/RATE
    wanted -= wanted[center-start]
    pos = np.interp(wanted, cycles, np.arange(len(source)))
    valid = (pos > 0) & (pos < len(source)-1)
    start += int(np.argmax(valid))
    take = interpolate(source[:, None], pos[valid])
    bed = sound[start:start+len(take)]
    rms = np.sqrt(np.mean(bed**2))
    take *= rms / max(.0001, np.sqrt(np.mean(take**2)))
    # Keep the polarity that reinforces the ringing string at the join.
    if np.sum(take*bed) < 0:
        take *= -1
    x = np.linspace(0, 1, len(take))
    fade = np.minimum(1, np.minimum(x/(.2 if slide else .035), (1-x)/.43))
    depth = .95 if voice == "electric_guitar" else .75
    if voice.endswith("_bass") and kind == "pull_off":
        depth = .48
    wet = (depth*np.sin(fade*np.pi/2)**2)[:, None]
    bed[:] = bed*np.sqrt(1-wet**2) + take*wet
    return name
