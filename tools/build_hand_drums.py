"""Build conga, bongo and cajon from isolated performances using FFmpeg.

Pass a folder containing the VCSL and VSCO WAVs and Freesound HQ previews
saved as <id>.mp3. See synthdive/banks/CREDITS.txt for sources and licenses.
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
        "ffmpeg", "-v", "error", "-i", str(path), "-af", f"highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def build(folder):
    paths = {p.name: p for p in folder.rglob("*") if p.is_file()}
    bank, manifest, counts = {}, {}, Counter()

    def add(voice, style, file, level=1, *, author=None, start=None, stop=None,
            end=None, hits=None, title=None, target=.115):
        cutoff = {"conga": 42, "bongo": 95, "cajon": 35}[voice]
        x = read(paths[file], cutoff)
        if start is None:
            amp = abs(x).max(axis=1)
            first = max(0, int(np.argmax(amp > amp.max()*.04))-RATE//250)
        else:
            first = round(start*RATE)
        x = x[first:round(stop*RATE) if stop else None].copy()
        prefix = f"{voice}_{style}_{level}"
        name = f"{prefix}_{counts[prefix]}"
        counts[prefix] += 1
        meta = dict(voice=voice, articulation=style, dynamic=level, bank="hand_drums",
                    file=file, offset=first, frames=len(x), license="CC0-1.0")
        if author:
            source = f"https://freesound.org/people/{author}/sounds/{Path(file).stem}/"
            meta.update(author=author, source=source)
            if author == "ramjac":
                meta.update(license="CC-BY-4.0", title=title)
                meta["attribution"] = (
                    f"{title} by ramjac (2006), {source} — CC BY 4.0 "
                    "(https://creativecommons.org/licenses/by/4.0/). "
                    "Excerpted, filtered, resampled, faded and level adjusted by SynthDive.")
        else:
            meta["library"] = "VSCO 2 CE" if "-Tap1_" in file else "VCSL"
        if end:
            meta["end"] = round(end*RATE)-first
        if hits:
            # Slice points slightly precede each impact. Keep one gain for the
            # complete recording so that the soft strokes retain their dynamics.
            meta["onsets"] = [round(t*RATE)-first for t in hits]
        width = RATE//25
        rms = np.sqrt(np.mean(x[:len(x)//width*width].reshape(-1, width*2)**2, axis=1).max())
        gain = min(.93/abs(x).max(), target/rms)
        fade = min(RATE//8, len(x)//5)
        if "-Tap1_" in file:
            # These very quiet takes expose room hiss after the tap.
            fade = min(len(x), round(.13*RATE))
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        bank[name] = np.rint(x*(gain*32767)).astype("<i2")
        manifest[name] = meta

    for drum, prefix in [("Conga", ""), ("Quinto", "quinto_"), ("Tumba", "tumba_")]:
        normal = (1, 43, 73, 103) if drum == "Tumba" else (1, 58, 94)
        muted = (1, 58, 94) if drum == "Tumba" else (1, 80)
        for rr in (1, 2):
            for mark, level in enumerate(normal, 1):
                add("conga", prefix+"open", f"{drum}_HitN_v{mark}_rr{rr}_Sum.wav", level)
            for mark, level in enumerate(muted, 2 if drum == "Tumba" else 1):
                hit = "HitFM1" if drum == "Quinto" else "HitFM"
                add("conga", prefix+"muted", f"{drum}_{hit}_v{mark}_rr{rr}_Sum.wav", level)
            add("conga", prefix+"tap", f"{drum}-Tap1_v1_rr{rr}_Sum.wav", stop=.26, target=.043)
    for style, sound in [("slap", 512065), ("quinto_slap", 512066), ("quinto_slap", 512068),
                         ("low_slap", 512073), ("low_open", 512080), ("low_lifted", 512076)]:
        add("conga", style, f"{sound}.mp3", author="Sassaby")
    # Explicit opt-in techniques. Keep the exact title and source for render credits.
    for style, sound, title in [("heel", 21333, "QuintoHeel1L"), ("heel", 21334, "QuintoHeel1R"),
                                ("tip", 21381, "QuintoTip1L"), ("tip", 21382, "QuintoTip1R"),
                                ("flam", 21352, "QuintoOFLam")]:
        add("conga", style, f"{sound}.mp3", author="ramjac", title=title+".aif",
            target=.12 if style == "flam" else .073, stop=.84 if style == "flam" else .48)

    for drum, key, mute, ends in [("high", "H", 1, (2.635, 1.872)), ("low", "L", 2, (2.09, 1.636))]:
        for style, src in [("open", "Hit1"), ("muted", f"HitMuted{mute}")]:
            for mark, level in enumerate((1, 58, 94), 1):
                for rr in (1, 2):
                    add("bongo", f"{drum}_{style}", f"Bongo{key}_{src}_v{mark}_rr{rr}_Mid.wav", level)
        for mark, end in enumerate(ends, 2):
            add("bongo", drum+"_roll", f"Bongo{key}_Roll_v{mark}_rr1_Mid.wav",
                1 if mark == 2 else 88, start=0, end=end)

    # The player describes open and closed slaps together. Select ringing and
    # short strokes by ear and decay time, leaving out background voices.
    for style, starts, length in [("open_slap", (9.309, 15.075), .56),
                                  ("closed_slap", (17.643, 21.076), .26)]:
        for start in starts:
            add("bongo", style, "620245.mp3", author="KJose", start=start, stop=start+length)
    for style, sound, cuts, stop in [
            ("manoteo", 620242, (.047, .717), 1.15),
            ("manoteo", 620242, (2.665, 3.379), 3.84),
            ("manoteo", 620242, (4.073, 4.640), 5.12),
            ("low_finger_roll", 620243, (.041, .283, .530, .775), 1.12),
            ("high_finger_roll", 620244, (4.980, 5.269, 5.516, 5.756), 6.13),
            ("high_finger_roll", 620244, (7.620, 7.850, 8.073, 8.287), 8.44)]:
        add("bongo", style, f"{sound}.mp3", author="KJose", hits=cuts, start=cuts[0], stop=stop)

    # VCSL numbers the three sounds without specifying a striking position.
    for contact, style, marks in [(1, "tone", ("mp", "f", "fff")), (2, "short_bass", ("pp", "mp", "f")),
                                  (3, "bass", ("p", "mp", "f"))]:
        for mark, level in zip(marks, (1, 58, 94)):
            for rr in (1, 2):
                add("cajon", style, f"Cajon_hit{contact}_{mark}_rr{rr}.wav", level)
    for sound, style in enumerate(("thump", "thud", "snare", "rimshot"), 197312):
        add("cajon", style, f"{sound}.mp3", author="segaface")
    for sound, style in [(517522, "slap"), (517523, "kick")]:
        add("cajon", style, f"{sound}.mp3", author="bikesnbassboi")

    np.savez_compressed(DEST/"hand_drums.npz", **bank)
    (DEST/"hand_drums.json").write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf8")
    print(Counter(m["voice"] for m in manifest.values()))
    print(Counter(m["license"] for m in manifest.values()))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
