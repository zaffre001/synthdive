"""Velocity zones, pitch correction and recorded note endings shared by sample libraries."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, resample, sample, sustain


class SampleLibrary:
    def __init__(self, name, pitched, unpitched, releases):
        self.name = name
        self.pitched = pitched
        self.styles = pitched | unpitched
        self.releases = releases

    @lru_cache(maxsize=None)
    def catalog(self):
        return json.loads((BANKS/f"{self.name}.json").read_text(encoding="utf8"))

    @lru_cache(maxsize=None)
    def zones(self):
        result = {}
        for name, m in self.catalog().items():
            roots = result.setdefault((m["voice"], m["articulation"]), {})
            layers = roots.setdefault(m.get("midi"), {})
            layers.setdefault(m["dynamic"], []).append(name)
        return result

    @lru_cache(maxsize=None)
    def keymap(self, voice, style):
        """Honor explicit SFZ regions, including keys beyond the outer roots."""
        regions = {}
        for root, layers in self.zones()[voice, style].items():
            m = self.catalog()[next(iter(layers.values()))[0]]
            if "lokey" in m:
                for key in range(m["lokey"], m["hikey"]+1):
                    regions[key] = root
        return regions

    def limits_for(self, voice, style):
        roots = self.keymap(voice, style) or self.zones()[voice, style]
        return min(roots), max(roots)

    def validate(self, event):
        from .engine import fields
        voice = event["voice"]
        styles = self.styles[voice]
        if event.get("articulation", styles[0]) not in styles:
            raise ValueError(f"{voice} articulation must be one of {styles}")
        fields(event, "voice at articulation velocity gain pan attack duration release"
               + (" pitch" if voice in self.pitched else ""))
        if voice in self.pitched and "pitch" not in event:
            raise ValueError(f"{voice} requires pitch")
        if "release" in event and "duration" not in event:
            raise ValueError("release needs a duration to start from")

    def select(self, event, pitch, velocity):
        voice = event["voice"]
        style = event.get("articulation", self.styles[voice][0])
        roots = self.zones()[voice, style]
        step = BANK_RATE/RATE
        root = None
        if voice in self.pitched:
            midi = 69+12*math.log2(pitch/440)
            low, high = self.limits_for(voice, style)
            if not low-.001 <= midi <= high+.001:
                raise ValueError(f"{voice} {style} pitch outside MIDI range {low}–{high}")
            root = self.keymap(voice, style).get(math.floor(midi+.5))
            if root is None:
                root = min(roots, key=lambda r: (abs(midi-r), r))
            step *= 2**((midi-root)/12)
        # Some roots have only one recorded dynamic. Stay on the closest bar/key
        # and use its softest recording below its lowest velocity threshold.
        layers = roots[root]
        layer = max((v for v in layers if v <= velocity), default=min(layers))
        return tuple(layers[layer]), step

    def plan(self, name, step, held, tail, timed):
        m = self.catalog()[name]
        step *= 2**(-m.get("cents", 0)/1200)
        if "loop_start" in m and timed:
            return step, held, tail
        if "gate" in m:
            if not timed:
                natural = round(m["gate"]/step)
                held, tail = min(held, natural), max(0, held-natural)
            tail = min(tail, math.ceil((m["frames"]-m["gate"])/step))
        else:
            length = math.ceil(m["frames"]/step)
            held, tail = min(held, length), min(tail, max(0, length-held))
        return step, held, tail

    def stroke(self, name, step, velocity, held, tail, attack, used):
        if used is not None:
            used.add(name)
        m = self.catalog()[name]
        pcm = sample(m["bank"], name)
        if "loop_start" in m:
            sound = np.column_stack([looped_sample(channel, m["loop_start"], step, held+tail)
                                     for channel in pcm.T])
        elif m.get("key_off"):
            sound = key_off(pcm, m["gate"], step, held, tail, m["loop"])
        elif "gate" in m:
            sound = held_note(pcm, m["gate"], step, held, tail)
        else:
            sound = resample(pcm, step, held+tail)
        return envelope(sound, held, tail, velocity, attack, ended="gate" in m)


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


def key_off(pcm, gate, step, held, tail, loop):
    """Start a separately recorded key or breath release exactly at note-off."""
    blend = min(tail, round(.1*RATE))
    body = resample(pcm[:gate], step, held+blend)
    if loop:
        body = sustain(body, held+blend, align=True)
    if not tail:
        return body
    if len(body) < held:
        # Let a string die away without retriggering it. The player can still
        # release the key after a long silence.
        body = np.pad(body, ((0, held-len(body)), (0, 0)))
    ring = resample(pcm[gate:], step, tail)
    # The wind samples include an overlap, while the harpsichord jack and
    # upright damper must speak promptly even under a decaying string.
    overlap = min(len(ring), max(1, round((.1 if loop else .004)*RATE)))
    ring[:overlap] *= np.sin(np.linspace(0, np.pi/2, overlap))[:, None]
    n = min(len(ring), len(body)-held, blend)
    if n:
        ring[:n] += body[held:held+n]*np.cos(np.linspace(0, np.pi/2, n))[:, None]
    return np.concatenate((body[:held], ring))
