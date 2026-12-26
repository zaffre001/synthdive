"""Build the CC0 brass, woodwind and timpani banks from VSCO 2 CE (requires ffmpeg).

    python3 tools/build_orchestra.py /path/to/VSCO-2-CE

Wind notes are stored as `<midi>_<layer>_0` (layer 0 soft, 1 loud; some notes have
only one recording). Timpani strikes are stored as `<midi>_<layer>_<take>`.
"""
import json
import sys
from pathlib import Path

import numpy as np

from build_banks import DEST, RATE, prepare

SECONDS = 4.5
# voice: (file name pattern, {VSCO note: dynamic marks, soft then loud})
WINDS = {
    "horn": ("MOHorn_sus_{}_v{}_1.wav", {
        "C1": "23", "D#1": "23", "G1": "23", "A#1": "23", "D2": "23", "F2": "23",
        "A2": "23", "C3": "23", "D4": "1", "F4": "1"}),
    "trumpet": ("Sum_SHTrumpet_sus_{}_v{}_rr1.wav", dict.fromkeys(
        "F2 A2 C3 D#3 G3 A#3 D4 F4 A4 C5".split(), "13")),
    "trombone": ("tenortbn_sus_{}_v{}_1.wav", {
        "A#0": "2", "C#1": "2", "D#1": "23", "F1": "23", "A#1": "23", "D2": "23",
        "F2": "23", "C3": "23", "D#3": "23", "F3": "23"}),
    "tuba": ("Tuba3_sus_{}_v{}_rr1_Mid.wav", {
        "F0": "1", "A#0": "23", "D#1": "23", "F1": "23", "A#1": "23", "D2": "23",
        "F2": "23", "A#2": "23", "D3": "1"}),
    "flute": ("LDFlute_susvib_{}_v{}_1.wav", dict.fromkeys(
        "C3 E3 A3 C4 E4 A4 C5 E5 A5 C6".split(), "1")),
    "oboe": ("Oboe_Vib_{}_v{}_Main.wav", dict.fromkeys(
        "A#2 D3 F3 A#3 D4 F4 A#4 D5 F5".split(), "13")),
    "clarinet": ("DCClar_susLong_{}_v{}_rr1_sum.wav", dict.fromkeys(
        "D2 F2 A#2 D3 F3 A#3 D4 F4 A#4 D5 F#5".split(), "13")),
    "bassoon": ("PSBassoon_{}_v{}_1.wav", {
        "A#0": "12", "C#1": "12", "F1": "12", "A#1": "12", "C2": "12", "G2": "12",
        "C3": "12", "D#3": "12", "G#3": "12", "C4": "12", "D#4": "2"}),
}
# The clarinet file named F#5 sounds F6.
RETUNED = {("clarinet", "F#5"): 89}
# drum: (measured principal tone as a fractional MIDI note, stored note, dynamic marks)
TIMPANI = {1: (41.46, 41, "3"), 2: (46.80, 47, "34"), 3: (49.52, 50, "34"),
           4: (52.45, 52, "34"), 5: (54.60, 55, "34")}


def key(note):
    # VSCO calls middle C "C3".
    return 12*(2+int(note[-1])) + "C D EF G A B".index(note[0]) + int("#" in note)


def steady(x):
    """Cut a held note before the player lets go, so the sustain loop stays even."""
    hop = RATE//20
    power = np.array([np.mean(x[i:i+hop].astype(float)**2) for i in range(0, len(x)-hop, hop)])
    body = np.median(power[len(power)//4:len(power)*3//5])
    last = np.flatnonzero(power >= .5*body)[-1]
    end = max(int(1.2*RATE), min(len(x), (last+1)*hop))
    x = x[:end].astype(float)
    fade = RATE//100
    x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return np.rint(x).astype("<i2")


def retune(x, semitones):
    """Resample so that a drum between two semitones lands on a tempered note."""
    step = 2**(semitones/12)
    pos = np.arange(0, len(x)-1, step)
    out = np.column_stack([np.interp(pos, np.arange(len(x)), c) for c in x.T])
    return np.rint(out).astype("<i2")


def build(source):
    paths = {p.name: p for p in source.rglob("*.wav")}
    used = {}
    for voice, (pattern, notes) in WINDS.items():
        bank = {}
        for note, marks in notes.items():
            root = RETUNED.get((voice, note), key(note))
            for layer, mark in enumerate(marks):
                name = pattern.format(note, mark)
                bank[f"{root}_{layer}_0"] = steady(prepare(paths[name], root, SECONDS, bowed=True))
                used[f"{voice}/{root}_{layer}_0"] = name
        np.savez_compressed(DEST/f"{voice}.npz", **bank)
    bank = {}
    for drum, (measured, root, marks) in TIMPANI.items():
        for layer, mark in enumerate(marks):
            for take in range(2):
                name = f"Timpani{drum}_Hit_v{mark}_rr{take+1}_Sum.wav"
                bank[f"{root}_{layer}_{take}"] = retune(prepare(paths[name], root, 4), root-measured)
                used[f"timpani/{root}_{layer}_{take}"] = name
    np.savez_compressed(DEST/"timpani.npz", **bank)
    index = DEST/"sources.json"
    known = json.loads(index.read_text(encoding="utf8"))
    known = {k: v for k, v in known.items() if k.split("/")[0] not in (*WINDS, "timpani")}
    index.write_text(json.dumps(known | used, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
