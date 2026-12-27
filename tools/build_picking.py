"""Prepare the CC0 Shinyguitar pickup channel from a local checkout (ffmpeg)."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, loop_body

NOTES = "e2 gb2 a2 c3 eb3 gb3 a3 c4 eb4 gb4 a4 c5 eb5 gb5 a5 c6".split()


def tuning(x, midi):
    """Measure the settled string, keeping the pitch excursion at the attack."""
    body = x[round(.14*RATE):round(.52*RATE)]
    size = 4*RATE
    spectrum = np.abs(np.fft.rfft(body*np.hanning(len(body)), size))
    cents = np.arange(-35, 36)
    bins = 440*2**((midi-69+cents/100)/12)*size/RATE
    power = sum(np.interp(bins*h, np.arange(len(spectrum)), spectrum)/h for h in (1, 2, 3))
    return int(cents[np.argmax(power)])


def sustain_loop(x):
    # A pluck decays even within one loop. Level the repeat region so it won't
    # swell at every wrap, especially on the thin strings. Playback adds decay.
    body = x[len(x)//2:]
    levels = np.array([np.std(block) for block in np.array_split(body, 10)])
    gain = np.clip(np.median(levels)/np.maximum(levels, 1e-6), .5, 2.)
    gain[0] = 1
    body *= np.interp(np.arange(len(body)), (np.arange(10)+.5)*len(body)/10, gain)
    return loop_body(x, .60, .76, .064)


def build(folder):
    bank, manifest = {}, {}

    def add(name, basename, seconds, level, **meta):
        path = folder/"Samples"/"electric"/(basename+"_2.wav")
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(path), "-t", str(seconds),
            "-af", "highpass=f=45", "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"
        ])
        x = np.frombuffer(raw, "<f4").astype(float)
        if "layer" in meta:
            meta["cents"] = tuning(x, meta["midi"])
            meta["loop_start"] = sustain_loop(x)
            window = round(.14*RATE)
        else:
            fade = round(.025*RATE)
            x[-fade:] *= np.linspace(1, 0, fade)
            window = round(.055*RATE)
        rms = np.std(x[:window])
        if rms < 1e-6:
            raise ValueError(path)
        x *= min(.94/np.max(np.abs(x)), level/rms)
        bank[name] = np.rint(x*32767).astype("<i2")
        manifest[name] = dict(file=path.name, **meta)

    for midi, note in zip((40, *range(42, 85, 3)), NOTES, strict=True):
        for rr in range(1, 5):
            for layer in range(1, 5):
                suffix = f"vl{layer}_rr{rr}"
                add(f"{midi}_{suffix}", f"{note}_{suffix}", 1.48 if midi < 60 else 1.12,
                    .098, midi=midi, layer=layer)
            add(f"{midi}_release_rr{rr}", f"{note}_release_rr{rr}", .15, .012, midi=midi)
    for rr in range(1, 6):
        # The source numbers muted strings from low to high, opposite to SynthDive.
        for string in range(1, 7):
            add(f"ghost_{string}_rr{rr}", f"mute_string{7-string}_rr{rr}", .16, .084,
                string=string)
        # Group the multi-string strokes by their attack and energy.
        for mark, group in (("soft", 4), ("medium", 1), ("hard", 2)):
            add(f"ghost_{mark}_rr{rr}", f"mute_strings{group}_rr{rr}", .16, .103)
    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST/"picking.npz", **bank)
    (DEST/"picking.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
