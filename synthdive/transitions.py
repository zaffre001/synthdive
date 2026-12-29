"""Map isolated player transitions into the surrounding note bodies."""
from functools import lru_cache

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, interpolate, sample
from .recordings import bank as bank_file


@lru_cache(maxsize=1)
def zones():
    with np.load(bank_file("transitions")) as bank:
        return tuple((name, family, kind, int(a), int(b)) for name in bank.files
                     for family, kind, a, b in [name.split("-")])


def select_take(voice, kind, origin, target):
    # Reuse the contact of a hammer-on for a picking-hand tap. Match the
    # sounding fret even when the hands are a full octave apart.
    if kind == "tap":
        return min((z for z in zones() if z[1:3] == ("guitar", "hammer_on")),
                   key=lambda z: (abs(z[4]-target), abs(z[3]-origin)))
    # Bass pull-offs currently use the lowest guitar take transposed down.
    family = "bass" if voice.endswith("_bass") and kind != "pull_off" else "guitar"
    choices = [row for row in zones() if row[1:3] == (family, kind)
               and (row[4]-row[3])*(target-origin) > 0]
    return min(choices, key=lambda z: abs(z[4]-target) + abs(z[3]-origin)
               + 2*abs(z[4]-z[3]-(target-origin)))


def tap_contact(sound, move, origin, limit):
    """Add the short finger/fret impact and the resonance between the hands."""
    bed = sound[move.start:min(limit, move.start+round(.036*RATE))]
    t = np.arange(len(bed))/RATE
    pulse = (1-np.exp(-t/.00018))*np.exp(-t/.0034)
    body = .73*np.sin(2*np.pi*168*t) + .58*np.sin(2*np.pi*415*t+.9)
    click = (.55*np.sin(2*np.pi*2073*t) + .48*np.sin(2*np.pi*3516*t)
             + .3*np.sin(2*np.pi*5172*t+.8))
    impact = pulse*(body+click)
    # The string behind the tap has the difference of the two speaking lengths.
    hz = 440*2**((move.target-69)/12)
    behind = hz/(2**((move.target-origin)/12)-1)
    if behind < 5000:
        impact += .24*np.sin(2*np.pi*behind*t)*(1-np.exp(-t/.0006))*np.exp(-t/.0085)
    impact *= np.minimum(1, (len(t)-1-np.arange(len(t)))/(.004*RATE))
    bed += (.23*move.strength*impact)[:, None]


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
    elif move.technique == "tap":
        # The hard landing briefly pulls the string sharp, then settles.
        desired = move.target + .24*move.strength*np.exp(-t/(.013*RATE))
        span = .006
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
    if move.technique == "tap":
        tap_contact(sound, move, origin, limit)
    return name
