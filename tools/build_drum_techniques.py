"""Prepare CC0 kit details from VCSL WAVs and local Freesound HQ previews."""
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE


@lru_cache(maxsize=4)
def load(path):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", "highpass=f=48",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"
    ])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def build(vcsl, previews):
    paths = {p.name: p for p in vcsl.rglob("*.wav")}
    bank, manifest = {}, {}

    def add(piece, layer, take, src, start=0, end=None, gap=None):
        path = previews/f"{src}.mp3" if isinstance(src, int) else paths[src]
        audio = load(path)
        a = round(start*RATE/1000)
        b = len(audio) if end is None else round(end*RATE/1000)
        if b > len(audio) or b-a < .08*RATE:
            raise ValueError(f"Check source length of {path}")
        x = audio[a:b].astype(float)
        roll = piece in ("snare_roll", "roll_build")
        # Trim only before the first stroke, including the quieter grace note.
        peak = np.abs(x[:RATE//10]).max()
        skip = max(0, int(np.argmax(np.max(np.abs(x), axis=1) > peak*.048))-48)
        x = x[skip:]
        ref = x if roll else x[:RATE//8]
        level = {"snare_ghost": .052, "snare_roll": .069, "roll_build": .069}.get(piece, .108)
        if np.std(ref) < 1e-6:
            raise ValueError(f"Silent take {path}")
        x *= min(.94/abs(x).max(), level/np.std(ref))
        # Remove residual room signal at the cut without clipping the grace note.
        ramp = 96 if start and piece in ("snare_ghost", "flam") and skip == 0 else 12
        x[:ramp] *= np.sin(np.linspace(0, np.pi/2, ramp))[:, None]**2
        fade_seconds = {"flam": .19, "snare_ghost": .115}.get(piece, .06 if roll else .016)
        fade = min(len(x)//2, round(RATE*fade_seconds))
        x[-fade:] *= np.cos(np.linspace(0, np.pi/2, fade))[:, None]**2
        name = f"{piece}_{layer}_{take}"
        bank[name] = np.rint(x*32767).astype("<i2")
        manifest[name] = dict(piece=piece, file=path.name, start_frame=a+skip, end_frame=b)
        if gap is not None:
            manifest[name]["gap_ms"] = gap

    # Preserve individual soft strokes and the short natural buzz of the snare.
    add("snare_ghost", 0, 0, 46567)
    for i in (1, 2, 3):
        add("snare_ghost", 0, i, f"snare3_ppp_rr{i}.wav")
    for i, (a, b) in enumerate([(0, 354), (378, 700), (1107, 1440), (1462, 1792)]):
        add("snare_ghost", 1, i, 809814, a, b)
    add("open_rimshot", 0, 0, 46565)
    add("closed_rimshot", 0, 0, 46564)
    # One continuous performance per flam. Gap is the measured peak spacing in ms.
    for i, (source, start, stop, gap) in enumerate([
        (809814, 727, 1090, 41), (809814, 1811, 2150, 59),
        (809814, 2929, 3280, 59), (809814, 4040, 4400, 41),
        (809803, 1120, 1450, 25), (809803, 2220, 2555, 35),
        (809789, 688, 1375, 62), (809789, 4816, 5345, 52),
    ]):
        add("flam", i//4, i%4, source, start, stop, gap)
    for layer, v in enumerate((3, 4, 5)):
        add("snare_roll", layer, 0, f"Snare4_rollSN_v{v}_rr1_Mid.wav")
    add("roll_build", 0, 0, 809807, 0, 5600)
    add("roll_build", 1, 0, 809790, 0, 3100)
    for i in range(2):
        add("loose_hat", 0, i, f"HiHat_HitLoose_rr{i+1}_Mid.wav", 0, 900)
    add("open_close_hat", 0, 0, "HiHat_HitOC_rr5_Mid.wav", 0, 950)

    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST/"drum_techniques.npz", **bank)
    (DEST/"drum_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
