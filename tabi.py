"""tabi: a 32-bar orchestral field theme that loops, D Mixolydian, 126 BPM, 4/4.

Written in C and transposed up a tone. Timing is in quarter notes. It follows the
game-orchestra rules in the research document:
- one seamless loop (the engine folds the tail into the start), form A A' B A'';
- Mixolydian colour: I-bVII-I, and bVI-bVII-I instead of V-I at every cadence;
- a low string ostinato in eighths (accents 3+3+2) under a melody of long notes;
- the ostinato stops for a lyrical middle in the subdominant, then returns;
- repeats change the octave and the layers, not the tune.
Orchestration:
- A   horn and cellos carry the theme over the ostinato, pizzicato bass and harp;
- A'  violins and flute an octave higher, horns hold the harmony, soft timpani;
- B   a solo oboe over quiet strings and harp, a clarinet inner line, bassoon on the bass;
- A'' full brass only here: trumpet with the violins, horn with the cellos, trombones
      on the chords, tuba on the bass, timpani on every half bar.
Run from the repository root:
    python3 tabi.py output/tabi.wav output/tabi.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 126
KEY = 2
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


# chord: bass, ostinato (low, high), sustained strings, harp tones, mallet tones
CHORDS = {
    "C": ("C2", "C3 G3", "G3 C4 E4", "C3 G3 C4 E4 G4", "E4 G4 C5"),
    "Bb": ("Bb1", "Bb2 F3", "F3 Bb3 D4", "Bb2 F3 Bb3 D4 F4", "D4 F4 Bb4"),
    "F": ("F2", "F2 C3", "A3 C4 F4", "F2 C3 F3 A3 C4", "F4 A4 C5"),
    "C/E": ("E2", "E3 G3", "G3 C4 E4", "E3 G3 C4 E4 G4", "E4 G4 C5"),
    "Ab": ("Ab2", "Ab2 Eb3", "Eb3 Ab3 C4", "Ab2 Eb3 Ab3 C4 Eb4", "Eb4 Ab4 C5"),
    "Bb^": ("Bb2", "Bb2 F3", "F3 Bb3 D4", "Bb2 F3 Bb3 D4 F4", "D4 F4 Bb4"),
    "Am7": ("A2", "A2 E3", "G3 C4 E4", "A2 E3 G3 C4 E4", "E4 G4 C5"),
    "F/A": ("A2", "A2 F3", "F3 C4 F4", "A2 F3 A3 C4 F4", "F4 A4 C5"),
    "Gm7": ("G2", "G2 D3", "F3 Bb3 D4", "G2 D3 F3 Bb3 D4", "D4 F4 Bb4"),
}
CHORDS = {k: [[midi(p) for p in part.split()] for part in v] for k, v in CHORDS.items()}

TIMPANI = {"C": "C3", "Bb": "Bb2", "F": "F2", "C/E": "C3", "Ab": "Ab2", "Bb^": "Bb2"}

A_CHORDS = [["C"], ["C"], ["Bb"], ["C"], ["F"], ["C/E"], ["Ab", "Bb^"], ["C"]]
B_CHORDS = [["F"], ["Am7"], ["Bb"], ["F/A"], ["Gm7"], ["F/A"], ["Bb"], ["Bb^"]]
# The last statement stretches the cadence so that the tonic arrives on the loop point.
A3_CHORDS = [["C"], ["C"], ["Bb"], ["C"], ["F"], ["C/E"], ["Ab"], ["Bb^"]]

# Theme: dotted quarters and long notes; B-flat is the Mixolydian seventh.
THEME = [
    [(0, 1.5, "G4"), (1.5, .5, "C5"), (2, .5, "D5"), (2.5, .5, "E5"), (3, 1, "G5")],
    [(0, 2, "G5"), (2, .5, "F5"), (2.5, .5, "E5"), (3, 1, "D5")],
    [(0, 1.5, "F5"), (1.5, .5, "D5"), (2, 1, "Bb4"), (3, .5, "C5"), (3.5, .5, "D5")],
    [(0, 2.5, "E5"), (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, 1.5, "F5"), (1.5, .5, "A5"), (2, 1.5, "C6"), (3.5, .5, "A5")],
    [(0, 1.5, "G5"), (1.5, .5, "E5"), (2, 1, "C5"), (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, 1, "Eb5"), (1, .5, "C5"), (1.5, .5, "Eb5"), (2, 1, "F5"), (3, .5, "D5"), (3.5, .5, "F5")],
    [(0, 3, "G5"), (3.5, .5, "G4")],
]
THEME_END = [
    [(0, 1.5, "Eb5"), (1.5, .5, "C5"), (2, 2, "Ab5")],
    [(0, 1.5, "F5"), (1.5, .5, "D5"), (2, 1.5, "Bb5"), (3.5, .5, "G4")],
]
# Middle: a singing line in F (the B-flat is now the fourth), mostly by step.
MIDDLE = [
    [(0, 1.5, "A4"), (1.5, .5, "C5"), (2, 2, "F5")],
    [(0, 1, "E5"), (1, 1, "C5"), (2, 1.5, "A4"), (3.5, .5, "C5")],
    [(0, 1.5, "D5"), (1.5, .5, "F5"), (2, 2, "Bb5")],
    [(0, 1, "A5"), (1, 1, "F5"), (2, 2, "C5")],
    [(0, 1.5, "Bb4"), (1.5, .5, "D5"), (2, 1.5, "G5"), (3.5, .5, "F5")],
    [(0, 1.5, "A5"), (1.5, .5, "G5"), (2, 2, "F5")],
    [(0, 1.5, "D5"), (1.5, .5, "F5"), (2, 1, "Bb5"), (3, 1, "A5")],
    [(0, 2, "Bb5"), (2, 1, "C6"), (3, 1, "D6")],
]
SECTIONS = [("a1", A_CHORDS, THEME), ("a2", A_CHORDS, THEME), ("b", B_CHORDS, MIDDLE),
            ("a3", A3_CHORDS, THEME[:6] + THEME_END)]
# B: the clarinet holds one inner note a bar.
INNER = ["A4", "G4", "F4", "A4", "G4", "A4", "F4", "F4"]
ROLES = []


def compose(seed=11):
    rng = random.Random(seed)
    events = []
    ROLES.clear()

    def vel(v):
        return max(1, min(127, int(round(v + rng.uniform(-3, 3)))))

    def note(role, voice, beat, length, pitch, v, gain, pan=0, release=None, late=0):
        e = dict(at=round(max(0, beat + late), 4), duration=round(length, 4), voice=voice, pitch=name(pitch + KEY),
                 velocity=vel(v), gain=gain, pan=pan)
        if release is not None:
            e["release"] = release
        events.append(e)
        ROLES.append(role)

    def hit(piece, beat, v, gain, pan=0):
        if piece == "snare":
            source = dict(voice="drums", piece=piece, duration=.5)
        elif piece == "concert_bass_drum":
            source = dict(voice=piece, duration=1, release=1.65)
        else:
            source = dict(voice=piece, articulation="clash")
        events.append(dict(at=round(beat, 4), velocity=vel(v), gain=gain, pan=pan, **source))
        ROLES.append("perc:" + piece)

    def roll(beat, beats, pitch, loud, gain=.62):
        events.append(dict(voice="timpani", articulation="crescendo", pitch=name(pitch + KEY),
                           at=beat, duration=beats, velocity=vel(loud), gain=gain, pan=-.1))
        ROLES.append("timpani")

    for s, (sec, chords, melody) in enumerate(SECTIONS):
        for i in range(8):
            b = (s*8 + i)*4
            final = i == 7
            halves = chords[i] if len(chords[i]) == 2 else chords[i]*2
            for at, length, pitch in melody[i]:
                m = midi(pitch)
                on, held = b + at, length*.95
                if sec == "a1":
                    note("melody horn", "horn", on, held, m - 12, 84, .62, -.15)
                    note("melody low strings", "strings", on, held, m - 12, 76, .4, .14, .5)
                elif sec == "a2":
                    note("melody violins", "strings", on, held, m, 90, .66, -.26, .5)
                    note("melody flute", "flute", on, held, m, 84, .4, -.1)
                elif sec == "b":
                    swell = 14*(i == 7)
                    note("melody oboe", "oboe", on, held, m, 76 + swell, .6, .06)
                    if i >= 6:
                        note("melody flute", "flute", on, held, m, 70 + swell, .34, -.1)
                else:
                    note("melody violins", "strings", on, held, m, 100, .66, -.26, .5)
                    note("melody trumpet", "trumpet", on, held, m, 92, .5, .16)
                    note("melody flute", "flute", on, held, m, 96, .3, -.1)
                    note("melody horn", "horn", on, held, m - 12, 98, .5, -.15)
                    note("melody low strings", "strings", on, held, m - 12, 96, .44, .14, .5)
            if sec == "b":
                note("clarinet", "clarinet", b, 3.9, midi(INNER[i]) - 12, 62 + 10*final, .34, -.04)
            for h, chord in enumerate(halves):
                (root,), ost, pad, harp, mallet = CHORDS[chord]
                hb = b + h*2
                change = h == 0 or len(chords[i]) == 2
                if sec != "b":
                    # ostinato: eighths on the root with the fifth marking a 3+3+2 grouping
                    for j in range(4):
                        k = h*4 + j
                        strong = k in (0, 3, 6)
                        loud = 12 if sec == "a3" else 0
                        note("ostinato", "spiccato", hb + j*.5, .4, ost[1] if k in (2, 5, 7) else ost[0],
                             (92 if strong else 66) + loud, .45, .3, late=rng.uniform(-.006, .006))
                    note("bass pizz", "pizzicato", hb, .9, root, 92 if h == 0 else 76, .62, .34)
                    if sec == "a3":
                        note("bass arco", "strings", hb, 1.96, root + (12 if root < 36 else 0), 80, .34, .34, .4)
                        note("tuba", "tuba", hb, 1.9, root, 86, .4, .4)
                        for k, p in enumerate(pad):
                            note("trombones", "trombone", hb, 1.9, p, 84, .2, .3 - .06*k)
                    if sec == "a2" and change:
                        # two horns hold the outer notes of the chord
                        for p in (pad[0], pad[2]):
                            note("horns", "horn", hb, 3.9 if len(chords[i]) == 1 else 1.9, p, 62, .26, -.15)
                else:
                    low = root + 12 if root < 41 else root
                    note("bass arco", "strings", hb, 1.96, low, 58, .36, .34, .5)
                    note("bassoon", "bassoon", hb, 1.9, low, 60, .3, .12)
                    # harp: the chord opens upward and folds back in eighths
                    for j, idx in enumerate((0, 1, 2, 3) if h == 0 else (4, 3, 2, 1)):
                        note("harp", "harp", hb + j*.5, 1.5, harp[idx], 74 - 6*(j % 2) + (10 if final else 0), .3, -.4)
                if sec in ("a2", "b"):
                    for p in pad:
                        note("pad", "strings", hb, 1.96, p, 56 if sec == "b" else 64, .26, .05, .5)
                if sec != "b" and change:
                    # harp: one rolled chord per harmony
                    for j, p in enumerate(harp):
                        note("harp", "harp", hb + j*.045, 2.5, p, 80 - 3*j, .36, -.4)
                if sec == "a2":
                    for at, idx in ((1, 0), (1.5, 1)) if h == 0 else ((.5, 2), (1, 1)):
                        note("mallet", "marimba", hb + at, .4, mallet[idx], 72, .44, .38)
                # timpani: the bar line in A', every half bar in A''
                if sec == "a3" and not (final and h == 1):
                    note("timpani", "timpani", hb, 1.8, midi(TIMPANI[chord]), 104 if h == 0 else 88, .6, -.1)
                elif sec == "a2" and h == 0:
                    note("timpani", "timpani", hb, 1.8, midi(TIMPANI[chord]), 70, .7, -.1)
            if sec in ("a2", "a3"):
                full = sec == "a3"
                if full:
                    hit("concert_bass_drum", b, 92, .8)
                for at, v in ((1, 54), (2.5, 40), (2.75, 42), (3, 58), (3.5, 46)):
                    hit("snare", b + at, v + (18 if full else 0), .5 if full else .4, .08)
                if full and i == 0:
                    hit("orchestral_cymbal", b, 100, .34, -.2)
                if full and final:
                    roll(b + 2, 2, midi(TIMPANI["Bb^"]), 112)
            if sec == "b" and final:
                roll(b + 2, 2, midi(TIMPANI["Bb^"]), 104)
                for j in range(4):
                    hit("snare", b + 3 + j*.25, 50 + 12*j, .45, .08)

    return dict(kind="bgm", bpm=BPM, length=128, seed=seed, room=.3, reverb_seconds=2.4, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/tabi.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("takes") and k != "adaptations"} | {"events": len(score["events"])}))
