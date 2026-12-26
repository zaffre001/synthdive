"""Build the electric articulation bank from selected EG-IPT v1 DI WAV files."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, loop_body

OPEN = (64, 59, 55, 50, 45, 40)


def selection():
    # EG-IPT numbers successive frets in steps of two, except the final take.
    for string, base in enumerate(OPEN, 1):
        for pickup, first in (("bridge", 55), ("neck", 43), ("couple", 49)):
            if pickup == "couple" and string < 4:
                continue
            for fret in range(0, 21 if string == 1 else 5, 2):
                name = f"HB-{pickup}_muted_{first-string}-{2*fret+2:02}_{string}s_DI.wav"
                yield name, "palm_mute", base+fret, 0
        for fret in ([0, 3, 6, 9, 12, 15, 18, 20] if string == 1 else [0, 3]):
            name = f"HB-bridge_tremolo_{19-string}-{2*fret+2:02}_{string}s_DI.wav"
            yield name, "tremolo_picking", base+fret, 0
        for delta, first in [(1, 146), (-1, 164), (2, 127), (-2, 130), (3, 127)]:
            if abs(delta) == 1:
                row, kind, start = first-string, "halftone", 5
                numbers = [2, 8, 14, 20, 21] if string == 1 else [2, 6] if string <= 3 else [4]
            elif abs(delta) == 2 and string in (2, 3):
                row, kind, start = first-6*(string-1), "wholetone", 7
                numbers = [2, 6, 10, 14, 18, 20, 21]
                if row == 124:  # The last pre-bend has almost no stable release.
                    numbers.pop()
            elif delta == 3 and string == 2:
                row, kind, start, numbers = first, "1-5-tone", 12, [2, 6, 10, 11]
            else:
                continue
            direction = "up" if delta > 0 else "down"
            for number in numbers:
                name = f"HB-bridge_bend-{direction}-{kind}_{row}-{number:02}_{string}s_DI.wav"
                yield name, "bend", base+start+(number-1)//2-min(0, delta), delta


def build(folder):
    bank, manifest = {}, {}
    for filename, kind, key, delta in selection():
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(folder/filename), "-af", "highpass=f=42",
            "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"
        ])
        x = np.frombuffer(raw, "<f4").astype(float)
        if np.std(x) < 1e-6:
            raise ValueError(filename)
        onset = int(np.argmax(abs(x) > .04*max(abs(x[:RATE//4]))))
        x = x[max(0, onset-round(.002*RATE)):]
        name = Path(filename).stem
        meta = dict(articulation=kind, midi=key, bend_semitones=delta, file=filename)
        if kind == "bend":
            # Crossfade only after arrival, avoiding the release noise at the end.
            x = x[:round(.88*len(x))]
            meta["loop_start"] = loop_body(x, .73, .84, .034)
        elif kind == "tremolo_picking":
            x = x[:round(1.84*RATE)]
            meta["loop_start"] = loop_body(x, .17, .45, .046)
        else:
            x = x[:round(.45*RATE)]
            x[-640:] *= np.linspace(1, 0, 640)
        x *= min(.92/np.max(abs(x)), .091/np.std(x[:RATE//6]))
        bank[name] = np.rint(x*32767).astype("<i2")
        manifest[name] = meta
    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST/"electric_techniques.npz", **bank)
    (DEST/"electric_techniques.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
