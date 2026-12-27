"""minamo: a 40-bar new-age piano piece that loops, A-flat major, 6/8 at 78 quarter notes a minute.

Written in C and transposed down a major third. Timing is in quarter notes, so a bar is
three beats (six eighths, felt as two dotted quarters at 52). It follows the new-age rules
in the research document:
- no drums: the left hand's broken chords are the pulse, and every note rings to the bar
  line as if the pedal were down;
- one chord for two bars, voiced with ninths and suspended fourths, the tonic held in the
  bass under I and IV;
- no verse and chorus: ten four-bar phrases of one tune, each changing one thing, while
  pad, harp and strings come in one at a time and leave again;
- a long reverb, no sudden loud chord, no key change.
Winds stay within the genre's palette: a flute joins the tune in phrase five and leads
the middle, a clarinet holds one inner note per chord, and a soft horn doubles the
drone at the peak. Trumpet, trombone and timpani are left out on purpose.
The flute is slurred (legato) and breathes every two bars; each breath ends on the
recorded stop of the note.
The tempo is fixed: phrase endings breathe through rests, not through slowing down.
Run from the repository root:
    python3 minamo.py output/minamo.wav output/minamo.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 78
KEY = -4
BAR = 3
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


# chord: left hand (six eighths), sustained strings, harp shimmer, drone, clarinet note
CHORDS = {
    "C": ("C2 G2 D3 E3 G3 D3", "G3 D4 E4", "G5 D6 E6", "C3 G3", "D4"),
    "F/C": ("C2 A2 F3 G3 A3 F3", "A3 C4 F4", "A5 C6 F6", "C3 F3", "C4"),
    "Gsus": ("G1 D2 A2 C3 D3 A2", "G3 C4 D4", "G5 C6 D6", "G2 D3", "C4"),
    "G": ("G1 D2 G2 B2 D3 G2", "G3 B3 D4", "G5 B5 D6", "G2 D3", "B3"),
    "Am": ("A1 E2 B2 C3 E3 B2", "A3 C4 E4", "A5 B5 E6", "A2 E3", "C4"),
    "F": ("F1 C2 G2 A2 C3 G2", "A3 C4 F4", "A5 C6 G6", "F2 C3", "C4"),
    "C/E": ("E2 G2 C3 D3 G3 D3", "G3 C4 E4", "G5 C6 E6", "E2 C3", "C4"),
}
CHORDS = {k: [[midi(p) for p in part.split()] for part in v] for k, v in CHORDS.items()}

# The tune: two four-bar phrases. Each starts after the downbeat and ends on a held note.
A1 = [
    [(1.5, 1, "E5"), (2.5, .5, "D5")],
    [(0, 2, "G4"), (2.5, .5, "A4")],
    [(0, 1.5, "C5"), (1.5, .5, "B4"), (2, .5, "A4"), (2.5, .5, "G4")],
    [(0, 3, "A4")],
]
A2 = [
    [(1.5, 1, "E5"), (2.5, .5, "D5")],
    [(0, 1.5, "G5"), (1.5, .5, "F5"), (2, .5, "E5"), (2.5, .5, "D5")],
    [(0, 2, "C5"), (2, .5, "B4"), (2.5, .5, "C5")],
    [(0, 3, "D5")],
]
# Each variation changes one bar.
A1_VAR = A1[:1] + [[(0, 1.5, "G4"), (1.5, 1, "C5"), (2.5, .5, "A4")]] + A1[2:]
A2_VAR = A2[:3] + [[(0, 2, "D5"), (2, 1, "G5")]]
A2_END = A2[:2] + [[(0, 2, "C5"), (2, .5, "B4"), (2.5, .5, "D5")], [(0, 3, "D5")]]
A1_LAST = A1[:2] + [[(0, 1.5, "C5"), (1.5, 1.5, "A4")], [(0, 3, "G4")]]
# The middle rises a third and moves the bass for the first time.
B1 = [
    [(0, 1.5, "E5"), (1.5, 1, "G5"), (2.5, .5, "A5")],
    [(0, 2, "G5"), (2, .5, "F5"), (2.5, .5, "E5")],
    [(0, 1.5, "C5"), (1.5, 1, "F5"), (2.5, .5, "A5")],
    [(0, 2.5, "G5"), (2.5, .5, "F5")],
]
B2 = [
    [(0, 1.5, "E5"), (1.5, 1, "G5"), (2.5, .5, "C6")],
    [(0, 2, "B5"), (2, .5, "A5"), (2.5, .5, "G5")],
    [(0, 1.5, "A5"), (1.5, 1, "G5"), (2.5, .5, "D5")],
    [(0, 3, "D5")],
]
I_IV = ["C", "C", "F/C", "F/C"]
I_V = ["C", "C", "Gsus", "G"]
# phrase: chords, tune, layers, melody velocity
# layers: p pad, h harp, s strings, b low strings, o piano octave, f flute, c clarinet, n horn
PHRASES = [
    (I_IV, None, "", 0),
    (I_IV, A1, "", 62),
    (I_V, A2, "p", 66),
    (I_IV, A1_VAR, "ph", 70),
    (I_V, A2_VAR, "phsf", 74),
    (["Am", "Am", "F", "F"], B1, "phsfc", 80),
    (["C/E", "C/E", "Gsus", "G"], B2, "phsbfcn", 86),
    (I_IV, A1, "phsbofcn", 84),
    (I_V, A2_END, "phsc", 72),
    (["C", "C", "F/C", "C"], A1_LAST, "p", 60),
]
ROLES = []


def compose(seed=5):
    rng = random.Random(seed)
    events = []
    ROLES.clear()

    def note(role, voice, beat, length, pitch, v, gain, pan=0, release=None, late=0, legato=False):
        e = dict(at=round(max(0, beat + late), 4), duration=round(length, 4), voice=voice, pitch=name(pitch + KEY), gain=gain, pan=pan)
        if legato:
            # notes that touch on one line are slurred: the next one starts without a new attack
            e["articulation"] = "legato"
        if voice not in ("pad", "sine", "triangle", "bell"):
            e["velocity"] = max(1, min(127, int(round(v + rng.uniform(-3, 3)))))
        if release is not None:
            e["release"] = release
        events.append(e)
        ROLES.append(role)

    for p, (chords, tune, layers, mv) in enumerate(PHRASES):
        soft = mv or 56
        for i in range(4):
            b = (p*4 + i)*BAR
            left, strings, shimmer, drone, (inner,) = CHORDS[chords[i]]
            second = i % 2 == 1
            # left hand: broken chord, every note held to the bar line
            order = (0, 1, 3, 4, 3, 2) if second else (0, 1, 2, 3, 4, 5)
            for j, idx in enumerate(order):
                v = soft - 14 + (8 if j == 0 else 0) - (3 if j in (2, 5) else 0)
                note("left hand", "piano", b + j*.5, BAR - j*.5 - .04, left[idx], v, .48, -.12, 1.4, rng.uniform(-.008, .01))
            if tune:
                for k, (at, length, pitch) in enumerate(tune[i]):
                    m = midi(pitch)
                    after = tune[i][k+1:k+2] or (tune[i+1][:1] if i < 3 else [])
                    hold = max(length, BAR - at - .04) if length >= 1.5 else length + .2
                    # the flute doubles the piano quietly in its first phrase, then leads
                    lead = "f" in layers and p >= 5
                    note("melody", "piano", b + at, hold, m, mv + (4 if length >= 1.5 else 0) - 16*lead, .95, .1, 1.6, .02)
                    if "f" in layers:
                        # held to the next note so the phrase is slurred, with a breath every two bars;
                        # the same note twice is tongued again. A note before a rest ends with the recorded stop.
                        if second and k == len(tune[i]) - 1:
                            sung = length - min(.4, max(.3, .3*length), .5*length)
                        else:
                            sung = length*(.88 if after and after[0][2] == pitch else 1)
                        note("flute", "flute", b + at, sung, m, mv - (6 if lead else 16), .78 if lead else .42, -.2, .45, .03, legato=True)
                    if "o" in layers:
                        note("melody octave", "piano", b + at, hold, m - 12, mv - 14, .7, .02, 1.6, .02)
            if "p" in layers and not second:
                for d in drone:
                    note("pad", "pad", b, 2*BAR, d, 0, .04, 0)
            if "s" in layers and not second:
                loud = 62 if "b" in layers else 52
                for k, s in enumerate(strings):
                    note("strings", "strings", b, 2*BAR - .1, s, loud, .26, (-.3, 0, .3)[k], .8)
                if "b" in layers:
                    note("strings low", "strings", b, 2*BAR - .1, max(left[0] + 12, 36 - KEY), 58, .28, .32, .8)
            if "c" in layers and not second:
                note("clarinet", "clarinet", b, 2*BAR - .15, inner, 54, .5, .22, .4)
            if "n" in layers and not second:
                note("horn", "horn", b, 2*BAR - .15, drone[1], 50, .45, -.3, .5)
            if "h" in layers and second:
                for j, s in enumerate(shimmer):
                    note("harp", "harp", b + 1.5 + j*.5, 1.5, s, 62 - 4*j, .7, -.38)

    return dict(kind="bgm", bpm=BPM, length=len(PHRASES)*4*BAR, seed=seed, room=.36, reverb_seconds=4.5, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/minamo.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("takes") and not k.endswith("adaptations")} | {"events": len(score["events"])}))
