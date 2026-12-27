"""Build orchestral percussion from local CC0 recordings listed in CREDITS.txt.

Run python3 tools/build_orchestral_percussion.py <folder> with ffmpeg installed.
Keep the WAV basenames and save the Freesound HQ previews as 24809.mp3 and
428611.mp3. Times below refer to the source recordings, before trimming.
"""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

TIMP, BASS, CYM = "timpani", "concert_bass_drum", "orchestral_cymbal"
# Drum, dynamic, approximate fundamental (Hz), end of alternating strokes (s).
ROLLS = [
    (1, 3, 91.4, 19.35), (1, 5, 93.7, 13.42),
    (2, 3, 127.8, 17.03), (2, 5, 127.6, 17.71),
    (3, 3, 141.6, 16.41), (3, 5, 142.5, 11.29),
    (4, 3, 165.9, 10.65), (4, 5, 169.6, 12.34),
    (5, 3, 197.8, 12.02), (5, 4, 194.5, 10.72),
]


def read(path, voice):
    cutoff = {TIMP: 38, BASS: 22, CYM: 110}[voice]
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", f"highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(data, "<f4").reshape(-1, 2).copy()


def build(folder):
    paths = {p.name: p for p in folder.rglob("*") if p.is_file()}
    manifest = {}
    banks = defaultdict(dict)

    def add(voice, style, stem, dynamic=1, *, start=None, stop=10, hz=None,
            peak=None, end=None, release=None):
        file = stem if stem.endswith(".mp3") else stem+".wav"
        x = read(paths[file], voice)
        if start is None:
            # Leave a few milliseconds before the transient, including soft attacks.
            level = abs(x).max(axis=1)
            first = max(0, int(np.argmax(level > .027*level.max())) - RATE//250)
        else:
            first = round(start*RATE)
        x = x[first:round(stop*RATE)]
        bank = "timpani_techniques" if voice == TIMP else voice
        prefix = f"{voice}_{style}_{dynamic}"
        rr = sum(m["group"] == prefix for m in manifest.values())
        name = f"{prefix}_{rr}"
        meta = dict(voice=voice, articulation=style, dynamic=dynamic, group=prefix,
                    bank=bank, file=file, offset=first, frames=len(x))
        if hz:
            meta["hz"] = hz
        if peak:
            # Find the strongest stereo 50 ms around the chosen final accent.
            # Several rolls have a second, earlier peak of similar loudness.
            anchor = round(peak*RATE)-first
            lo, hi, width = anchor-RATE//5, anchor+RATE//5, RATE//20
            power = np.cumsum(np.r_[0., np.mean(x[lo:hi]**2, axis=1)], dtype=float)
            meta["peak"] = lo+int(np.argmax(power[width:]-power[:-width]))+width//2
        if end:
            meta["end"] = round(end*RATE)-first
        if release:
            meta["release_file"] = release+".wav"
            ring = read(paths[meta["release_file"]], voice)[:7*RATE]
            meta["release_frames"] = len(ring)
            meta["end"] = len(x)
        # Reference the loudest 80 ms. Keep the original relative level of a
        # matched release. Independent normalization would accent the note-off.
        width = RATE*8//100
        frames = x[:len(x)//width*width].reshape(-1, width*2)
        rms = np.sqrt(np.mean(frames**2, axis=1).max())
        maximum = max(abs(x).max(), abs(ring).max() if release else 0)
        gain = min(.93/maximum, (.087 if voice == CYM else .145)/rms)
        for key, audio in [(name, x)] + ([(name+"_rel", ring)] if release else []):
            fade = min(len(audio)//5, RATE//3)
            audio[-fade:] *= np.linspace(1, 0, fade)[:, None]
            banks[bank][key] = np.rint(audio*(32767*gain)).astype("<i2")
        manifest[name] = meta

    # Reference the existing tuned hit bank without copying its audio.
    sources = json.loads((DEST/"sources.json").read_text(encoding="utf8"))
    with np.load(DEST/"timpani.npz") as hits:
        for key in sorted(hits.files):
            midi, layer, rr = map(int, key.split("_"))
            group = f"timpani_hit_{midi}_{layer}"
            manifest[f"{group}_{rr}"] = dict(
                voice=TIMP, articulation="hit", dynamic=84 if layer else 1,
                group=group, bank=TIMP, sample=key, file=sources["timpani/"+key],
                frames=len(hits[key]), hz=440*2**((midi-69)/12))
    for drum, mark, hz, end in ROLLS:
        add(TIMP, "roll", f"Timpani{drum}_Roll_v{mark}_rr1_Sum", 1 if mark == 3 else 84,
            start=0, hz=hz, end=end, stop=end+2.2)
    # Omit the isolated opening accent before the quiet part of the roll.
    add(TIMP, "crescendo", "428611.mp3", start=2.32, stop=10.7, hz=113.5, peak=6.82)
    # Low G, high C. These are excerpts of modified hits, not pedal movements.
    for start, hz in [(41.11, 98), (54.65, 98), (48.555, 131), (59.348, 131)]:
        add(TIMP, "damped", "24809.mp3", start=start, stop=start+.81, hz=hz)
    for start in (25.375, 31.455):
        add(TIMP, "glissando", "24809.mp3", start=start, stop=start+1.42, hz=130)

    for level, marks in [(1, "pp1 pp2"), (48, "mp1 mp2"), (74, "mf1 mf2"), (98, "f"), (114, "ff")]:
        for mark in marks.split():
            add(BASS, "hit", "bassdrum_hit_"+mark, level, stop=7)
    for level, mark in [(1, "pp"), (55, "mp"), (94, "fff")]:
        for take in (1, 2):
            add(BASS, "muted", f"bdrum_muted_{mark}_rr{take}", level, stop=2.2)
    add(BASS, "side_hit", "bdrum_special_sidehit")
    for take in (7, 10):
        add(BASS, "rub", f"bassdrum_rub{take}")
    for style, prefix, loud in [("roll", "bassdrum_roll_", "ff"), ("fast_roll", "bassdrum_roll_fast_", "f")]:
        for level, mark in zip((1, 48, 74, 100), ("pp", "mp", "mf", loud)):
            stem = prefix+mark
            add(BASS, style, stem, level, start=0, stop=5.5, release=stem+"_rel")
    for mark, peak in [("short", 6.65), ("med", 13.38)]:
        add(BASS, "crescendo", "bassdrum_cresc_"+mark, start=0, stop=peak+8, peak=peak)

    for level, marks in [(1, "pp1 pp2"), (48, "mp1 mp2"), (74, "mf1 mf2"), (100, "ff2 ff3")]:
        for mark in marks.split():
            add(CYM, "clash", "cymbal_crash1_"+mark, level, stop=12)
    for take in (1, 2):
        add(CYM, "short_clash", f"cymbal_crash1_short{take}", stop=1.4)
        add(CYM, "scrape", f"susCymb{take}_scrape_{take}")
    for take in (7, 13):
        add(CYM, "bowed", f"susCymb1_bow_{take}")
    for style, prefix, marks, levels in [
            ("suspended", "", "pp1 mp1 f1 fff1", (1, 48, 83, 110)),
            ("stick", "stick_", "pp1 mp1 f1", (1, 55, 94)),
            ("bell", "bell_", "pp1 mf1 fff1", (1, 55, 94))]:
        for level, mark in zip(levels, marks.split()):
            add(CYM, style, "susCymb1_hit_"+prefix+mark, level, stop=12)
    for level, mark in [(1, "mp1"), (76, "f1"), (105, "ff2")]:
        stem = "susCymb1_roll_"+mark
        add(CYM, "roll", stem+"_nloop", level, start=0, stop=6, release=stem+"_rel")
    for drum, mark, peak in [(1, "1.5s", 1.23), (1, "2s", 1.78), (2, "2.5s2", 2.16),
                             (1, "4s", 3.81), (1, "7.5s", 7.19)]:
        add(CYM, "crescendo", f"susCymb{drum}_cresc_{mark}", start=0, peak=peak, stop=peak+10)

    for bank, recordings in banks.items():
        np.savez_compressed(DEST/f"{bank}.npz", **recordings)
        print(bank, len(recordings))
    (DEST/"orchestral_percussion.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
