"""Build the CC0 ensemble banks. See README for source versions."""
import re
import sys
from pathlib import Path

import numpy as np

from build_banks import DEST, prepare


def key(note):
    return 12*(1+int(note[-1])) + "C D EF G A B".index(note[0]) + int("#" in note)


def fretted(guitar, bass):
    nylon = {}
    for path in guitar.glob("*.flac"):
        if re.fullmatch(r"[A-G]#?\d", path.stem) and key(path.stem) >= 40:
            root = key(path.stem)
            nylon[f"{root}_0"] = prepare(path, root, 4.5)
    assert len(nylon) >= 30
    np.savez_compressed(DEST/"acoustic_guitar.npz", **nylon)
    for style in ("finger", "pick"):
        notes = {}
        for path in (bass/style).glob("*.flac"):
            note = path.stem
            root = 40 if note == "E2" else key(note+("2" if note[0] in "CD" else "1"))
            notes[f"{root}_0"] = prepare(path, root, 4)
        assert len(notes) >= 12
        np.savez_compressed(DEST/f"{style}_bass.npz", **notes)


def strings(paths):
    sections = [
        ("C1 E1 G1 B1 D2 F2", ("susvib", "pizzT", "spic")),
        ("G2 B2 D3 F3", ("ViolaEns_susvib", "ViolaEns_pizz", "Violas_spic")),
        ("A3 C4 E4 G4 B4 D5", ("VlnEns_susVib", "VlnEns_Pizz", "VlnEns_Spic")),
    ]
    for i, (name, seconds) in enumerate([("strings", 5), ("pizzicato", 1.65), ("spiccato", 1.15)]):
        notes = {}
        for pitches, prefixes in sections:
            for pitch in pitches.split():
                root = key(pitch)+12  # VSCO calls middle C "C3".
                for layer in range(2):
                    level = 3 if i == 0 and root <= 53 and layer else layer+1
                    for take in range(2 if i else 1):
                        prefix = f"{prefixes[i]}_{pitch}_v{level}"
                        suffix = ("_1" if root < 69 else "") if not i else f"_rr{take+1}"
                        path = paths[(prefix+suffix+".wav").lower()]
                        notes[f"{root}_{layer}_{take}"] = prepare(path, root, seconds, bowed=i==0)
        np.savez_compressed(DEST/f"{name}.npz", **notes)


def drums(paths):
    kit = {}
    for piece, prefix, levels, seconds in [
        (36, "BDrumNew_hit", [2, 3, 5, 7], 1.1),
        (37, "Snare4_Xstick", [2], .8),
        (38, "Snare4_HitSN", [2, 4, 5], 1.1),
        (40, "Snare4_rimshot", [2, 4], 1.1),
        (42, "HiHat_HitC", [1, 2, 3, 4], .62),
        (44, "HiHat_Close", [None], .55),
        (46, "HiHat_HitO", [None], 2.3),
        (45, "TomL_HitS", [2, 3, 4], 1.5),
        (50, "TomH_HitS", [2, 3, 4], 1.5),
    ]:
        for layer, level in enumerate(levels):
            for take in range(2):
                mark = f"_v{level}" if level else ""
                mic = "Sum" if piece == 36 else "Mid"
                path = paths[f"{prefix}{mark}_rr{take+1}_{mic}.wav".lower()]
                kit[f"{piece}_{layer}_{take}"] = prepare(path, piece, seconds)
    for piece, cymbal, marks in [(49, 1, ("pp", "mp", "f")), (51, 2, ("pp", "mp", "mf"))]:
        for layer, mark in enumerate(marks):
            path = paths[f"suscymb{cymbal}_hit_stick_{mark}1.wav"]
            kit[f"{piece}_{layer}_0"] = prepare(path, piece, 3.8)
    np.savez_compressed(DEST/"drums.npz", **kit)


if __name__ == "__main__":
    vcsl, vsco, guitar, bass = map(Path, sys.argv[1:])
    DEST.mkdir(exist_ok=True)
    fretted(guitar, bass)
    drums({p.name.lower(): p for p in vcsl.rglob("*.wav")})
    strings({p.name.lower(): p for p in vsco.rglob("*.wav")})
