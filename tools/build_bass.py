"""Build isolated bass hits from CC0 Freesound HQ previews and Darkblack WAVs."""
from functools import lru_cache
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

# Freesound ID, measured start/end in milliseconds and sounding pitch in Hz.
# Auditioned single gestures only. No surrounding pattern or backing track.
SLAPS = [
    (799415, 7550, 7659, 36.8), (799415, 8512, 8627, 36.8),
    (147299, 568, 714, 40.8), (147299, 722, 862, 40.8),
    (413898, 902, 1078, 59.2), (413898, 1790, 2115, 59.1),
    (413891, 1786, 2065, 59.3), (413890, 1796, 2030, 59.1),
    (413890, 2386, 2650, 62.2), (413898, 2248, 2391, 62.2),
    (413898, 4, 272, 66.0), (413898, 2400, 2670, 66.0),
    (413891, 24, 268, 66.0), (413891, 1064, 1330, 66.3),
]
POPS = [
    (799415, 7814, 7898, 99.0), (799415, 7904, 7998, 98.7),
    (799415, 8826, 8960, 98.7), (799415, 10836, 11000, 98.4),
    (413890, 4048, 4325, 105.2), (413890, 4348, 4626, 105.2),
    (799415, 3354, 3432, 111.2), (799415, 4688, 4770, 111.2),
    (413890, 744, 1010, 118.0), (413890, 3748, 3888, 117.1),
    (413898, 434, 599, 131.9), (413898, 2830, 3000, 132.2),
    (413891, 438, 588, 132.0), (413890, 440, 585, 131.0),
    (413890, 2828, 2984, 131.7),
    (799415, 2308, 2418, 148.6), (799415, 3680, 3768, 148.2),
    (799415, 10330, 10440, 156.9), (799415, 10568, 10714, 157.7),
    (799415, 2426, 2520, 166.6), (799415, 5272, 5376, 166.6),
]
DEAD = [(413898, 296), (413898, 612), (413898, 1364), (413898, 2694),
        (413898, 3016), (413891, 300), (413891, 600), (413890, 620)]
# Darkblack uses octave-transposing bass notation. These are hand positions,
# not measured fundamentals of the unpitched ghost strokes.
GHOSTS = dict(d2=26, e2=28, g2=31, a2=33, c3=36, d3=38, e3=40, g3=43,
              a3=45, c4=48, e4=52, g4=55)


@lru_cache(maxsize=6)
def read(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", "highpass=f=26",
        "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"
    ])
    return np.frombuffer(raw, "<f4")


def prepare(x, level):
    x = x.astype(float)
    if len(x) < RATE//16 or x.std() < 1e-6:
        raise ValueError("Check source or selection")
    x *= min(.93/abs(x).max(), level/x[:RATE//12].std())
    fade = round(.009*RATE)
    x[-fade:] *= np.linspace(1, 0, fade)
    return np.rint(x*32767).astype("<i2")


def build(folder):
    bank, manifest = {}, {}
    for style, regions in (("slap", SLAPS), ("pop", POPS)):
        for uid, start, end, hz in regions:
            name = f"{style}-{uid}-{start}"
            x = read(folder/f"{uid}.mp3")[start*32:end*32]
            bank[name] = prepare(x, .124)
            manifest[name] = dict(articulation=style, freesound_id=uid, start_ms=start,
                                  end_ms=end, hz=hz, midi=round(69+12*np.log2(hz/440)))
    for uid, start in DEAD:
        name = f"ghost-{uid}-{start}"
        end = start+110
        bank[name] = prepare(read(folder/f"{uid}.mp3")[start*32:end*32], .059)
        manifest[name] = dict(articulation="ghost_note", freesound_id=uid, start_ms=start,
                              end_ms=end, layer="x")
    for note, key in GHOSTS.items():
        for level in ("p", "f"):
            for take in range(1, 5):
                name = f"darkblack_{note}_ghost_{level}_rr{take}"
                x = read(folder/(name+".wav"))
                start = max(0, int(np.argmax(abs(x) > .035*max(abs(x)))) - 64)
                bank[name] = prepare(x[start:start+round(.32*RATE)], .068)
                manifest[name] = dict(articulation="ghost_note", midi=key,
                                      layer=level, file=name+".wav")
    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST/"bass_techniques.npz", **bank)
    (DEST/"bass_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
