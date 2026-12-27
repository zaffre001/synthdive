"""Build the bowed articulation bank from the local sources in CREDITS.txt."""
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, prepare

# Isolated changes of note, in milliseconds in Freesound HQ previews.
# Keys are measured sounding pitches, independent of the uploaded title.
CHANGES = {
    "176099": [
        (39647, 45, 47), (40157, 47, 48), (40705, 48, 50), (41293, 50, 52),
        (42347, 54, 56), (42875, 56, 57), (43429, 57, 59), (43899, 59, 60),
        (44478, 60, 62), (45008, 62, 64), (45557, 64, 66), (46081, 66, 68),
        (46596, 68, 69), (47144, 69, 67), (48184, 65, 64), (48694, 64, 62),
        (49223, 62, 60), (49757, 60, 59), (50281, 59, 57), (51366, 55, 53),
        (51902, 53, 52), (52448, 52, 50), (52976, 50, 48), (53514, 48, 47),
        (54058, 47, 45),
    ],
    "356437": [
        (1299, 55, 57), (2369, 57, 58), (3281, 58, 60), (5218, 62, 63),
        (7139, 65, 67), (8172, 67, 65), (9060, 65, 63), (10063, 63, 62),
        (12941, 58, 57), (13996, 57, 55),
    ],
}


def midi(note, middle_c=3):
    accidental = note[1:-1]
    return (60 + 12*(int(note[-1])-middle_c) + "C D EF G A B".index(note[0])
            + {"b": -1, "#": 1, "": 0}[accidental])


def cents(stereo, key):
    """Locate the harmonic peaks of one steady side of a recorded change."""
    mono = stereo.mean(axis=1)
    spectrum = abs(np.fft.rfft(mono*np.hanning(len(mono)), RATE))
    candidates = np.arange(-75, 76)
    freq = 440 * 2**((key-69+candidates/100)/12)
    scores = sum(spectrum[np.rint(h*freq).astype(int)]**.6 for h in range(1, 13))
    return int(candidates[np.argmax(scores)])


def build(folder):
    bank, catalog = {}, {}
    for path in sorted(folder.glob("*.wav")):
        match = re.fullmatch(r"(C|Eb|Gb|A)([1-5])_([fp])_?([12])", path.stem)
        if match:
            note, octave, dynamic, rr = match.groups()
            style, root = "staccato", midi(note+octave)
            layer, take = int(dynamic == "f"), int(rr)-1
        else:
            match = re.fullmatch(
                r"(trem|Violas_trem|VlnEns_Trem|LLVln_ArcoVib|BKCtbss_SusVib)_"
                r"([A-G]#?[1-6])_(v[123]|p|f)(?:_(?:rr)?1)?", path.stem)
            if not match:
                continue
            prefix, note, dynamic = match.groups()
            style = "vibrato" if prefix.endswith("Vib") else "tremolo"
            root = midi(note, 4 if prefix.startswith("LLVln") else 3)
            layer, take = int(dynamic in ("v2", "v3", "f")), 0
        name = f"{style}_{root}_{layer}_{take}"
        if name in bank:
            raise ValueError(f"duplicate note {name}")
        short = style == "staccato"
        bank[name] = prepare(path, root, 1.2 if short else 4.2, bowed=not short)
        catalog[name] = dict(file=path.name, articulation=style, root=root, layer=layer, take=take)
    if len(bank) != 132:
        raise ValueError(f"Expected 132 source WAVs, found {len(bank)}")

    for source, changes in CHANGES.items():
        path = folder / f"{source}.mp3"
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(path), "-af", "highpass=f=65",
            "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-",
        ])
        audio = np.frombuffer(raw, "<f4").reshape(-1, 2)
        for ms, root, target in changes:
            center, half = round(ms*RATE/1000), round(.16*RATE)
            x = audio[center-half:center+half].copy()
            if len(x) != half*2 or not x.any():
                raise ValueError(f"Missing transition at {ms} ms")
            # Even out differences in level between the two sides of the change.
            rms = np.sqrt(np.mean(x.reshape(2, -1)**2, axis=1))
            x *= np.interp(np.linspace(-1, 1, len(x)), [-.5, .5], .1/rms)[:, None]
            x *= min(1, .94/np.abs(x).max())
            # Shift both sides equally to preserve the live pitch contour.
            offset = (cents(x[:3700], root) + cents(x[-3700:], target))/2
            name = f"legato_{root}_{target}_{source}"
            bank[name] = np.rint(x*32767).astype("<i2")
            catalog[name] = dict(file=path.name, articulation="legato", root=root,
                                 target=target, center_ms=ms, half_ms=160, cents=offset)
    np.savez_compressed(DEST/"string_techniques.npz", **bank)
    (DEST/"string_techniques.json").write_text(json.dumps(catalog, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
