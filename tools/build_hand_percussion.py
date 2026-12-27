"""Extract CC0 tambourine, triangle and shaker takes from local recordings.

Run python3 tools/build_hand_percussion.py <folder> with FFmpeg installed.
Use the original VSCO 2 CE and VCSL WAV basenames and the two Freesound
HQ previews 249706.mp3 and 699895.mp3. See synthdive/banks/CREDITS.txt.
"""
from collections import Counter
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

TAMBOURINE, TRIANGLE, SHAKER = "tambourine", "orchestral_triangle", "shaker"


def read(path, voice):
    # The small shaker microphone picks up substantial low-frequency rumble.
    cutoff = {TAMBOURINE: 160, TRIANGLE: 210, SHAKER: 350}[voice]
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-af", f"highpass=f={cutoff},highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(data, "<f4").reshape(-1, 2)


def build(folder):
    paths = {p.name: p for p in folder.rglob("*") if p.is_file()}
    bank, manifest = {}, {}
    counts = Counter()

    def add(voice, style, stem, level=1, *, start=None, stop=None, end=None, peak=None):
        file = stem if stem.endswith(".mp3") else stem+".wav"
        x = read(paths[file], voice)
        if start is None:
            # Retain the quiet movement leading into a jingle or a shake.
            amplitude = abs(x).max(axis=1)
            first = max(0, int(np.argmax(amplitude > .035*amplitude.max()))-RATE//200)
        else:
            first = round(start*RATE)
        x = x[first:round(stop*RATE) if stop else None].copy()
        group = f"{voice}_{style}_{level}"
        name = f"{group}_{counts[group]}"
        counts[group] += 1
        meta = dict(voice=voice, articulation=style, dynamic=level,
                    bank="hand_percussion", file=file, offset=first, frames=len(x))
        if end:
            # Boundary after the last stroke. The remaining sound is the ring.
            meta["end"] = round(end*RATE)-first
        if peak:
            # Centre a 100 ms RMS window near the swell's strongest passage.
            anchor = round(peak*RATE)-first
            lo, hi, width = anchor-RATE//4, anchor+RATE//4, RATE//10
            power = np.cumsum(np.r_[0., np.mean(x[lo:hi]**2, axis=1)], dtype=float)
            meta["peak"] = lo+int(np.argmax(power[width:]-power[:-width]))+width//2
        for marker in ("end", "peak"):
            if marker in meta and not 0 < meta[marker] < len(x):
                raise ValueError(f"Invalid {marker} in {file}")
        width = RATE//50
        rms = np.sqrt(np.mean(x[:len(x)//width*width].reshape(-1, width*2)**2, axis=1).max())
        target = {TAMBOURINE: .075, TRIANGLE: .062, SHAKER: .068}[voice]
        gain = min(.92/abs(x).max(), target/rms)
        # Leave the sharp attack and the decay just after a stopped roll intact.
        fade = min(RATE//5, len(x)//10, (len(x)-meta.get("end", 0))//3)
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        bank[name] = np.rint(x*(gain*32767)).astype("<i2")
        manifest[name] = meta

    # VSCO 2 CE has stereo sums and two performances per hit strength.
    for layer, level in [(1, 1), (2, 84)]:
        for rr in (1, 2):
            add(TAMBOURINE, "hit", f"Tamb1-Hit_v{layer}_rr{rr}_Sum", level)
            for style, suffix in [("open", ""), ("damped", "M"), ("muted", "FM")]:
                add(TRIANGLE, style, f"Triangle3-Hit{suffix}_v{layer}_rr{rr}_Sum", level)
    for rr in (1, 2):
        add(TAMBOURINE, "shake", f"Tamb1-Shake_v1_rr{rr}_Sum")
        for direction in ("down", "up"):
            add(TAMBOURINE, direction, f"tambourine_{direction}_rr{rr}")
    for layer, level, start, end in [(1, 1, .64, 9.35), (2, 58, 0, 8.88), (3, 98, 0, 8.03)]:
        add(TAMBOURINE, "roll", f"Tamb1-Roll_v{layer}_rr1_Sum", level, start=start, end=end)
    add(TAMBOURINE, "slow_roll", "tamb2_rollSlow", start=0, end=2.842)
    add(TAMBOURINE, "fast_roll", "tamb2_rollFast", start=0, end=4.24)
    add(TRIANGLE, "roll", "Triangle3-Roll_v2_rr1_Sum", start=0, end=16.91, stop=27.5)

    for rr, end in [(1, 2.04), (2, 3.29)]:
        for direction in ("Down", "Up"):
            for model, level in [("LowFaster", 1), ("HighFaster", 80)]:
                add(SHAKER, direction.lower(), f"Mid_Shaker{model}_{direction}_rr{rr}", level)
            add(SHAKER, "double_"+direction.lower(), f"Mid_ShakerDouble_{direction}_rr{rr}")
        add(SHAKER, "slap", f"Mid_Shaker_Slap_rr{rr}")
        add(SHAKER, "roll", f"Mid_Shaker_Roll_Fast_rr{rr}", start=0, end=end)
        add(SHAKER, "hit", f"LShaker_Hit_rr{rr}_Mid")
    for direction, code, takes in [("down", "D", (2, 3)), ("up", "U", (1, 4))]:
        for rr in takes:
            add(SHAKER, "large_"+direction, f"LShaker_Shake1{code}_rr{rr}_Mid")

    # Each excerpt preserves a single build and its entire performed diminuendo.
    for start, peak, stop in [(.16, 1.08, 5.8), (13.91, 16.22, 20.48), (22.29, 24.09, 29.42)]:
        add(TAMBOURINE, "crescendo", "699895.mp3", start=start, peak=peak, stop=stop)
    for start, peak, stop in [(.16, 1.25, 4.52), (5.0, 6.86, 11.28), (11.89, 13.36, 16.78)]:
        add(SHAKER, "crescendo", "249706.mp3", start=start, peak=peak, stop=stop)

    np.savez_compressed(DEST/"hand_percussion.npz", **bank)
    (DEST/"hand_percussion.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")
    print(Counter(m["voice"] for m in manifest.values()))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
