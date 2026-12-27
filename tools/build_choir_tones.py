"""Build independent VocalSet pp, messa di voce and forte desks.

Run python3 -m tools.build_choir_tones PATH with the isolated sustained
a/o/u files from VocalSet. The original mixed choir remains independent.
"""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np

from .build_choir import (DEST, FRAMES, GATE, RATE, SECTIONS, SOURCE_RATE, lowest,
                          recording, singer_layer)

# Two casts at each register. Each row was auditioned across all three vowels.
# Skip registers with missing, noisy or unstable sustained tones. Within one
# attack the same singer occupies the same seat across u, o and a.
CASTS = {
    "pp": {
        "bass": ("m8 m10 m4 | m1 m5 m6",)*3,
        "tenor": ("m7 m5 m4 | m8 m6 m1", "m2 m3 m11 | m1 m5 m7", "m2 m3 m7 | m1 m5 m6"),
        "alto": ("f5 f8 m9 | f1 f6 f9", "f5 f8 m9 | f4 f6 f9", "f5 f8 f6 | f3 f4 f9"),
        "soprano": ("f3 f4 f9 | f1 f6 f5", "f1 f4 f5 | f6 f8 f9", "f7 f6 f3 | f1 f4 f9"),
    },
    "messa": {
        "bass": ("m8 m4 | m5 m6", "m8 m1 | m4 m10", "m8 m1 | m4 m10"),
        "tenor": ("m2 m3 | m7 m5", "m3 m11 | m7 m6", "m3 m6 | m5 m8"),
        "alto": ("f8 m9 | f5 f6", "f5 f8 | f6 f7", "f5 f8 | f6 f7"),
        "soprano": ("f1 f2 | f4 f7", "f3 f2 | f1 f9", "f3 f4 | f1 f9"),
    },
    "forte": {
        "bass": ("m8 m5 m6 m3 m11 | m8 m5 m6 m7 m2",
                 "m1 m4 m5 m6 m8 | m1 m4 m5 m8 m3", "m1 m4 m5 m8 m3 | m1 m4 m5 m8 m3"),
        "tenor": ("m2 m3 m7 m11 m5 | m2 m3 m7 m11 m6",
                  "m2 m3 m7 m11 m5 | m2 m3 m7 m11 m1", "m1 m3 m4 m5 m8 | m1 m3 m4 m5 m8"),
        "alto": ("f5 f8 m9 f4 f6 | f5 f8 m9 f1 f7",
                 "f5 f8 m9 f4 f7 | f5 f8 m9 f1 f4", "f1 f3 f4 f5 f8 | f1 f3 f4 f6 f8"),
        "soprano": ("f1 f2 f3 f4 f7 f6 | f1 f2 f3 f4 f7 f8",
                    "f1 f4 f5 f7 f8 | f1 f4 f5 f7 f8", "f1 f3 f4 f5 f6 f8 | f1 f3 f4 f5 f6 f8"),
    },
}


@lru_cache(maxsize=36)
def tone(folder, singer, vowel, note, style):
    x, a, b, pitch, level, file = recording(folder, singer, vowel, note, style)
    # Use one pitch centre for the whole recording. A partial-weighted
    # estimate compensates where a loud part of the vibrato leans sharp.
    segment = x[a:b]
    f = np.fft.rfftfreq(len(segment), 1/SOURCE_RATE)
    power = abs(np.fft.rfft(segment*np.hanning(len(segment))))**2
    harmonic = np.maximum(1, np.rint(f/pitch))
    use = (harmonic <= 10) & (abs(f/harmonic/pitch-1) < .055)
    center = np.average(f[use]/harmonic[use], weights=power[use])
    return x, a, b, .35*pitch+.65*center, level, file


def ensemble(folder, style, part, key, rr, rng):
    low = 48 if part in ("tenor", "bass") else 60
    register = min(range(3), key=lambda i: abs(key-low-(0, 12, 17)[i]))
    singers = CASTS[style][part][register].split("|")[rr].split()
    count = len(singers)
    spread = {"pp": .66, "messa": .42, "forte": .94}[style]
    seats = rng.permutation(np.linspace(-spread, spread, count))
    detune = rng.permutation(np.linspace(-5, 5, count))
    delays = rng.permutation(np.linspace(0, .044, count))
    gains = rng.uniform(.8, 1.17, count)
    samples, records = {}, {}
    for vowel in "aou":
        out = np.zeros((FRAMES, 2))
        records[vowel] = []
        for i, singer in enumerate(singers):
            note = lowest(singer)+(0, 12, 17)[register]
            src = tone(folder, singer, vowel, note, style)
            y, meta = singer_layer(src, note, key, detune[i], delays[i], rng.uniform(.12, .22))
            out += y[:, None]*np.sqrt([1-seats[i], 1+seats[i]])*gains[i]
            records[vowel].append(meta)
        # A single gain per ensemble take keeps its internal dynamics intact.
        samples[vowel] = out*(.082/out[:GATE].std())
    phase = np.clip((np.arange(FRAMES)/RATE-.115)/.13, 0, 1)[:, None]*np.pi/2
    samples["wa"] = (.93*samples["u"]*np.cos(phase)+samples["a"]*np.sin(phase)
                     +.38*samples["o"]*np.sin(2*phase))
    records["wa"] = [s for v in "uoa" for s in records[v]]
    return samples, records


def build(folder, dest=DEST):
    catalog = {}
    for i, style in enumerate(CASTS):
        rng = np.random.default_rng(2490+i)
        samples = {}
        bank = f"choir_{style}"
        for part, (keys, _) in SECTIONS.items():
            voice = f"choir_{part}_{style}"
            for key in keys:
                for rr in range(2):
                    takes, records = ensemble(folder, style, part, key, rr, rng)
                    for vowel, y in takes.items():
                        name = f"{voice}_{vowel}_{key}_{rr}"
                        if not np.all(np.isfinite(y)) or np.max(np.abs(y)) >= 1:
                            raise ValueError(f"Invalid peak on {name}")
                        samples[name] = np.rint(y*32767).astype("<i2")
                        catalog[name] = dict(voice=voice, articulation=vowel, bank=bank, midi=key,
                                             dynamic=1, frames=FRAMES, gate=GATE, loop=True,
                                             key_off=True, sources=records[vowel])
            recording.cache_clear()
            tone.cache_clear()
        np.savez_compressed(dest/(bank+".npz"), **samples)
        print(bank, len(samples), flush=True)
    (dest/"choir_tones.json").write_text(json.dumps(catalog, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
