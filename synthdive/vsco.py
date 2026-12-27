"""Additional VSCO 2 CE instruments, with per-take tuning and recorded releases."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, envelope, resample, sample, sustain

# First articulation is the default. Organ registration is explicit, independent
# of velocity. Each section has its own recorded vibrato sustains.
BOWS = ("vibrato", "pizzicato", "spiccato", "tremolo")
PITCHED = {
    "solo_violin": BOWS, "solo_contrabass": ("sustain", *BOWS),
    "violin_section": BOWS, "viola_section": BOWS, "cello_section": BOWS,
    "piccolo": ("sustain", "staccato"), "muted_horn": ("mute",),
    "muted_trumpet": ("straight", "harmon"),
    "pipe_organ": ("quiet", "full", "pedal_quiet", "pedal_full"),
    "upright_piano": ("hit",), "player_piano": ("hit",),
    "xylophone": ("hit",), "tubular_bells": ("hit",),
}
UNPITCHED = {
    "anvil": ("hit",), "brake_drum": ("hammer",), "gong": ("hit", "scrape"),
    "bell_tree": ("stroke", "scrape", "metal", "wood"), "finger_cymbals": ("hit",),
    "agogo": ("bell_1", "bell_2", "bell_3"), "sleigh_bells": ("hit", "jingle", "shake"),
    "flexatone": ("shake", "fast", "long", "slap"), "vibraslap": ("hit",),
    "guiro": ("scrape", "fast", "slow", "hit", "short", "long"),
    "log_drum": ("low", "high"), "ratchet": ("crank", "fast", "slow"),
    "maracas": ("hit", "shake"), "cabasa": ("shake", "roll"), "slapstick": ("snap",),
    "tenor_drum": ("low", "high"), "large_drum": ("mallet", "hand", "sticks", "brush", "rimshot"),
}
STYLES = PITCHED | UNPITCHED
RELEASE = {**dict.fromkeys(STYLES, .7), "pipe_organ": 1., "piccolo": .45, "xylophone": .52,
           "upright_piano": .43, "player_piano": .46, "tubular_bells": 6., "gong": 8.,
           "bell_tree": 3., "finger_cymbals": 3.}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"vsco.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def zones():
    result = {}
    for name, m in catalog().items():
        roots = result.setdefault((m["voice"], m["articulation"]), {})
        layers = roots.setdefault(m.get("midi"), {})
        layers.setdefault(m["dynamic"], []).append(name)
    return result


def limits_for(voice, style):
    roots = zones()[voice, style]
    return min(roots), max(roots)


def validate(event):
    from .engine import fields
    voice = event["voice"]
    styles = STYLES[voice]
    if event.get("articulation", styles[0]) not in styles:
        raise ValueError(f"{voice} articulation must be one of {styles}")
    fields(event, "voice at articulation velocity gain pan attack duration release"
           + (" pitch" if voice in PITCHED else ""))
    if voice in PITCHED and "pitch" not in event:
        raise ValueError(f"{voice} requires pitch")
    if "release" in event and "duration" not in event:
        raise ValueError("release needs a duration to start from")


def handles(event):
    voice = event.get("voice")
    return isinstance(voice, str) and voice in STYLES


def select(event, pitch, velocity):
    voice = event["voice"]
    style = event.get("articulation", STYLES[voice][0])
    roots = zones()[voice, style]
    step = BANK_RATE/RATE
    root = None
    if voice in PITCHED:
        midi = 69+12*math.log2(pitch/440)
        low, high = limits_for(voice, style)
        if not low-.001 <= midi <= high+.001:
            raise ValueError(f"{voice} {style} pitch outside MIDI range {low}–{high}")
        root = min(roots, key=lambda r: (abs(midi-r), r))
        step *= 2**((midi-root)/12)
    # Some roots have only one recorded dynamic. Stay on the closest bar/key
    # and use its softest recording below its lowest velocity threshold.
    layers = roots[root]
    layer = max((v for v in layers if v <= velocity), default=min(layers))
    return tuple(layers[layer]), step


def plan(name, step, held, tail, timed):
    m = catalog()[name]
    step *= 2**(-m.get("cents", 0)/1200)
    if "gate" in m:
        if not timed:
            natural = round(m["gate"]/step)
            held, tail = min(held, natural), max(0, held-natural)
        tail = min(tail, math.ceil((m["frames"]-m["gate"])/step))
    else:
        length = math.ceil(m["frames"]/step)
        held, tail = min(held, length), min(tail, max(0, length-held))
    return step, held, tail


def held_note(pcm, gate, step, held, tail):
    sound = sustain(resample(pcm[:gate], step, held), held, align=True)
    if not tail:
        return sound
    # Bring the real note-off up underneath the last 45 ms of the held tone.
    # Scale its onset to the local level so even a short note releases gently.
    overlap = min(round(.045*RATE), held//3)
    ring = resample(pcm[gate:], step, tail+overlap)
    overlap = min(overlap, len(ring)//2)
    if overlap:
        level = np.std(sound[-2*overlap:])
        ring *= min(1.5, level/max(1e-8, np.std(ring[:overlap])))
        w = np.linspace(0, np.pi/2, overlap)[:, None]
        sound[-overlap:] = sound[-overlap:]*np.cos(w) + ring[:overlap]*np.sin(w)
    return np.concatenate((sound, ring[overlap:]))


def stroke(name, step, velocity, held, tail, attack, used):
    if used is not None:
        used.add(name)
    m = catalog()[name]
    pcm = sample(m["bank"], name)
    if "gate" in m:
        sound = held_note(pcm, m["gate"], step, held, tail)
    else:
        sound = resample(pcm, step, held+tail)
    return envelope(sound, held, tail, velocity, attack, ended="gate" in m)
