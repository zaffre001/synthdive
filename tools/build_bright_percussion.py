"""Build CC0 timbales, cowbells, claves, glockenspiels and wind chimes.

Pass a folder of original VSCO/VCSL WAVs and Freesound HQ previews named
<sound ID>.mp3. See banks/CREDITS.txt for the exact sources. Requires FFmpeg.
"""
from collections import Counter
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE


def read(path, cutoff):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", f"highpass=f={cutoff},highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def fundamental(x, midi):
    # Some low bars have a louder, inharmonic upper partial than the fundamental.
    # Search just around the expected *sounding* pitch, after the mallet attack.
    y = x[RATE//25:RATE].mean(axis=1)
    center = 440*2**((midi-69)/12)
    spec = abs(np.fft.rfft(y*np.hanning(len(y)), n=8*RATE))
    low, high = round(8*center*.975), round(8*center*1.025)
    index = low + int(np.argmax(spec[low:high]))
    if spec[index] < spec.max()*.04:
        raise ValueError(f"No clear fundamental for MIDI {midi}")
    return index/8


def build(folder):
    paths = {p.name: p for p in folder.rglob("*") if p.is_file()}
    bank, manifest, counts = {}, {}, Counter()

    def add(voice, style, file, level=1, *, author=None, start=None, stop=None, midi=None,
            sweep=None, target=.105):
        cutoff = {"timbales": 65, "cowbell": 175, "claves": 700,
                  "glockenspiel": 340, "wind_chimes": 150}[voice]
        if author:
            file = f"{file}.mp3"
        x = read(paths[file], cutoff)
        if start is None:
            amp = abs(x).max(axis=1)
            first = max(0, int(np.argmax(amp > amp.max()*.025))-RATE//250)
        else:
            first = round(start*RATE)
        x = x[first:round(stop*RATE) if stop else None].copy()
        prefix = f"{voice}_{style}_{midi or 0}_{level}"
        name = f"{prefix}_{counts[prefix]}"
        counts[prefix] += 1
        meta = dict(bank="bright_percussion", voice=voice, articulation=style, dynamic=level,
                    file=file, offset=first, frames=len(x), license="CC0-1.0")
        if author:
            meta.update(author=author, source=f"https://freesound.org/people/{author}/sounds/{Path(file).stem}/")
        else:
            meta["library"] = "VSCO 2 CE" if "_Sum" in file or file.startswith("glock_fx_") else "VCSL"
        if midi:
            meta.update(midi=midi, hz=fundamental(x, midi))
        if sweep:
            # Place the last attack just before the transition to the unaltered tail.
            meta["sweep_end"] = round(sweep*RATE)-first
            if not 0 < meta["sweep_end"] < len(x):
                raise ValueError(f"Bad sweep end for {name}")
        width = RATE//25
        rms = np.sqrt(np.mean(x[:len(x)//width*width].reshape(-1, width*2)**2, axis=1).max())
        gain = min(.92/abs(x).max(), target/rms)
        fade = min(len(x)//5, RATE//2)
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        bank[name] = np.rint(x*(32767*gain)).astype("<i2")
        manifest[name] = meta

    for style, sound in [("high", 533095), ("low", 533094), ("high_rimshot", 533089)]:
        add("timbales", style, sound, author="Sassaby")
    # Unlabelled strokes from a reel of 50 individual takes, grouped by ear
    # and resonance. The ruff and double are complete performed gestures.
    for style, starts, length in [
            ("high_short", (17.317, 18.224, 20.774, 26.429), .58),
            ("low_short", (28.060, 29.688, 31.455), .84),
            ("accent", (58.032, 59.752, 62.110, 64.203), 1.08),
            ("ruff", (14.503,), 1.26), ("double", (56.267,), 1.34)]:
        for start in starts:
            add("timbales", style, 41196, author="hello_flowers", start=start, stop=start+length)

    for mark, level in enumerate((1, 44, 76, 104), 1):
        for rr in (1, 2):
            add("cowbell", "hit", f"Cowbell1_Hit_v{mark}_rr{rr}_Sum.wav", level)
    for bell, kind, style in [(1, "Normal", "open"), (1, "Muted", "muted"), (2, "Normal", "low_open"),
                              (2, "Muted", "low_muted"), (2, "Double", "double")]:
        for mark, level in enumerate((1, 84), 2):
            add("cowbell", style, f"Cowbell{bell}_{kind}_v{mark}_rr1_Mid.wav", level)
    add("cowbell", "drumstick", 75339, author="Neotone")
    add("cowbell", "blastick", 432202, author="curesforbrokenhearts")
    for start in (1.006, 1.789, 2.549, 3.282, 4.029, 4.754, 5.494, 6.234, 6.993):
        add("cowbell", "stopped", 219628, author="andrescompovigo", start=start, stop=start+.59)

    for mark, level in enumerate((1, 58, 94), 1):
        for rr in (1, 2):
            add("claves", "hit", f"Claves1_Hit_v{mark}_rr{rr}_Sum.wav", level)
        add("claves", "bright", f"Claves2_Hit_v{mark}_rr1_Mid.wav", level)
    for start in (15.119, 15.875, 16.744, 17.527, 18.591, 19.657):
        add("claves", "side", 791105, author="Sadiquecat", start=start, stop=start+.35)
    add("claves", "low", 90016, author="MarleneAyni")
    add("claves", "high", 90017, author="MarleneAyni")
    add("claves", "bounce", 186992, author="LloydEvans09")

    for dynamic, level in [("soft", 1), ("medium", 58), ("loud", 96)]:
        for note, midi in [("G4", 79), ("C5", 84), ("G5", 91), ("C6", 96), ("G6", 103), ("C7", 108)]:
            if dynamic == "loud" and note == "G6":
                note, midi = "G#6", 104
            take = {"C5": 2, "C7": 3}.get(note, 1) if dynamic == "soft" else 1
            add("glockenspiel", "hit", f"glock_{dynamic}_{note}_{take:02}.wav", level,
                midi=midi, target=.069)
    # The vintage toy instrument sounds three octaves above the file labels.
    for sound, midi in enumerate((94, 93, 95, 85, 97, 84, 96, 87, 99, 86,
                                  98, 88, 100, 90, 102, 89, 101, 92, 91, 103), 693338):
        add("glockenspiel", "plastic_mallet", sound, author="hollandm", midi=midi, target=.063)
    for style, source, edits in [
            ("fast_glissando_up", "up_chromatic_fast", [(1, .53)]),
            ("fast_glissando_up", "up_chromatic_med", [(1, .58)]),
            ("fast_glissando_down", "down_chromatic_fast", [(1, .59), (2, .72), (3, .47), (4, .68)]),
            ("glissando_up", "up_chromatic_slow", [(1, .92)]),
            ("glissando_down", "down_chromatic_slow", [(2, 1.12), (3, .98)]),
            ("slow_glissando_up", "up_chromatic_slow", [(3, 1.86)]),
            ("slow_glissando_down", "down_chromatic_slow", [(1, 1.66)]),
            ("pentatonic_up", "up_pentatonic_med", [(2, .84)]),
            ("pentatonic_down", "down_pentatonic_med", [(1, .78), (2, .78), (3, .55)])]:
        for take, end in edits:
            file = f"glock_fx_{source}_{take:02}.wav"
            add("glockenspiel", style, file, start=0, sweep=end, stop=5.8, target=.066)

    for style, src, end in [("up", "asc1", 2.4), ("down", "desc1", 3.65),
                            ("fast_up", "fastAsc1", .94), ("slow_up", "slowAsc1", 5.55),
                            ("slow_down", "slowDesc1", 4.95), ("random", "random", None)]:
        add("wind_chimes", style, f"windchimes_{src}.wav", sweep=end, target=.058)
    for style, sound, end in [("long_up", 874687, 3.96), ("long_down", 874688, 4.09),
                              ("aluminum", 874683, None)]:
        add("wind_chimes", style, sound, author="loganzsound", sweep=end, target=.063)

    np.savez_compressed(DEST/"bright_percussion.npz", **bank)
    (DEST/"bright_percussion.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")
    print(Counter(m["voice"] for m in manifest.values()))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
