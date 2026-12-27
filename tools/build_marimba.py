"""Extract University of Iowa MIS marimba strikes, rolls and closing pairs.

Supply both the individually edited ff stereo AIFFs and the pp/mf octave
AIFFs in one folder. Only the first note of an octave file is used.
"""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

NOTES = "C Db D Eb E F Gb G Ab A Bb B".split()
# Audited onsets in milliseconds. For each roll keep the first and final two
# impacts in the source timeline. A pair is an unbroken excerpt of that roll.
# key, yarn, dead, roll start, penultimate, final
LOUD = [
    (41, 140, 25, 50, 8377, 8486), (42, 88, 21, 95, 7280, 7390),
    (45, 54, 21, 32, 7429, 7538), (48, 125, 19, 40, 6631, 6745),
    (51, 124, 38, 51, 6238, 6355), (54, 118, 39, 32, 6709, 6829),
    (57, 88, 72, 40, 7761, 7876), (60, 101, 32, 49, 6373, 6484),
    (63, 69, 29, 53, 6867, 6990), (66, 71, 32, 50, 7329, 7447),
    (69, 65, 34, 40, 4885, 4991), (72, 51, 39, 82, 3984, 4086),
    (75, 72, 34, 23, 4804, 4902), (78, 56, 31, 30, 5102, 5197),
    (81, 50, 41, 27, 3884, 3996), (84, 74, 31, 35, 4057, 4199),
    (87, 86, 31, 32, 4232, 4335), (90, 61, 47, 27, 3097, 3200),
    (93, 104, 27, 19, 2831, 2938), (96, 59, 42, 84, 4115, 4221),
]
MEDIUM = [
    (48, 193, None, 272, 4349, 4465), (60, 440, None, 288, 3961, 4047),
    (72, 431, None, 413, 3508, 3614), (84, 279, None, 205, 3635, 3719),
    (96, 422, None, 291, 3705, 3800),
]
# Very quiet closing strokes have too little attack for a standalone pair.
SOFT = [
    (48, 729, 915, 510, None, 5420), (60, 533, 649, 325, None, 5300),
    (72, 668, 945, 600, None, 5492), (84, 1085, 481, 608, None, 3835),
    (96, 572, 669, 137, None, 4435),
]


def denoise(x, start):
    """Estimate the quiet-take noise floor from the pre-roll in each channel."""
    size, hop = 1024, 512
    window = np.sqrt(np.hanning(size+1)[:-1])[:, None]
    frames = np.lib.stride_tricks.sliding_window_view(x, size, axis=0)[::hop].swapaxes(1, 2)
    bins = np.fft.rfft(frames*window, axis=1)
    floor = np.median(abs(bins[1:start//hop-2])**2, axis=0)
    gain = np.maximum(.1, 1-2.5*floor/(abs(bins)**2+1e-16))
    frames = np.fft.irfft(bins*gain, axis=1)*window
    filtered = np.zeros_like(x)
    for i, frame in enumerate(frames):
        filtered[i*hop:i*hop+size] += frame
    return filtered


def extract(path, key, start, stop, style):
    nominal = 440*2**((key-69)/12)
    cutoff = min(850, nominal*.64)
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-t", str(stop/1000),
        "-af", f"highpass=f={cutoff},highpass=f={cutoff}", "-ar", str(RATE),
        "-ac", "2", "-f", "f32le", "-",
    ])
    x = np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)
    if ".pp." in path.name:
        x = denoise(x, start*32)
    x = x[start*32:]
    if len(x) < RATE//5 or not x.any():
        raise ValueError(f"Missing stroke in {path}")
    # Measure the played pitch rather than imposing an assumed tuning on
    # the short, pitch-bending damped note or the resonating wooden bar.
    mono = x[:RATE if style == "roll" else RATE//5].mean(axis=1)
    spectrum = abs(np.fft.rfft(mono*np.hanning(len(mono)), RATE*5))
    lo, hi = round(nominal*4.75), round(nominal*5.25)
    hz = (lo+int(spectrum[lo:hi].argmax()))/5
    window = RATE if style == "roll" else RATE//8
    x *= min(.90/abs(x).max(), .095/np.sqrt(np.mean(x[:window]**2)))
    fade = min(len(x)//3, RATE//4)
    x[:96] *= np.linspace(0, 1, 96)[:, None]
    x[-fade:] *= np.cos(np.linspace(0, np.pi/2, fade))[:, None]**2
    return np.rint(x*32767).astype("<i2"), hz


def build(folder):
    bank, manifest = {}, {}
    for dynamic, rows in (("pp", SOFT), ("mf", MEDIUM), ("ff", LOUD)):
        for key, yarn, dead, first, pair, last in rows:
            octave = key//12-1
            note = NOTES[key%12]+str(octave)
            suffix = note+".stereo" if dynamic == "ff" else note+(f"B{octave}" if octave < 7 else "")
            for source, style, onset, end in (
                ("yarn", "single_stroke", yarn, min(2950, yarn+2200)),
                ("deadstroke", "dead_stroke", dead, (dead or 0)+410),
                ("roll", "roll", first, last+(1550 if dynamic == "ff" else 800)),
            ):
                if onset is None:
                    continue
                path = folder/f"Marimba.{source}.{dynamic}.{suffix}.aif"
                name = f"{style}_{key}_{dynamic}"
                start = onset-7
                sound, hz = extract(path, key, start, end, style)
                bank[name] = sound
                meta = dict(file=path.name, sample=name, articulation=style, dynamic=dynamic,
                            root=key, hz=hz, start_ms=start, frames=len(sound))
                manifest[name] = meta
                if style == "roll":
                    meta["last_ms"] = last-start
                    if len(sound) < (meta["last_ms"]+140)*32:
                        raise ValueError(f"Missing release in {path}")
                    if pair:
                        # Index the same PCM so the two attacks and their
                        # natural decay need no duplicate storage.
                        offset = (pair-onset)*32
                        manifest[f"double_stroke_{key}_{dynamic}"] = dict(
                            meta, articulation="double_stroke", start_ms=pair-7, offset=offset,
                            frames=len(sound)-offset, gap_ms=last-pair, last_ms=last-pair+7)
    np.savez_compressed(DEST/"marimba_techniques.npz", **bank)
    (DEST/"marimba_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
