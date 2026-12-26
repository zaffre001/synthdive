"""Extract individual pinch harmonics from local Freesound HQ previews."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

# Source id, start/end seconds and the centre of the audible partial in Hz.
TAKES = [
    (133998, 2.220, 4.265, 955),
    (133998, 6.102, 7.900, 955),
    (133998, 5.280, 6.075, 1190),
    (133998, 14.110, 15.280, 1430),
    (275364, .045, 2.120, 294),
    (275365, .095, 2.000, 392),
]


def loop_body(x):
    # Match both the phase and the movement of the vibrato. Crossfade once
    # offline so every subsequent pass starts on a continuous waveform.
    width = round(.075*RATE)
    start = round(.27*len(x))
    stop = round(.53*len(x))
    ref = x[-width:]
    region = x[start:stop+width]
    energy = np.cumsum(np.r_[0., region**2])
    power = energy[width:] - energy[:-width]
    similarity = np.correlate(region, ref, "valid") / np.sqrt(power+1e-12)
    join = start + int(np.argmax(similarity))
    fade = .5 - .5*np.cos(np.linspace(0, np.pi, width))
    x[-width:] = ref*(1-fade) + x[join:join+width]*fade
    return join+width


def build(folder):
    bank, manifest = {}, {}
    for ident, start, stop, root in TAKES:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(folder/f"{ident}.mp3"),
            "-af", "highpass=f=75", "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"
        ])
        x = np.frombuffer(raw, "<f4")[round(start*RATE):round(stop*RATE)].astype(float)
        if len(x) != round((stop-start)*RATE) or np.std(x) < 1e-5:
            raise ValueError(f"Check source {ident}")
        family = "guitar" if ident == 133998 else "bass"
        name = f"{family}-{ident}-{round(start*1000)}"
        # Keep the bass pick audible without letting it overwhelm the ring.
        x = .32*np.tanh(x*(.32/np.std(x[RATE//4:])))
        join = loop_body(x)
        bank[name] = np.rint(x*32767).astype("<i2")
        manifest[name] = dict(freesound_id=ident, start=start, end=stop, hz=root, loop_start=join)
    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST/"harmonics.npz", **bank)
    (DEST/"harmonics.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
