"""Prepare CC0 VCSL single notes from a local source directory (requires ffmpeg)."""
from pathlib import Path
import subprocess
import sys

import numpy as np

RATE = 32000
DEST = Path(__file__).resolve().parents[1] / "synthdive" / "banks"


def loop_body(x, lower=.27, upper=.53, overlap=.075):
    # Match both the phase and the movement of the vibrato. Crossfade once
    # offline so every subsequent pass starts on a continuous waveform.
    width = round(overlap*RATE)
    start = round(lower*len(x))
    stop = round(upper*len(x))
    ref = x[-width:]
    region = x[start:stop+width]
    energy = np.cumsum(np.r_[0., region**2])
    power = energy[width:] - energy[:-width]
    similarity = np.correlate(region, ref, "valid") / np.sqrt(power+1e-12)
    join = start + int(np.argmax(similarity))
    fade = .5 - .5*np.cos(np.linspace(0, np.pi, width))
    x[-width:] = ref*(1-fade) + x[join:join+width]*fade
    return join+width


def prepare(path, key, seconds, release=False, *, bowed=False):
    # Remove low room rumble without cutting the fundamental of low notes.
    cutoff = min(95, 0.52 * 440 * 2**((key-69)/12))
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-t", str(seconds),
        "-af", f"highpass=f={cutoff},highpass=f={cutoff}", "-ar", str(RATE),
        "-ac", "2", "-f", "f32le", "-",
    ])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2).copy()
    if not release:
        # Keep the pick or hammer transient but trim inconsistent lead-in.
        peak = np.abs(x[:RATE if bowed else RATE//4]).max()
        onset = np.argmax(np.max(np.abs(x), axis=1) > .07 * peak)
        x = x[max(0, onset - RATE//(40 if bowed else 200)):]
    rms = np.sqrt(np.mean(x[:RATE if bowed else RATE//4]**2))
    target = .006 if release else .10
    x *= min(.94 / np.abs(x).max(), target / rms)
    fade = min(len(x)//3, int(RATE * (.15 if release else .8)))
    if bowed:
        fade = max(2, RATE//100)
    x[-fade:] *= np.cos(np.linspace(0, np.pi/2, fade))[:, None]**2
    return np.rint(x * 32767).astype("<i2")


def build(source):
    paths = {p.name: p for p in source.rglob("*.wav")}
    DEST.mkdir(exist_ok=True)
    piano = {}
    for key in range(24, 101, 4):
        note = ("C", "E", "G#")[(key//4) % 3] + str(key//12-1)
        for layer in range(3):
            suffix = f"_Close_{note}_vl{layer+2}_rr1.wav"
            piano[f"{key}_{layer}"] = prepare(paths["JHPiano_NoSus"+suffix], key, 6)
            if key <= 84:
                piano[f"{key}_{layer}_off"] = prepare(
                    paths["JHPiano_NoSusRel"+suffix], key, .65, True)
    np.savez_compressed(DEST / "piano.npz", **piano)

    harp = {}
    for note in "B1 D2 F2 A2 C3 E3 G3 B3 D4 F4 A4 C5 E5 G5 B5 D6 F6 A6 B6".split():
        key = 12 * (int(note[1])+1) + "C D EF G A B".index(note[0])
        for layer, mark in enumerate(("mf", "f")):
            take = (3-layer) if note == "C3" else 1
            harp[f"{key}_{layer}"] = prepare(paths[f"KSHarp_{note}_{mark}{take}.wav"], key, 5)
    np.savez_compressed(DEST / "harp.npz", **harp)

    marimba = {}
    for note in "F1 C2 G2 B2 F3 C4 G4 B4 F5 C6".split():
        # The marimba files use C3 for middle C.
        key = 12 * (int(note[1])+2) + "C D EF G A B".index(note[0])
        for layer, mark in enumerate(("soft", "med", "loud")):
            if key >= 89 and layer == 0:
                continue  # Room noise dominates these two very quiet recordings.
            name = f"Marimba_hit_Outrigger_{note}_{mark}_01.wav"
            marimba[f"{key}_{layer}"] = prepare(paths[name], key, 3)
    np.savez_compressed(DEST / "marimba.npz", **marimba)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
