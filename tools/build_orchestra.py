"""Build the CC0 brass, woodwind and timpani banks from VSCO 2 CE (requires ffmpeg).

    python3 tools/build_orchestra.py /path/to/VSCO-2-CE
    python3 tools/build_orchestra.py /path/to/VSCO-2-CE endings   (only wind_endings.npz)

Wind notes are stored as `<midi>_<layer>_0` (layer 0 soft, 1 loud; some notes have
only one recording). Timpani strikes are stored as `<midi>_<layer>_<take>`.
The recorded end of each wind note goes to wind_endings.npz as `<voice>_<midi>_<layer>`.
"""
import json
import subprocess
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


def ending(path, root, held):
    """The recorded end of a held note, from just before the player lets go until it has died away.

    Its start is matched to the level of `held`, the stored sustain, so one can follow the other.
    Returns None when the recording stops before the note does, or ends on another pitch.
    """
    cutoff = min(95, 0.52 * 440 * 2**((root-69)/12))
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", f"highpass=f={cutoff},highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)
    hop = RATE//100
    power = np.array([np.mean(x[i:i+hop]**2) for i in range(0, len(x)-hop, hop)])
    onset = np.argmax(power > .005*power.max())
    span = len(power)-onset
    body = np.median(power[onset+span//4:onset+span*3//5])
    # Some players fade before they stop: the last moment within 10 dB of the body is the stop itself.
    stop = np.flatnonzero(power >= .1*body)[-1]*hop
    clip = x[max(0, stop-RATE*6//100):stop+RATE*64//100].copy()
    head = np.sqrt(np.mean(clip[:RATE*3//100]**2))
    if len(clip) < RATE//5 or np.sqrt(np.mean(clip[-RATE//20:]**2)) > .18*head:
        return None
    # A few recordings crack to another note as the player stops: keep only endings on the note.
    n = min(len(clip), RATE//5)
    spectrum = np.abs(np.fft.rfft(clip[:n].mean(axis=1)*np.hanning(n), 4*n))
    partial = np.argmax(spectrum)*RATE/(4*n) / (440 * 2**((root-69)/12))
    if round(partial) < 1 or abs(partial-round(partial)) > .04*round(partial):
        return None
    quiet = np.flatnonzero(np.abs(clip).max(axis=1) > .003*np.abs(clip).max())[-1]
    clip = clip[:max(RATE//5, quiet)]
    level = np.sqrt(np.mean(held[len(held)//4:len(held)*9//10].astype(float)**2))
    clip *= min(4, level/(head*32767))*32767
    fade = len(clip)//3
    clip[-fade:] *= np.cos(np.linspace(0, np.pi/2, fade))[:, None]**2
    return np.rint(np.clip(clip, -32767, 32767)).astype("<i2")


def build_endings(source, used):
    """Write wind_endings.npz from the same recordings as the wind banks."""
    paths = {p.name: p for p in source.rglob("*.wav")}
    bank = {}
    for voice, (pattern, notes) in WINDS.items():
        with np.load(DEST/f"{voice}.npz") as held:
            for note, marks in notes.items():
                root = RETUNED.get((voice, note), key(note))
                for layer, mark in enumerate(marks):
                    name = pattern.format(note, mark)
                    clip = ending(paths[name], root, held[f"{root}_{layer}_0"])
                    if clip is not None:
                        bank[f"{voice}_{root}_{layer}"] = clip
                        used[f"wind_endings/{voice}_{root}_{layer}"] = name
    np.savez_compressed(DEST/"wind_endings.npz", **bank)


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
    build_endings(source, used)
    record(used)


def record(used):
    index = DEST/"sources.json"
    known = json.loads(index.read_text(encoding="utf8"))
    known = {k: v for k, v in known.items() if k.split("/")[0] not in {name.split("/")[0] for name in used}}
    index.write_text(json.dumps(known | used, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    if sys.argv[2:] == ["endings"]:
        # Only the endings, from the wind banks already built.
        found = {}
        build_endings(Path(sys.argv[1]), found)
        record(found)
    else:
        build(Path(sys.argv[1]))
