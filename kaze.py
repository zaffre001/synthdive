"""kaze: a 40-bar mid-tempo pop track in B-flat major, 104 BPM. Timing is in quarter notes.

Written in C major and transposed down a tone. It avoids the two things that made the
previous track (hare) sound like an old school song with a chopped beat:
- the melody is the full major scale, moves by step through the fourth and seventh, and
  starts notes on off sixteenths that are held across the next beat;
- nothing plays a root/octave bounce or off-beat stabs: bass, keys and pad hold their
  notes, the guitar lets its arpeggio ring, and every section keeps the same backbeat.
Chords are sevenths. In the chorus they arrive an eighth note early and are tied over.
Sections: intro 4, A-melo 8, B-melo 4, chorus 8, quiet chorus 4, last chorus 8, outro 4.
Run from the repository root:
    python3 kaze.py output/kaze.wav output/kaze.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 104
KEY = -2
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


CHORDS = {
    "Cmaj7": ("C2", "E3 G3 B3 D4"), "E7": ("E2", "G#3 B3 D4 E4"), "Am7": ("A2", "G3 C4 E4"),
    "Gm7": ("G2", "F3 Bb3 D4"), "C7": ("C2", "E3 Bb3 D4"), "Fmaj7": ("F2", "A3 C4 E4"),
    "Em7": ("E2", "G3 B3 D4"), "A7": ("A2", "G3 C#4 E4"), "Dm7": ("D2", "F3 A3 C4 E4"),
    "G7sus4": ("G2", "F3 C4 D4"), "G7": ("G2", "F3 B3 D4"), "G": ("G2", "G3 B3 D4"),
    # Verse: the bass walks down the scale under the chords.
    "Cadd9": ("C3", "G3 C4 D4 E4"), "G/B": ("B2", "G3 B3 D4"), "C/G": ("G2", "G3 C4 E4"), "C/E": ("E2", "G3 C4 E4"),
}
CHORDS = {k: (midi(r), [midi(p) for p in v.split()]) for k, (r, v) in CHORDS.items()}

A_CHORDS = [["Cadd9"], ["G/B"], ["Am7"], ["C/G"], ["Fmaj7"], ["C/E"], ["Dm7"], ["G7sus4", "G7"]]
B_CHORDS = [["Dm7"], ["Em7"], ["Fmaj7"], ["G7sus4"]]
CHORUS_CHORDS = [["Fmaj7"], ["G"], ["Em7"], ["Am7"], ["Dm7"], ["G7"], ["Cmaj7"], ["Cmaj7", "C7"]]
OUTRO_CHORDS = [["Fmaj7"], ["G7sus4"], ["Cmaj7"], ["Cmaj7"]]

# A-melo: four to five notes a bar; most phrases start after the downbeat and their
# longest note begins on an off sixteenth or off eighth and is held over the beat.
A_MELO = [
    [(.5, .5, "E4"), (1, .75, "G4"), (1.75, 1.75, "C5"), (3.5, .5, "B4")],
    [(0, .75, "D5"), (.75, .75, "B4"), (1.5, 2, "G4"), (3.5, .5, "A4")],
    [(0, 1.5, "C5"), (2, .5, "B4"), (2.5, .75, "A4"), (3.25, .75, "G4")],
    [(.5, .5, "E4"), (1, .75, "G4"), (1.75, .75, "C5"), (2.5, 1, "E5"), (3.5, .5, "D5")],
    [(0, 1.25, "C5"), (1.5, .5, "A4"), (2, .75, "E5"), (2.75, 1.25, "C5")],
    [(.5, .5, "G4"), (1, .5, "C5"), (1.5, .75, "E5"), (2.25, .75, "D5"), (3, .5, "C5"), (3.5, .5, "B4")],
    [(0, 1.25, "A4"), (1.5, .5, "C5"), (2, .75, "D5"), (2.75, 1.25, "F4")],
    [(.5, .5, "G4"), (1, .75, "A4"), (1.75, 1.25, "C5"), (3, 1, "B4")],
]
# B-melo: one figure climbs a step per bar with the bass.
B_MELO = [
    [(0, .5, "F4"), (.5, .5, "A4"), (1, .75, "D5"), (1.75, .75, "C5"), (2.5, .5, "A4"), (3, 1, "C5")],
    [(0, .5, "G4"), (.5, .5, "B4"), (1, .75, "E5"), (1.75, .75, "D5"), (2.5, .5, "B4"), (3, 1, "D5")],
    [(0, .5, "A4"), (.5, .5, "C5"), (1, .75, "F5"), (1.75, .75, "E5"), (2.5, .5, "C5"), (3, .5, "E5"), (3.5, .5, "F5")],
    [(0, 2.25, "G5"), (2.5, .5, "E5"), (3, .5, "F5"), (3.5, .5, "G5")],
]
# Chorus: a stepwise hook in a 3+3+2 sixteenth grouping, higher and denser than the verse.
CHORUS = [
    [(0, .5, "E5"), (.5, .25, "F5"), (.75, .75, "G5"), (1.5, .5, "C5"), (2, .5, "E5"), (2.5, .25, "G5"),
     (2.75, .75, "C6"), (3.5, .5, "B5")],
    [(0, .5, "D5"), (.5, .25, "E5"), (.75, .75, "F5"), (1.5, .5, "D5"), (2, .5, "G5"), (2.5, .25, "A5"),
     (2.75, .75, "B5"), (3.5, .5, "G5")],
    [(0, .5, "G5"), (.5, .25, "A5"), (.75, .75, "G5"), (1.5, .5, "E5"), (2, .75, "D5"), (2.75, .75, "E5"), (3.5, .5, "C5")],
    [(0, 1.25, "C5"), (1.5, .5, "D5"), (2, .5, "E5"), (2.5, .25, "G5"), (2.75, 1.25, "E5")],
    [(0, .5, "F5"), (.5, .25, "E5"), (.75, .75, "D5"), (1.5, .5, "F5"), (2, .5, "A5"), (2.5, .25, "G5"),
     (2.75, .75, "F5"), (3.5, .5, "D5")],
    # ti on the dominant, then do arrives with the early tonic chord and is held over the bar line
    [(0, .5, "D5"), (.5, .25, "E5"), (.75, .75, "F5"), (1.5, .5, "G5"), (2, .5, "A5"), (2.5, .25, "G5"),
     (2.75, .75, "B5"), (3.5, 1.25, "C6")],
    [(.75, .75, "G5"), (1.5, .5, "E5"), (2, .75, "D5"), (2.75, 1.25, "C5")],
    [(.5, .5, "E5"), (1, .75, "G5"), (1.75, .75, "Bb5"), (2.5, .5, "A5"), (3, .5, "G5"), (3.5, .5, "E5")],
]
OUTRO = [CHORUS[0],
         [(0, .5, "D5"), (.5, .25, "E5"), (.75, .75, "F5"), (1.5, .5, "D5"), (2, 2, "C5")],
         [(0, .75, "B4"), (.75, .75, "D5"), (1.5, 2.5, "E5")], []]
GUIDE = ["A4", "G4", "G4", "A4", "A4", "G4", "G4", "G4"]

FORM = [
    ("intro", CHORUS_CHORDS[:4], CHORUS[:4]),
    ("a", A_CHORDS, A_MELO),
    ("b", B_CHORDS, B_MELO),
    ("chorus", CHORUS_CHORDS, CHORUS),
    ("quiet", CHORUS_CHORDS[:4], CHORUS[:4]),
    ("last", CHORUS_CHORDS, CHORUS),
    ("outro", OUTRO_CHORDS, OUTRO),
]


def compose(seed=0):
    rng = random.Random(seed)
    events = []
    bars = [(sec, chords[i], lead[i], i, len(chords)) for sec, chords, lead in FORM for i in range(len(chords))]
    total = 4*len(bars)

    def add(voice, beat, gain, pan=0, late=0, **kw):
        at = (beat + late + rng.uniform(0, .006)) % total
        events.append(dict(voice=voice, at=round(at, 4), gain=gain, pan=pan, **kw))

    def vel(v, spread=4):
        return max(1, min(127, round(v) + rng.randint(-spread, spread)))

    def hit(piece, beat, v, gain, pan=0, late=0):
        add("drums", beat, gain, pan, late, piece=piece, velocity=vel(v))

    def bass(beat, pitch, length, v, gain=1.0):
        add("finger_bass", beat, gain, pitch=name(pitch), duration=length, velocity=vel(v))

    def keys(beat, tones, length, v, gain=.55, roll=0):
        for j, t in enumerate(tones):
            add("piano", beat + j*roll, gain, .25, pitch=name(t), duration=length, velocity=vel(v - 2*j))

    def guitar(beat, pitch, length, v, gain=.38, drive=.15):
        add("electric_guitar", beat, gain, -.35, pitch=name(pitch), duration=length, velocity=vel(v, 3), drive=drive)

    def voicing(chord):
        root, tones = CHORDS[chord]
        return root + KEY, [t + KEY for t in tones]

    def fifth(low):
        return low + 7 if low + 7 <= 48 else low - 5

    for index, (sec, chords, lead, i, count) in enumerate(bars):
        b = 4*index
        full = sec in ("chorus", "last")
        final = i == count - 1
        spans = [(j*4/len(chords), 4/len(chords), *voicing(c)) for j, c in enumerate(chords)]
        two = len(spans) == 2
        low, tones = spans[0][2], spans[0][3]
        nxt = bars[(index + 1) % len(bars)]
        push = nxt[0] in ("chorus", "last")  # the next chord lands on the last eighth and is tied over
        next_low, next_tones = voicing(nxt[1][0])
        approach = next_low + (-1 if next_low > spans[-1][2] else 1) if next_low != spans[-1][2] else next_low
        ring = sec == "outro" and i >= 2

        # Lead: a sustained voice carries the line; the pluck only marks the attack.
        for at, length, pitch in lead:
            m = midi(pitch) + KEY
            if sec in ("intro", "outro"):
                add("electric_guitar", b + at, .6, .25, pitch=name(m - 12), duration=max(.3, length),
                    velocity=vel(92, 3), drive=.25, release=.6 if ring else .28)
                add("bell", b + at, .08, .05, pitch=name(m), duration=max(.5, length))
                continue
            soft = sec == "quiet"
            add("triangle", b + at, .14 if soft else .17, .05, pitch=name(m), duration=length*.98, attack=.012)
            add("pluck", b + at, .22 if soft else .28, -.05, pitch=name(m), duration=max(.4, length))

        # Bass: held notes that move with the kick.
        if sec == "quiet" or ring or (sec == "intro" and i < 2):
            for start, span, root, _ in spans:
                bass(b + start, root, span*.95 - (.5 if push and start + span == 4 else 0), 70, .9)
        elif full:
            if two:
                line = [(.75, .7, low), (1.5, .45, low), (2, 1.4, spans[1][2])]
            else:
                line = [(.75, .7, low), (1.5, .95, fifth(low)), (2.5, .95, low)]
            for at, length, pitch in line:
                bass(b + at, pitch, length, 86)
        else:
            if two:
                line = [(0, 1.4, low), (1.5, .45, low), (2, 1.4, spans[1][2])]
            else:
                line = [(0, 1.4, low), (1.5, .95, low), (2.5, .95, fifth(low))]
            for at, length, pitch in line:
                bass(b + at, pitch, length, 80 if sec != "b" else 78 + 4*i)
        if push:
            bass(b + 3.5, next_low, 1.2, 92)
        elif not (sec == "quiet" or ring or (sec == "intro" and i < 2)):
            bass(b + 3.5, approach, .45, 76)

        # Keys: the same held comping pattern in every section, never short stabs.
        if sec in ("intro", "quiet") or ring:
            for start, span, _, t in spans:
                keys(b + start, t, span*.95 - (.5 if push and start + span == 4 else 0), 62 if i < 3 else 54, .8, roll=.025)
        else:
            if two:
                comp = [(0, 1.45, tones), (1.5, .45, tones), (2, 1.45, spans[1][3])]
            else:
                comp = [(0, .7, tones), (.75, .7, tones), (1.5, .95, tones), (2.5, .95, tones)] if full else \
                       [(0, 1.45, tones), (1.5, .95, tones), (2.5, 1.4 if not push else .95, tones)]
            for at, length, t in comp:
                if full and at == 0:
                    continue  # tied from the early chord of the bar before
                keys(b + at, t, length, (72 if full else 62) + (5*i if sec == "b" else 0))
        if push:
            keys(b + 3.5, next_tones, 1.2, 80)

        # Pad: one chord per harmony, held for its whole length.
        for start, span, _, t in spans:
            for p in t[-3:]:
                add("pad", b + start, .07 if full else .05, .0, pitch=name(p + 12), duration=span)

        # Guitar: clean arpeggios that ring into each other.
        if sec == "a" and i >= 4:
            for k in range(4):
                t = next(s for s in spans if s[0] <= k < s[0] + s[1])[3]
                guitar(b + k, t[k % len(t)] + (12 if k == 3 else 0), 1.9, 70 - 3*k, .55)
        elif sec == "b":
            for j, p in enumerate(tones):
                guitar(b + j*.03, p, 3.8 - (.5 if push else 0), 74 + 4*i, .36, drive=.2)
        elif full:
            for k in range(1, 7):
                t = next(s for s in spans if s[0] <= k*.5 < s[0] + s[1])[3]
                cycle = t + [t[0] + 12] if len(t) == 3 else t
                guitar(b + k*.5, cycle[(0, 1, 2, 3, 2, 1, 2)[k]], 1.2, 74 if k % 2 == 0 else 66, drive=.2)
            if not push:
                guitar(b + 3.5, spans[-1][3][-1], .5, 66, drive=.2)
        if push:
            for j, p in enumerate(next_tones):
                guitar(b + 3.5 + j*.012, p, 1.2, 84 - 2*j, .34, drive=.2)

        # Strings
        if full:
            g = midi(GUIDE[i]) + KEY
            for octave, gain in ((0, .36), (12, .3)) if sec == "last" else ((0, .36),):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=4.05, velocity=vel(68, 3), attack=.08)
        elif sec == "b":
            g = midi(("D4", "E4", "F4", "G4")[i]) + KEY
            add("strings", b, .4, .3, pitch=name(g), duration=4.05 - (.5 if push else 0), velocity=vel(60 + 6*i, 3), attack=.1)

        # Drums: one backbeat throughout; sections only add or remove layers.
        groove = sec in ("a", "b") or full or (sec == "intro" and i >= 2) or (sec == "outro" and i < 2)
        if groove:
            loud = full or sec == "b"
            fill = final and (full or sec == "b")
            for at in (0, 1.5, 2.5):
                hit("kick", b + at, (100 if at == 0 else 88) - (0 if loud else 8), 1.25)
            if sec != "intro":
                for at in (1, 3):
                    if fill and at == 3 and not push:
                        continue
                    if sec == "a" and i < 4:
                        hit("cross_stick", b + at, 84, .7, -.05, late=.012)
                    else:
                        hit("snare", b + at, 102 if full else 90, .8 if full else .72, -.05, late=.012)
            if full:
                hit("snare", b + 1.75, 36, .45, -.05)
            steps = 16 if full else 8
            for j in range(steps):
                at = j*4/steps
                if fill and at >= 3:
                    break
                if at == 3.5 and (push or i % 2 == 1):
                    if not push:
                        hit("open_hat", b + at, 70, .22, -.25)
                    continue
                v = (72, 42, 60, 46)[j % 4] if full else (66, 50)[j % 2]
                hit("closed_hat", b + at, v, .22, -.25)
            if fill and not push:
                for at, piece, v, pan in [(3, "high_tom", 90, -.2), (3.25, "high_tom", 84, -.2),
                                          (3.5, "low_tom", 96, .22), (3.75, "snare", 104, -.05)]:
                    hit(piece, b + at, v, .7, pan)
            elif fill:
                hit("snare", b + 3.25, 84, .7, -.05)
            if sec == "a" and final:
                hit("snare", b + 3.75, 60, .6, -.05)
            if i == 0 and sec in ("a", "outro"):
                hit("crash", b, 86, .3, -.28)
        elif sec == "quiet":
            if i == 0:
                hit("crash", b, 82, .28, -.28)
            if final:
                for at, v in ((2, 60), (2.5, 72), (3, 84), (3.25, 92)):
                    hit("snare", b + at, v, .7, -.05)
        elif ring and i == 2:
            hit("kick", b, 100, 1.25)
            hit("crash", b, 92, .32, -.28)
        if sec == "intro" and final:
            hit("snare", b + 3.5, 70, .66, -.05)
            hit("snare", b + 3.75, 88, .66, -.05)
        if push:
            hit("kick", b + 3.5, 98, 1.25)
            hit("crash" if nxt[3] in (0, 4) else "open_hat", b + 3.5, 96 if nxt[3] in (0, 4) else 78, .32 if nxt[3] in (0, 4) else .22, -.28)

    return dict(kind="bgm", bpm=BPM, length=total, seed=seed, room=.16, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/kaze.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("takes") and k != "adaptations"} | {"events": len(score["events"])}))
