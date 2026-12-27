"""Build pedal-down notes, key returns, pedal actions and complete piano sweeps.

Place the VCSL WAVs, Salamander rel*.flac files and two Freesound HQ previews
(ID.mp3) in the supplied folder. Requires ffmpeg and the existing piano bank.
"""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, prepare

# Isolated strokes only. Offsets in the decoded HQ previews, in milliseconds.
SWEEPS = [
    ("up", "146271", 2100, 3910, 38),
    ("up", "396964", 57515, 61100, 90),
    ("down", "396964", 113555, 115320, 300),
    ("down", "396964", 128505, 132350, 80),
]


def sweep(path, start, end, cutoff):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-ar", str(RATE), "-ac", "2",
        "-af", f"highpass=f={cutoff},highpass=f={cutoff}", "-f", "f32le", "-",
    ])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2)[start*32:end*32].copy()
    if len(x) != (end-start)*32 or not x.any():
        raise ValueError(f"Missing audio at {start} ms in {path}")
    x *= min(.9/abs(x).max(), .1/np.sqrt(np.mean(x[:RATE]**2)))
    x[:640] *= np.linspace(0, 1, 640)[:, None]
    x[-16000:] *= np.cos(np.linspace(0, np.pi/2, 16000))[:, None]**2
    return np.rint(x*32767).astype("<i2")


def build(folder):
    manifest = {}
    for layer in range(3):
        bank = {}
        for key in range(24, 101, 4):
            note = ("C", "E", "G#")[(key//4) % 3] + str(key//12-1)
            suffix = f"_Close_{note}_vl{layer+2}_rr1.wav"
            path = folder/("JHPiano_Sus"+suffix)
            name = f"sustain_{key}_{layer}"
            seconds = 20 if key < 56 else 15 if key < 76 else 9
            bank[name] = prepare(path, key, seconds)
            manifest[name] = dict(file=path.name, bank=f"piano_sustain_{layer}", root=key,
                                  layer=layer, frames=len(bank[name]))
            if key <= 84:
                manifest[f"damper_{key}_{layer}"] = dict(file="JHPiano_NoSusRel"+suffix,
                    bank="piano", sample=f"{key}_{layer}_off", root=key, layer=layer)
        np.savez_compressed(DEST/f"piano_sustain_{layer}.npz", **bank)

    bank = {}
    for key in range(21, 104):
        path = folder/f"rel{key-20}.flac"
        name = f"key_release_{key}"
        # Preserve the measured delay from key-up to hammer return.
        bank[name] = prepare(path, 45, .6, release=True)
        manifest[name] = dict(file=path.name, root=key)
    for action, label in (("down", "On"), ("up", "Off")):
        for take in range(4):
            path = folder/f"Player_Ped{label}_{take:03d}.wav"
            name = f"pedal_{action}_{take}"
            x = prepare(path, 33, 1.9, bowed=True).astype(float)
            # Mechanical noise sits well below the piano attack.
            x *= min(.13, 2200/np.max(abs(x)))
            x[-4800:] *= np.linspace(1, 0, 4800)[:, None]
            bank[name] = np.rint(x).astype("<i2")
            manifest[name] = dict(file=path.name, action=action)
    for direction, source, start, end, cutoff in SWEEPS:
        path = folder/f"{source}.mp3"
        name = f"glissando_{direction}_{source}_{start}"
        bank[name] = sweep(path, start, end, cutoff)
        manifest[name] = dict(file=path.name, direction=direction, start_ms=start, end_ms=end)
    for name, x in bank.items():
        manifest[name].update(bank="piano_actions", frames=len(x))
    np.savez_compressed(DEST/"piano_actions.npz", **bank)
    (DEST/"piano_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
