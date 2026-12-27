"""Build the wind bank from the original files listed in wind_techniques.json.

Place the selected VSCO files, Freesound HQ previews (ID.mp3), and three
CBF isolated FT WAV/CSV pairs in one directory. Requires NumPy and ffmpeg.
"""
from collections import Counter
from pathlib import Path
import json
import re
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE, prepare
from build_orchestra import key, steady

PREFIXES = {"MOHorn": "horn", "Sum_SHTrumpet": "trumpet", "tenortbn": "trombone",
            "Tuba3": "tuba", "LDFlute": "flute", "DCClar": "clarinet",
            "Oboe": "oboe", "PSBassoon": "bassoon"}

# Measured boundaries in the HQ previews. Each interval is isolated separately.
CHANGES = {
    "355028": ("flute", [60, 62, 64, 65, 67, 69, 71, 72, 71, 69, 67, 65, 64, 62, 60],
               [1173, 1824, 2576, 2891, 3215, 3591, 4112, 5897, 6249, 6539, 6803, 7079, 7649, 8491]),
    "590175": ("flute", [70, 72, 74, 75, 77, 79, 81, 82, 81, 79, 77, 75, 74, 72, 70],
               [1530, 1706, 1837, 2012, 2170, 2297, 2428, 2582, 2712, 2843, 3019, 3168, 3333, 3560]),
    "357312": ("clarinet", [60, 62, 63, 65, 67, 68, 71, 72, 71, 68, 67, 65, 63, 62, 60],
               [812, 1324, 1839, 2333, 2873, 3346, 3830, 4376, 4806, 5324, 5824, 6343, 6867, 7373]),
    "357896": ("trumpet", [63, 65, 67, 68, 70, 72, 74, 75, 74, 72, 70, 68, 67, 65, 63],
               [1205, 1923, 2664, 3412, 4102, 4888, 5633, 6388, 7136, 7921, 8633, 9379, 10158, 10885]),
    "361687": ("horn", [74, 78], [1809]),
}
# Instrument, technique, ID, sounding MIDI key, tuning (cents), start/end ms.
LONG = [
    ("horn", "flutter_tonguing", "361393", 65, -10, 178, 2670),
    ("trumpet", "flutter_tonguing", "503154", 52, -33, 495, 4020),
    ("tuba", "flutter_tonguing", "501504", 40, 8, 0, 2050),
    ("bass_clarinet", "flutter_tonguing", "497520", 45, 10, 0, 1810),
    ("clarinet", "vibrato", "165832", 60, 20, 0, 2820),
    ("clarinet", "vibrato", "447728", 53, 50, 270, 3100),
    ("tuba", "vibrato", "501656", 28, -35, 1040, 4580),
]


def decode(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-af",
                                   "highpass=f=26", "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def normalize(x):
    # Reduce level differences between takes while keeping short tongue pulses.
    hop = RATE//10
    energy = np.array([np.mean(b**2) for b in np.array_split(x, max(1, len(x)//hop))])
    gain = .10/np.sqrt(np.maximum(energy, energy.max()*.015))
    y = x*np.interp(np.arange(len(x)), (np.arange(len(gain))+.5)*len(x)/len(gain), gain)[:, None]
    return np.rint(y*min(1, .94/abs(y).max())*32767).astype("<i2")


def tuning(x, root):
    spectrum = abs(np.fft.rfft(x.mean(axis=1)*np.hanning(len(x)), RATE))
    cents = np.arange(-85, 86)
    hz = 440*2**((root-69+cents/100)/12)
    strength = sum(spectrum[np.rint(k*hz).astype(int)]**.6
                   for k in range(1, min(12, int(15800/hz.max())+1)))
    return int(cents[strength.argmax()])


def build(folder):
    bank, catalog = {}, {}

    def add(path, x, voice, style, root, **details):
        name = f"{voice}_{style}_{root}_{path.stem}"
        if style == "legato":
            name += "_" + str(details["target"])
        if name in catalog:
            raise ValueError(name)
        catalog[name] = dict(file=path.name, voice=voice, articulation=style, root=root, **details)
        bank[name] = x

    for path in sorted(folder.glob("*.wav")):
        prefix = next((p for p in PREFIXES if path.name.startswith(p+"_")), None)
        if not prefix:
            continue
        voice = PREFIXES[prefix]
        m = re.search(r"_([A-G]#?\d)_v(\d)_(?:rr?)?(\d|Main)", path.stem)
        if not m:
            raise ValueError(f"Unexpected input file {path.name}")
        note, dynamic, rr = m.groups()
        root = key(note)
        short = "_stac" in path.name.lower() or "_rr" in path.name and voice == "bassoon"
        if short:
            style = "staccato"
        elif voice == "oboe":
            style = "sustain"
        elif voice == "flute" and "_susvib_" in path.name:
            continue
        else:
            style = "vibrato"
        x = prepare(path, root, .95 if short else 3.5, bowed=not short)
        if not short:
            x = steady(x)
        add(path, x, voice, style, root, layer=int(dynamic), take=1 if rr == "Main" else int(rr))

    for voice, style, source, root, offset, start, end in LONG:
        path = folder/f"{source}.mp3"
        x = decode(path)[start*32:end*32]
        add(path, normalize(x), voice, style, root, start_ms=start, end_ms=end, cents=offset)

    for player in ("1C", "2G", "3G"):
        path = folder/f"{player}_Iso_FT.wav"
        audio = decode(path)
        stamps = [round(float(row.split(",")[0])*RATE) for row in path.with_suffix(".csv").read_text().splitlines()]
        keys = ([67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 90, 91, 93] if player == "1C"
                else [74, 76, 78, 79, 81, 83, 84, 86, 88, 90, 91, 93])
        for root, start, end in zip(keys, stamps[::2], stamps[1::2]):
            x = audio[start:end]
            center = len(x)//2
            offset = tuning(x[center-4000:center+4000], root)
            add(path, normalize(x), "bamboo_flute", "flutter_tonguing", root,
                cents=offset, start_frame=start, end_frame=end)

    for source, (voice, notes, marks) in CHANGES.items():
        path = folder/f"{source}.mp3"
        audio = decode(path)
        half = 100 if source == "590175" else 140
        for root, target, ms in zip(notes, notes[1:], marks):
            x = audio[(ms-half)*32:(ms+half)*32]
            n = len(x)*3//8
            offset = (tuning(x[:n], root)+tuning(x[-n:], target))/2
            add(path, normalize(x), voice, "legato", root, target=target,
                cents=offset, center_ms=ms, half_ms=half)

    # The original oboe bank already contains the VSCO Vib performances.
    sources = json.loads((DEST/"sources.json").read_text(encoding="utf8"))
    for name, filename in sources.items():
        if name.startswith("oboe/"):
            entry = name.split("/")[1]
            root, layer, rr = map(int, entry.split("_"))
            catalog["oboe_vibrato_"+entry] = dict(voice="oboe", articulation="vibrato",
                root=root, layer=layer, take=rr, file=filename, bank="oboe", sample=entry)

    counts = Counter(m["articulation"] for m in catalog.values())
    if counts != dict(staccato=303, vibrato=90, sustain=18, legato=57, flutter_tonguing=44):
        raise ValueError(f"Check input files before replacing the bank: {counts}")
    np.savez_compressed(DEST/"wind_techniques.npz", **bank)
    (DEST/"wind_techniques.json").write_text(json.dumps(catalog, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
