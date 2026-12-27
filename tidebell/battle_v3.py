"""청동 파수꾼 v03 · 28 bars. A bell answers two falling semitones."""
import argparse
import json
from pathlib import Path

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from .compose import CUES, ROOT, Score, bars, call, line, listening_edit, move, one_shot, read
from .battle_v2 import excerpt, save_preview

# Bass pedal, inner motion, and the three notes struck by the low brass.
VOICING = {
    "d":   "D2 A2 D3 F3 A3",
    "nb":  "D2 Bb2 Eb3 G3 Bb3",
    "dg":  "D2 G2 D3 G3 Bb3",
    "da":  "D2 A2 C#3 E3 G3",
    "bd":  "Bb2 F3 D3 F3 A3",
    "g":   "G2 D3 D3 G3 Bb3",
    "h":   "E2 Bb2 D3 G3 Bb3",
    "bb7": "Bb2 F3 D3 F3 Ab3",
    "eb":  "Eb2 Bb2 Eb3 G3 Bb3",
    "s":   "A2 E3 D3 G3 Bb3",
    "a":   "A2 E3 C#3 G3 Bb3",
    "cs":  "C#2 G2 E3 G3 Bb3",
    "f":   "F2 C3 D3 F3 A3",
}

# One row per measure. The eight positions in the middle column are eighths.
# X = full blow, x = bass, o = answering bow, t = drum, . = leave it alone.
# Keep the tune independent of these attacks. Two falling semitones (Bb-A,
# Eb-D) identify the watchman. The village's bell is a separate, distant voice.
WATCH = [
    ("d",   "X.ox..xt", "- Bb4:1 A4:1.5 - A4"),
    ("nb",  "X..t.X..", "Eb5:1.5 D5:1 -:1 G4"),
    ("d",   "X.ox.X.o", "F4:1 E4 D4:1.5 -:1"),
    ("a",   "x.o.X..t", "-:1 E4:1 G4:1.5 E4"),
    ("d",   "X.ox..xt", "- Bb4:1 A4:1.5 D5:1"),
    ("dg",  "X..t.X.o", "G5:1.5 F5 Eb5:1 D5:1"),
    ("h",   "x.ox.X..", "Bb4:1 A4 G4:1 - Bb4:1"),
    ("a",   "X..X....", "A4:1.5 C#5:1.5 -:1"),
]
COUNTER = [
    ("g",   "X.o.xo.t", "D5:1.5 - G4 Bb4 D5:1"),
    ("eb",  "..X.ox.t", "C5 Bb4:1.5 - F5 Eb5:1"),
    ("f",   "X.o.xx.o", "A4:1 D5:1 F5:1.5 E5"),
    ("cs",  "X..t.X..", "G5:2 E5:1 -:1"),
    ("bd",  "X.ox..xo", "- D5 F5:1 Bb5:1.5 A5"),
    ("bb7", "x..X..X.", "Ab5:1.5 F5 D5:1 C5:1"),
    ("s",   "X..o.X.o", "Bb4:1 D5:1 E5:1.5 D5"),
    ("a",   "X.X.....", "C#5:2 -:2"),
]
STANDOFF = [
    ("d",   "X....x..", "-:4"),
    ("nb",  "...x....", "-:4"),
    ("h",   "X..tX.o.", "Bb4:1.5 A4 - G4:1 Bb4"),
    ("a",   "X..x....", "C#5:2.5 -:1.5"),
]
REPRISE = WATCH[:2] + [
    ("d",   "X.ox.X.o", "F4:1 E4 D4:1 A4 D5:1"),
    ("da",  "x.o.X..t", "C#5:1.5 E5 G5:1 E5:1"),
    ("dg",  "X.ox..xo", "Bb5:1.5 A5:1 - D5:1"),
    ("nb",  "X..t.X.o", "Eb5:1 D5 Bb4:1 G4:1 Bb4"),
    ("s",   "X.ox..X.", "A4:1 D5:1.5 E5 D5:1"),
    ("a",   "x..X..t.", "C#5:2 A4:1 -:1"),
]

# The fifth note belongs to the next measure. No doubling by the main tune.
BELL = call(1, 1.5, 1, 1.5, 2)
SIGNALS = {2: (.5, .50), 16: (0, .64), 22: (.5, .47)}
# A note changes under the long bow, or an exposed tremolo swells into a gap.
# (bar, offset, pitch, length, dynamic). Bars count from zero.
PRESSURE = [
    (0, .5, "D4", 3.4, 65), (1, 0, "Eb4", 2.45, 80),
    (2, 1, "A3", 2.9, 60), (3, 0, "Bb3", 3.9, 74),
    (4, 0, "D4", 3.8, 70), (5, 0, "Bb3", 3.7, 76),
    (6, .5, "D4", 3.45, 79), (7, 0, "C#4", 2.8, 84),
    (9, .5, "Bb3", 3.4, 66), (11, 0, "Bb3", 3.1, 82),
    (12, 0, "D4", 3.7, 65), (13, 0, "Ab4", 3.85, 77),
    (14, 0, "G4", 3.95, 84), (15, 0, "Bb4", 1.95, 88),
    (16, 0, "D3", 7.5, 66), (16, 1, "A4", 3.4, 55),
    (17, 0, "Bb4", 3.9, 83), (17, 1.5, "Eb5", 2.4, 76),
    (18, 0, "D4", 3.9, 74), (19, 0, "C#4", 3.2, 86),
    (20, 0, "A4", 3.4, 74), (21, 0, "Bb4", 2.5, 85),
    (22, 0, "D4", 3.6, 79), (23, 0, "E4", 3.8, 76),
    (24, 0, "G4", 3.95, 83), (25, 0, "G4", 3.45, 81),
    (26, 0, "Bb4", 3.95, 87), (27, 0, "G4", 2.8, 81),
]


def warning(s, i, notes):
    b = i*4
    # The horn shadows the first warning an octave down. High strings take
    # over the counterattack, with trumpet only at the crest of each phrase.
    if i < 8 or i >= 18:
        s.sing(b, notes, "horn", 94, .82, .19, -12, gate=.90, lead=.036, release=.16)
    s.sing(b, notes, "strings", 91 if i < 8 else 97, .73 if i < 8 else .89,
           -.22, gate=.96, lead=.043, release=.22)
    if i in (0, 1, 4, 5, 18, 19, 20, 21):
        s.sing(b, notes, "trombone", 91, .55, -.07, -12, gate=.79, lead=.02, release=.13)
    if i in (12, 13, 14, 15, 23, 24, 25, 26):
        for offset, pitch, size in line(notes):
            if size >= 1:
                s.note("trumpet", b+offset, pitch, .49, 91, .55, .16, late=-.02, release=.15)
    if i in SIGNALS:
        offset, level = SIGNALS[i]
        s.chime(b+offset, BELL, level, .21, shift=12)


def strike(s, at, bass, chord, heavy, level):
    length = .72 if heavy else .42
    s.drum(at, "kick", 107 if heavy else 87, .86*level, duration=.65)
    s.note("strings", at, bass, length, 105 if heavy else 88, .79*level, -.19,
           articulation="staccato", late=-.009)
    s.note("piano", at, bass, length, 105 if heavy else 86, .67*level, .11, release=.19)
    # The contrabass and timpani ranges diverge at the leading tone.
    low = move(bass, -12) if bass != "C#2" else bass
    s.note("finger_bass", at, low, length, 104 if heavy else 87, .83*level, release=.09)
    s.note("spiccato", at, move(bass, 12), .43, 98, .67*level, .26, late=-.014)
    if not heavy:
        return
    s.note("kick", at, 52, .82, None, .23)
    s.note("timpani", at, "C#3" if bass == "C#2" else bass, 1.08, 103, .69*level,
           -.2, release=.44)
    s.note("tuba", at, bass, .8, 95, .62*level, .06, late=-.019, release=.18)
    s.note("trombone", at, chord[0], .69, 102, .68*level, -.23, late=-.021, release=.16)
    s.note("horn", at, chord[2], .60, 90, .56*level, .29, late=-.037, release=.17)
    s.harmony(at, chord, .53, 89, .48*level, "spiccato", release=.12)


def footing(s, i, symbol, pattern):
    bass, partner, *chord = VOICING[symbol].split()
    b = i*4
    assert len(pattern) == 8
    for k, mark in enumerate(pattern):
        at = b+k/2
        if mark in "Xx":
            strike(s, at, bass, chord, mark == "X", 1.0 if k == 0 else .92)
        elif mark == "o":
            s.note("spiccato", at, partner, .41, 83, .76, -.19, release=.14)
            s.note("strings", at, chord[1], .36, 88, .61, .22, articulation="staccato")
        elif mark == "t":
            s.drum(at, "low_tom", 96, .79, -.13)
            s.note("piano", at, partner, .36, 84, .47, .21)
    # Each phrase has a different point of impact.
    if i in (0, 8, 12, 18, 20, 24):
        s.drum(b, "crash", 87 if i in (0, 20) else 72, .35, .29)
    if i in (1, 5, 7, 11, 13, 18, 21, 25, 27):
        pos = pattern.rindex("X")/2
        s.drum(b+pos, "flam", 102, .83, -.16, flam_ms=34)
    elif i not in (15, 16, 17, 19):
        s.drum(b+2, "snare", 95, .69, -.13)
    if i in (0, 2, 4, 6, 8, 10, 12, 20, 22, 24, 26):
        s.drum(b+1.5, "low_tom", 84, .54, .19)
        s.drum(b+3.5, "high_tom", 72, .44, -.21)
    if i in (3, 9, 14, 19, 23):
        s.drum(b+2, "roll_build", 87, .52, -.18, duration=1.45 if i == 19 else 1.92)
    if i in (5, 11, 13, 14, 21, 25, 26):
        # The bow bites on the off-beat as the long note above it fades.
        for k in (1, 4, 7):
            if pattern[k] == ".":
                s.note("strings", b+k/2, partner, .34, 95, .72, -.19, articulation="staccato")
                s.note("spiccato", b+k/2, chord[0], .35, 84, .59, .26)
    if i in (7, 15, 19, 27):
        s.drum(b+1.5 if i != 15 else b+1, "low_tom", 104, .76, -.25)
    if i in (7, 19, 27):
        s.note("bell", b+3.5, "A3", 1.75, None, .12, .32)
        s.drum(b+3.5, "closed_rimshot", 66, .17, .12)
    if i in (8, 10, 12, 14):
        s.drum(b+.5, "high_tom", 81, .56, -.24)
        s.drum(b+1, "low_tom", 92, .67, .11)


# A longer line under the gaps between blows. Avoid filling the measured
# rests in bars 8, 16 and 20, where the watchman raises the hammer.
UNDER = [
    "D3:2.5 Eb3:1 D3", "D3:2 Bb2:1 A2:1",
    "D3:3 F3:1", "E3:1.5 D3 C#3:1.5 A2",
    "D3:2.5 F3:1 E3", "D3:2 Bb2:1 G2:1",
    "G2:1.5 Bb2:1 D3:1.5", "C#3:2.5 -:1.5",
    "G2:2 D3:1.5 F3", "Eb3:1 Bb2:2 D3:1",
    "F3:2 A3:1.5 G3", "E3:1 C#3:2 -:1",
    "Bb2:2 F3:1.5 E3", "D3:1.5 F3:1 Ab3:1.5",
    "G3:2 D3:2", "C#3:2 -:2",
    "D2:3.5 -", "D2:2 Eb2:2",
    "E2:2 G2:1 Bb2:1", "A2:2.5 -:1.5",
    "D3:2.5 Eb3:1 D3", "D3:2 G3:1 F3:1",
    "D3:2 A2:1 F3:1", "E3:1.5 G3:1 C#3:1.5",
    "D3:2 G3:1 F3:1", "Eb3:1.5 D3 Bb2:1 G2:1",
    "A2:2 D3:1.5 Bb2", "C#3:1.5 A2:1.5 -:1",
]


def undertow(s, music):
    for i, notes in enumerate(bars(UNDER, 4)):
        b = i*4
        s.sing(b, notes, "strings", 83, .65, .12, gate=.975, lead=.038, release=.24)
        s.sing(b, notes, "bassoon", 85, .44, -.24, gate=.86, lead=.031, release=.15)
        if i in (16, 17):
            continue
        bass = VOICING[music[i][0]].split()[0]
        duration = {7: 2.6, 15: 1.75, 19: 2.75, 27: 3}.get(i, 3.86)
        s.note("strings", b, bass, duration, 81, .49, -.08, attack=.09, release=.18)
        s.note("pad", b, bass, duration, None, .068, .04)


def battle_v3():
    s = Score(112, 4, 28, 67, .24, 1.74, -2.9)
    music = WATCH + COUNTER + STANDOFF + REPRISE
    assert len(music) == len(UNDER) == 28
    bars([m[2] for m in music], 4)
    for i, (symbol, pattern, notes) in enumerate(music):
        warning(s, i, notes)
        footing(s, i, symbol, pattern)
    for i, pos, pitch, length, vel in PRESSURE:
        s.note("strings", i*4+pos, pitch, length, vel, .50, .32,
               articulation="tremolo", attack=.56, release=.12)
    undertow(s, music)
    return s.data


def entry_v3():
    # Three half-second beats cue the cut before the 112 BPM loop takes over.
    # Keep the 1.5 s hand-off and two-second tail of the existing game trigger.
    s = Score(120, 3, 1, 73, .32, 1.96, -4.6)
    s.drum(0, "crash", 95, .46, .31)
    s.drum(0, "low_tom", 101, .77, -.22)
    s.note("tidebell", 0, "Bb4", 2.6, 89, .69, .24)
    s.note("bell", 0, "Bb3", 3.6, None, .18, -.16)
    for at, pitch in ((0, "Bb2"), (1.5, "A2")):
        s.drum(at, "kick", 107, .89)
        s.note("kick", at, 52, .87, None, .17)
        s.note("timpani", at, pitch, 1.05, 101, .83, -.14)
        s.note("tuba", at, pitch, 1.03, 92, .63, .02)
        s.note("trombone", at, move(pitch, 12), .94, 101, .84, -.16)
        s.note("horn", at, move(pitch, 24), 1.02, 97, .64, .2)
    s.note("strings", 0, "D5", 2.48, 91, .77, -.25, articulation="tremolo", attack=.62)
    s.note("strings", .5, "G4", 2, 82, .72, .29, articulation="tremolo", attack=.47)
    s.note("strings", 1.5, "C#5", .97, 98, .69, -.21, release=.12)
    s.drum(1.5, "flam", 96, .78, .12, flam_ms=46)
    return one_shot(s, 3.5)


def score_and_audio(score, path):
    report = render(score, path)
    path.with_suffix(".json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
    print(path, report["seconds"], "s", report["peak_dbfs"], "dBFS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT,
                        help="Directory containing the previous Tidebell renders")
    root = parser.parse_args().out
    paths = [root / folder / "output" / (name + ".wav") for folder, name, _ in CUES]
    previous = paths[3].with_stem("04-battle-v02")
    paths[3] = new = paths[3].with_stem("04-battle-v03")
    paths[4] = sting = paths[4].with_stem("04-entry-v03")
    if not all(path.is_file() for path in [*paths[:3], previous, paths[5]]):
        parser.error("Run python3 -m tidebell.compose and python3 -m tidebell.battle_v2 first.")
    score_and_audio(battle_v3(), new)
    score_and_audio(entry_v3(), sting)

    # Fixed trims on these two excerpts, each measured after the fades.
    comparison = np.concatenate((excerpt(previous, 0, 12, -.8),
                                 excerpt(new, 0, 12, -.2)))
    save_preview(new.with_stem("04-compare-v03"), comparison)
    cut = np.concatenate([excerpt(paths[1], 16, 8, fade_out=.2),
                          np.zeros((round(1.5*RATE), 2)), excerpt(new, 0, 15, fade_out=.4)])
    cue = read(sting)
    cut[8*RATE:8*RATE+len(cue)] += cue
    save_preview(new.with_stem("04-field-to-battle-v03"), cut)
    listening_edit(paths, root / "output/00-tour-v03.wav", (15, 16, 16, 12))
    listening_edit(paths, root / "output/Tidebell-v03.wav", (60, 64, 64, 60))


if __name__ == "__main__":
    main()
