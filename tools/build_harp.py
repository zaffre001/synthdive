"""Extract harp gestures from the Commons originals and Freesound HQ previews in CREDITS.txt."""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

# File, start/end (ms), edge fades (ms). Trim before speech or handling noise.
TAKES = {
    "glissando_up_down_0": ("594961.mp3", 84, 4200, 8, 500),
    "glissando_up_down_1": ("Gliss.ogg", 770, 4950, 12, 240),
    "glissando_up_0": ("594961.mp3", 84, 1320, 8, 155),
    "glissando_up_1": ("AkkordGliss.ogg", 195, 2900, 8, 550),
    "glissando_up_2": ("809123.mp3", 3990, 7860, 8, 520),
    "glissando_down_0": ("594961.mp3", 1130, 4200, 76, 500),
    "glissando_down_1": ("Gliss.ogg", 1960, 4950, 65, 240),
    "glissando_down_2": ("809123.mp3", 87, 3890, 6, 480),
    "arpeggio": ("4501.mp3", 18, 4460, 5, 570),
    "harmonic_soft": ("String_harmonic_overtones_on_a_harp.oga", 610, 2370, 6, 300),
    "harmonic_loud": ("String_harmonic_overtones_on_a_harp.oga", 3972, 5960, 5, 320),
}

# Keep the sound of each string being stopped. Last note is held longer.
MUTES = [(48, 303, 750), (50, 751, 1199), (52, 1200, 1660), (53, 1665, 2126),
         (55, 2127, 2588), (57, 2589, 3055), (59, 3056, 3536), (60, 3540, 4860)]


def read(path):
    cutoff = 310 if path.suffix == ".oga" else 55
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-af", f"highpass=f={cutoff},highpass=f={cutoff}", "-ar", str(RATE),
        "-ac", "2", "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)


def clean_harmonic(x):
    # Keep the finger attack. Suppress background clicks and room noise
    # between the measured C5 partials during the decay.
    freq = np.fft.rfftfreq(len(x), 1/RATE)
    order = np.maximum(1, np.rint(freq/524))
    weight = np.exp(-.5*((freq-524*order)/(14+order*3))**2)
    clean = np.fft.irfft(np.fft.rfft(x, axis=0)*weight[:, None], n=len(x), axis=0)
    mix = np.clip((np.arange(len(x))/RATE-.09)/.11, 0, 1)[:, None]
    x += (clean-x)*mix


def build(folder):
    manifest, bank, recordings = {}, {}, {}
    takes = TAKES.copy()
    for key, start, end in MUTES:
        takes[f"mute_{key}"] = ("Etouffer.ogg", start, end, 5, 37)
    for name, (file, start, end, fade_in, fade_out) in takes.items():
        if file not in recordings:
            recordings[file] = read(folder/file)
        x = recordings[file][start*RATE//1000:end*RATE//1000].copy()
        if len(x) != (end-start)*RATE//1000 or not x.any():
            raise ValueError(f"Missing audio for {name}")
        meta = dict(file=file, start_ms=start, end_ms=end, frames=len(x))
        if name.startswith("harmonic_"):
            clean_harmonic(x)
            meta.update(root=72)
        elif name.startswith("mute_"):
            meta.update(root=int(name.split("_")[1]))
        elif name.startswith("glissando_"):
            meta.update(direction=name[len("glissando_"):-2])
        if "root" in meta:
            mono = x[:RATE//3].mean(axis=1)
            spectrum = np.fft.rfft(mono*np.hanning(len(mono)), 10*RATE)
            meta["hz"] = int(np.argmax(abs(spectrum)))/10
        n, m = fade_in*RATE//1000, fade_out*RATE//1000
        x[:n] *= np.linspace(0, 1, n)[:, None]
        x[-m:] *= np.cos(np.linspace(0, np.pi/2, m))[:, None]**2
        window = RATE//4 if "root" in meta else RATE
        x *= min(.9/np.max(abs(x)), .1/np.sqrt(np.mean(x[:window]**2)))
        bank[name] = np.rint(x*32767).astype("<i2")
        manifest[name] = meta
    np.savez_compressed(DEST/"harp_techniques.npz", **bank)
    (DEST/"harp_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
