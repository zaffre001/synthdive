"""Build the recorded transitions and clean electric bank from local CC files."""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, prepare

# File suffix, departing / arriving concert MIDI pitch, measured contact (ms).
HAMMER = [
    ("01-16_6s", 42, 44, 406), ("01-52_6s", 48, 50, 371),
    ("02-06_5s", 45, 48, 336), ("02-56_5s", 54, 55, 373),
    ("02-94_5s", 60, 62, 361), ("03-42_4s", 56, 59, 349),
    ("04-40_3s", 61, 63, 351), ("04-54_3s", 63, 66, 352),
    ("06-20_2s", 62, 63, 320), ("06-34_2s", 64, 66, 324),
    ("06-64_2s", 69, 71, 312), ("05-58_1s", 73, 75, 294),
    ("05-88_1s", 78, 80, 295),
]
PULL = [
    ("02-04_5s", 48, 45, 585), ("02-47_6s", 49, 47, 569),
    ("02-53_6s", 50, 48, 552), ("02-83_6s", 55, 53, 580),
    ("02-108_5s", 54, 53, 628), ("03-46_4s", 59, 57, 602),
    ("04-12_3s", 57, 56, 620), ("04-68_3s", 69, 66, 568),
    ("04-94_3s", 72, 70, 529), ("05-50_2s", 70, 67, 550),
    ("05-94_2s", 76, 74, 581), ("06-04_1s", 66, 64, 506),
    ("06-28_1s", 70, 68, 514), ("06-106_1s", 83, 81, 456),
]
SLIDES = [
    ("halftone_38-20_6s", 50, 51, 466), ("halftone_40-14_3s", 62, 63, 420),
    ("halftone_40-56_3s", 71, 70, 413), ("wholetone_55-08_6s", 44, 46, 626),
    ("wholetone_55-66_6s", 50, 48, 497), ("wholetone_56-26_5s", 58, 60, 521),
    ("wholetone_57-64_4s", 61, 59, 561), ("wholetone_58-64_3s", 66, 64, 608),
    ("wholetone_60-10_1s", 69, 71, 638), ("wholetone_60-52_1s", 81, 79, 545),
]
BASS = [
    ("163322", 28, 30, 270), ("163316", 31, 33, 248),
    ("163318", 35, 37, 247), ("163325", 38, 40, 250),
    ("799403", 36, 45, 151), ("799401", 38, 33, 245),
]


def excerpt(path, center):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", "highpass=f=27",
        "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-",
    ])
    signal = np.frombuffer(raw, "<f4")
    x = signal[(center-110)*32:(center+160)*32]
    assert len(x) == 8640 and np.std(x) > 1e-6
    return np.rint(x*(30000/np.abs(x).max())).astype("<i2")


def build(source):
    DEST.mkdir(exist_ok=True)
    notes, transitions, manifest = {}, {}, {}
    for path in sorted(source.glob("HB-neck_ordinario_*_DI.wav")):
        _, _, take, string, _ = path.stem.split("_")
        fret = int(take.split("-")[1])//2-1
        key = (64, 59, 55, 50, 45, 40)[int(string[0])-1]+fret
        name = f"{key}_0"
        notes[name] = prepare(path, key, 5)
        manifest["electric_guitar/"+name] = path.name
    assert len(notes) == 25  # B3 is recorded on two strings, keep the open string.
    for technique, prefix, rows in [
        ("hammer_on", "hammer-on_", HAMMER), ("pull_off", "pull-off_", PULL),
        ("slide", "slide-", SLIDES), ("bass", "", BASS),
    ]:
        for suffix, origin, target, center in rows:
            if technique == "bass":
                family = "bass"
                kind = "slide" if suffix.startswith("799") else "hammer_on"
                path = source/(suffix+".mp3")
            else:
                family, kind = "guitar", technique
                path = source/f"HB-neck_{prefix}{suffix}_DI.wav"
            name = f"{family}-{kind}-{origin}-{target}"
            transitions[name] = excerpt(path, center)
            manifest["transitions/"+name] = path.name
    np.savez_compressed(DEST/"electric_guitar.npz", **notes)
    np.savez_compressed(DEST/"transitions.npz", **transitions)
    (DEST/"sources.json").write_text(json.dumps(manifest, indent=2)+"\n")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
