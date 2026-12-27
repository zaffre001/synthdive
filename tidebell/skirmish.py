"""한 발 먼저 · A standalone encounter on the causeway. All times in quarter notes."""
import argparse
from pathlib import Path

import numpy as np

from synthdive.audio import RATE
from .compose import ROOT, Score, bars, call, move, read
from .battle_v2 import excerpt, save_preview
from .battle_v3 import score_and_audio

# The feint, a pair of short Ds with a hole after them. The reply lands
# on the other side of the beat. No pickup or sting is needed for a rematch.
FEINT = [
    "D5 D5 - A4:1 C5 D5:1",
    "F5:1 E5 D5:1 - B4 D5",
    "C5 C5 - G4:1 A4 C5:1",
    "E5:1 D5 C#5:1 - A4 C#5",
    "D5 D5 - A4:1 D5 F5:1",
    "A5:1 G5 F5:1 - D5 C5",
    "Bb4:1 D5 F5:1 E5 D5 Bb4",
    "C#5:1 A4:1 -:2",
]
TURN = [
    "- G4 Bb4:1 D5:1 F5 E5",
    "D5:1.5 C5 - G4 C5 E5",
    "A4:1 C5 F5:1 E5 C5:1",
    "D5:1 A4:1 - F4 A4 C5",
    "D5:1.5 C5 Bb4:1 D5:1",
    "G5:1 F5 E5:1 D5 B4:1",
    "A4 D5 - E5:1 D5 C#5 D5",
    "E5:1 C#5 A4 -:2",
]
# The bell comes into focus over a thinner version of the same bass groove.
BRIDGE = [
    "-:3 F4 A4", "D5:1 C5 B4:1 - G4 B4",
    "A4:1 F4:1 - D4 F4 A4", "C5:1 B4 A4:1 -:1.5",
    "-:3 G4 Bb4", "D5:1 E5 F5:1 - C5 A4",
    "G4 Bb4 D5:1 - A4 D5 E5", "C#5:1.5 A4 -:2",
]
RETURN = FEINT[:4] + [
    "D5 D5 - F5:1 A5 G5:1",
    "F5:1.5 E5 D5:1 A4 C5",
    "Bb4 D5 F5:1 E5:1 D5 Bb4",
    "C#5:1 E5 C#5 A4 -:1.5",
]
# Root, moving bass note and three notes for the dry chord strokes.
SHAPES = {
    "d":  "D2 A2 A3 C4 F4",
    "gd": "D2 G2 B3 D4 G4",
    "c":  "C2 G2 G3 C4 E4",
    "a":  "A2 E3 G3 C#4 E4",
    "b":  "Bb2 F3 A3 D4 F4",
    "g":  "G2 D3 B3 D4 F4",
    "gm": "G2 D3 Bb3 D4 F4",
    "f":  "F2 C3 A3 C4 F4",
    "bf": "F2 Bb2 Bb3 D4 F4",
    "e":  "E2 Bb2 G3 Bb3 D4",
    "ca": "A2 E3 G3 C4 E4",
}
CHANGES = ("d gd c a d b gm a "
           "gm c f d b g e a "
           "d gd bf ca gm d e a "
           "d gd c a d b gm a").split()

# The village bell keeps its own phrase, separate from the feint.
SIGNAL = call(.5, 1, .5, 1, 1)
ANSWERS = {
    0: "-:2.5 F4 A4 C5", 1: "-:2 G4:1 F4 D4",
    2: "-:2.5 E4 G4 C5", 3: "-:2 E4:1 G4 A4",
    5: "-:2.5 F4 D4 Bb3", 7: "-:2 E4 G4 A4 C#5",
    9: "-:2 G4 E4 C4:1", 11: "-:2 D4:1 E4 F4",
    15: "-:2 E4 C#4 A3:1",
    17: "-:2.5 D4 G4 B4", 19: "-:2.5 E4 G4 A4",
    21: "-:2.5 A4 G4 F4", 23: "-:2 A4 C#5 E5 A4",
    24: "-:2.5 F4 A4 C5", 25: "-:2 G4:1 F4 D4",
    26: "-:2.5 E4 G4 C5", 27: "-:2 E4:1 G4 A4",
    29: "-:2.5 D4 F4 A4", 31: "-:2.5 A3 E4 C#4",
}


def trade(s, i, tune):
    b = 4*i
    if i < 8 or i >= 24:
        s.sing(b, tune, "strings", 91, .82, -.18, gate=.91, lead=.03, release=.16)
        s.sing(b, tune, "spiccato", 85, .5, -.26, gate=.62, lead=.013, release=.09)
        if i % 8 in (0, 2, 4):
            s.sing(b, tune, "trumpet", 86, .48, .12, gate=.67, lead=.016, release=.12)
        elif i >= 24:
            s.sing(b, tune, "clarinet", 81, .54, .14, -12, gate=.81, lead=.04)
    elif i < 16:
        s.sing(b, tune, "oboe", 86, .62, -.12, gate=.90, lead=.031, release=.16)
        s.sing(b, tune, "strings", 88, .68, .18, -12, gate=.9, lead=.032, release=.19)
        if i >= 12:
            s.sing(b, tune, "strings", 88, .53, -.19, gate=.9, lead=.034, release=.2)
    else:
        s.sing(b, tune, "clarinet", 90, .89, -.12, gate=.88, lead=.038, release=.14)
        s.sing(b, tune, "marimba", 78, .5, -.22, gate=.81, lead=.003)
        if i >= 20:
            s.sing(b, tune, "strings", 88, .61, .14, -12, gate=.88, lead=.036, release=.16)
    if i in ANSWERS:
        answer = ANSWERS[i]
        if i < 8 or i >= 24:
            s.sing(b, answer, "clarinet", 85, .72, .26, gate=.75, lead=.037, release=.16)
        else:
            s.sing(b, answer, "spiccato", 94, .73, .26, gate=.74, lead=.014, release=.1)
        s.sing(b, answer, "piano", 81, .47, .21, gate=.69, lead=.004, release=.19)
    if i in (7, 16, 20, 27):
        # On the A chord, the D is a suspension. The C sharp points back home.
        s.chime(b, SIGNAL, .52 if i in (16, 20) else .39, .22, shift=12)


# Position, degree in SHAPES, duration. A steady heel under a mobile upper line.
STEPS = [
    [(0, 0,.72), (1.5, 0,.42), (2, 1,.78), (3.5, 0,.41)],
    [(0, 0,1.2), (1.5, 1,.45), (2.5, 0,.73), (3.5, 1,.39)],
    [(0, 0,.82), (1, 1,.38), (1.5, 0,.69), (3, 1,.70)],
    [(0, 0,.7), (1.5, 1,.88), (2.5, 0,.42), (3, 1,.5)],
]


def footing(s, i, shape):
    b = i*4
    root, pivot, *chord = SHAPES[shape].split()
    bridge = 16 <= i < 22
    tail = i % 8 == 7
    steps = STEPS[(i + i//8) % 4]
    if bridge:
        steps = STEPS[i % 2][:3]
    if tail:
        steps = [(0, 0,.73), (1, 1,.45), (1.5, 0,.44), (2.5, 0,.43)]
    for off, degree, length in steps:
        at = b+off
        p = pivot if degree else root
        electric = move(p, -12) if p != "C2" else p
        s.note("finger_bass", at, electric, length, 93 if degree else 102, .84, release=.082)
        s.note("spiccato", at, p, .44, 96, .82, -.19, release=.12, late=-.013)
        if not bridge and not degree:
            s.note("strings", at, p, .51, 92, .62, .14, articulation="staccato")
        if not degree or off == 2:
            s.drum(at, "kick", 104 if off == 0 else 92, .91, duration=.52)
    # Short thumb-and-finger guitar strokes, doubled by cello and piano in turn.
    chops = (1, 3) if bridge else (0, 1.5, 3.5) if i%2 else (0, 1.5, 3)
    if tail:
        chops = (.5, 1.5)
    for j, off in enumerate(chops):
        for k, p in enumerate(chord):
            s.note("acoustic_guitar", b+off+.014*k, p, .31, 84-k*3, .48, .28, release=.095)
            if bridge:
                continue
            if j == 0 and i%2:
                s.note("strings", b+off, p, 1.41, 74, .32, -.22, release=.18)
            elif j == 1 or i%2:
                s.note("piano", b+off, p, .25, 81, .41, -.16, release=.14)
            else:
                s.note("spiccato", b+off, p, .29, 80, .49, -.22, release=.13, late=-.013)
    if i in (6, 10, 12, 14, 22, 28, 30):
        s.harmony(b, chord[:2], 2.8, 69, .25, release=.22)
    if i in (6, 14, 22, 30):
        s.drum(b+3, "open_close_hat", 85, .32, .28, duration=.58)
    for off in (1, 3):
        if tail and off == 3:
            break
        s.drum(b+off, "rimshot" if bridge else "snare", 86 if bridge else 94,
               .57 if bridge else .69, -.11)
    for j in range(4 if tail else 8):
        if (bridge and j%2 == 0) or (not bridge and j in (2, 6)):
            continue
        s.drum(b+j/2, "open_hat" if j == 7 and i%4 == 2 else "closed_hat",
               72 if j%2 else 55, .24, .35)
    if i == 31:
        s.drum(b+2, "flam", 95, .59, .07, flam_ms=30)
        s.drum(b+3, "low_tom", 94, .67, -.08)
        s.drum(b+3.5, "kick", 84, .75, duration=.47)
    elif tail:
        for k, drum in enumerate(("snare", "high_tom", "low_tom")):
            s.drum(b+2.5+k/2, drum, 76+6*k, .53, -.24+.2*k)
    elif i % 4 == 3:
        s.drum(b+3.5, "low_tom", 81, .61, -.17)
    elif i % 2 == 0:
        s.drum(b+2.5, "snare_ghost", 65, .42, -.1)


def counterstep(s, i, shape):
    # Lean on D for the first pair of measures, then let the bass move.
    b = i*4
    root, pivot, *_ = SHAPES[shape].split()
    tail = i % 8 == 7
    end = 2 if tail else 4
    if not 16 <= i < 20:
        s.note("strings", b, root, end-.24, 79, .52, -.02, release=.22)
    else:
        s.note("strings", b, root, end-.28, 72, .47, -.04,
               articulation="tremolo", attack=.22, release=.19)
    # An answer on the lower strings falls across the backbeat.
    shadow = move(root, 12)
    if i%2 == 0:
        pattern = [(0, root), (.5, shadow), (1.5, root), (2, pivot), (3, shadow)]
    else:
        pattern = [(0, root), (1, pivot), (1.5, shadow), (2.5, root), (3, pivot)]
    for beat, p in pattern:
        if beat >= end:
            break
        accent = beat in (0, 1.5, 2.5)
        s.note("piano", b+beat, p, .42, 94 if accent else 79, .58, -.21, release=.14)
        if p != root:
            s.note("spiccato", b+beat, p, .37, 86, .69, .12, late=-.01, release=.11)
        if accent:
            s.note("strings", b+beat, shadow, .43, 91, .7, .19, articulation="staccato")
    if i in (0, 2, 4, 8, 12, 14, 20, 24, 26, 28, 30):
        s.note("strings", b+.5, pivot, .36, 90, .68, -.22, articulation="staccato")
        s.drum(b+.5, "kick", 79, .57, duration=.47)
    if i % 4 == 0:
        s.drum(b, "low_tom", 91, .67, -.18)
    if i % 4 == 2 or 16 <= i < 22:
        s.drum(b+1.5, "low_tom", 85, .66, -.17)
        s.drum(b+3.5, "high_tom", 72, .47, .14)
    if i % 4 == 3 and not tail:
        s.drum(b+2.5, "high_tom", 77, .6, .17)
    if i in (0, 8, 24):
        s.drum(b, "crash", 76, .25, .24)


def skirmish():
    s = Score(128, 4, 32, 89, .18, 1.23, -2.6)
    music = bars(FEINT + TURN + BRIDGE + RETURN, 4)
    bars(ANSWERS.values(), 4)
    for i, (tune, shape) in enumerate(zip(music, CHANGES, strict=True)):
        trade(s, i, tune)
        footing(s, i, shape)
        counterstep(s, i, shape)
    return s.data


def listening_edits(root, normal, boss, suffix=""):
    """Sequence the five scenes. Only the concert edits use fades and the ending."""
    village = root / "village/output/01-village.wav"
    field = root / "field/output/02-field.wav"
    dungeon = root / "dungeon/output/03-dungeon.wav"
    entry = read(root / "battle/output/04-entry-v03.wav")
    coda = read(root / "output/coda.wav")
    for name, lengths in (("00-tour-five", (15, 16, 15, 16, 12)),
                          ("Tidebell-five", (60, 64, 60, 64, 60))):
        lead = [excerpt(path, 0, seconds, fade_out=.21) for path, seconds in
                zip((village, field, normal, dungeon), lengths[:4], strict=True)]
        last = np.concatenate((np.zeros((round(1.5*RATE), 2)),
                               excerpt(boss, 0, lengths[4], fade_out=.04), coda))
        last[:len(entry)] += entry
        save_preview(root / "output" / (name + suffix + ".wav"), np.concatenate([*lead, last]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT,
                        help="Base directory of the Tidebell v03 renders")
    root = parser.parse_args().out
    normal = root / "skirmish/output/05-skirmish.wav"
    score_and_audio(skirmish(), normal)
    boss = root / "battle/output/04-battle-v03.wav"
    field = root / "field/output/02-field.wav"
    previous = [boss, field, root / "village/output/01-village.wav",
                root / "dungeon/output/03-dungeon.wav", root / "output/coda.wav",
                root / "battle/output/04-entry-v03.wav"]
    if not all(path.is_file() for path in previous):
        print("For scene previews and listening edits, render the earlier Tidebell cues first.")
        return
    # Same twelve seconds of play time at -17 LUFS, without the optional boss sting.
    save_preview(normal.with_stem("05-skirmish-and-boss"), np.concatenate([
        excerpt(normal, 0, 12, .1), excerpt(boss, 0, 12, -.2)]))
    # Resume the interrupted field phrase on the next bar after one exchange.
    save_preview(normal.with_stem("05-field-to-skirmish"), np.concatenate([
        excerpt(field, 16, 8, fade_out=.09), excerpt(normal, 0, 15, fade_out=.1),
        excerpt(field, 24, 8, fade_out=.42)]))
    listening_edits(root, normal, boss)


if __name__ == "__main__":
    main()
