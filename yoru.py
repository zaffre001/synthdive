"""yoru: a 36-bar bouncy four-on-the-floor track in G minor, 126 BPM. Timing is in quarter notes.

Written in A minor and transposed down a tone. One four-bar chord loop
(IVmaj7 - III7 - vi7 - v7 I7) runs under the A-melo and the chorus; the chorus
melody is cut into sixteenth-note cells, the A-melo into eighths with rests.
Sections: intro 4, A-melo 8, B-melo 4, chorus 8, quiet chorus 4, last chorus 8.
Run with the synthdive package on PYTHONPATH:
    python3 yoru.py output/yoru.wav output/yoru.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 126
KEY = -2
SWING = .035  # delay of every off sixteenth, in beats (about 57 % swing)
NAMES = "C C# D D# E F F# G G# A A# B".split()
T = 1/3


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


CHORDS = {
    "F": ("F2", "A3 C4 E4"), "E7": ("E2", "G#3 B3 D4"), "E7s": ("E2", "A3 B3 D4"),
    "Am": ("A2", "G3 C4 E4"), "Gm": ("G2", "Bb3 D4 F4"), "C7": ("C2", "Bb3 C4 E4"),
    "Dm": ("D2", "A3 C4 F4"), "G": ("G2", "G3 B3 D4"),
}
CHORDS = {k: (midi(r), [midi(p) for p in v.split()]) for k, (r, v) in CHORDS.items()}
LOOP = [["F"], ["E7"], ["Am"], ["Gm", "C7"]]

# A-melo: eighth notes with rests, low register, four to five notes a bar.
A_MELO = [
    [(.5, .5, "E4"), (1, .5, "A4"), (1.5, 1, "C5"), (3, .5, "B4"), (3.5, 1, "A4")],
    [(1.5, .5, "G#4"), (2, .5, "B4"), (2.5, 1, "D5"), (3.5, .5, "B4")],
    [(0, 1, "C5"), (1.5, .5, "A4"), (2, .5, "G4"), (2.5, 1, "E4")],
    [(.5, .5, "G4"), (1, .5, "Bb4"), (1.5, 1, "D5"), (3, .5, "C5"), (3.5, .5, "Bb4")],
    [(0, 1, "A4"), (1.5, .5, "C5"), (2, .5, "E5"), (2.5, 1, "C5"), (3.5, 1, "A4")],
    [(1.5, .5, "B4"), (2, .5, "D5"), (2.5, 1, "E5"), (3.5, .5, "D5")],
    [(0, 1, "C5"), (1.5, .5, "E5"), (2, .5, "D5"), (2.5, 1, "C5")],
    [(.5, .5, "Bb4"), (1, .5, "D5"), (1.5, 1.5, "F5"), (3, 1, "E5")],
]
# B-melo: runs of eighth-note triplets against the straight beat.
B_MELO = [
    [(0, 1, "F4"), (1, T, "A4"), (1 + T, T, "D5"), (1 + 2*T, T, "A4"), (2, 1, "F5"),
     (3, T, "E5"), (3 + T, T, "D5"), (3 + 2*T, T, "A4")],
    [(0, 1, "B4"), (1, T, "D5"), (1 + T, T, "E5"), (1 + 2*T, T, "D5"), (2, 1, "E5"),
     (3, T, "D5"), (3 + T, T, "B4"), (3 + 2*T, T, "G#4")],
    [(0, .5, "A4"), (.5, .5, "C5"), (1, 1, "F5"), (2, .5, "B4"), (2.5, .5, "D5"), (3, 1, "G5")],
    [(0, 1.5, "E5"), (3.5, .25, "C5"), (3.75, .25, "D5")],
]
# Chorus: the hook sits on beat one, built from a five-note sixteenth cell that repeats.
CHORUS = [
    [(0, .25, "E5"), (.25, .5, "E5"), (.75, .25, "D5"), (1, .5, "E5"), (1.5, .5, "G5"),
     (2, .25, "E5"), (2.25, .5, "E5"), (2.75, .25, "D5"), (3, .5, "C5"), (3.5, .5, "A4")],
    [(0, .25, "B4"), (.25, .5, "B4"), (.75, .25, "D5"), (1, .5, "E5"), (1.5, .5, "D5"),
     (2, .25, "B4"), (2.25, .5, "B4"), (2.75, .25, "D5"), (3, .25, "E5"), (3.25, .25, "D5"), (3.5, .5, "B4")],
    [(0, .25, "C5"), (.25, .5, "C5"), (.75, .25, "D5"), (1, .5, "E5"), (1.5, .5, "G5"),
     (2, .25, "A5"), (2.25, .5, "A5"), (2.75, .25, "G5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, .75, "D5"), (.75, .75, "F5"), (1.5, .5, "D5"), (2, .25, "E5"), (2.25, .25, "G5"),
     (2.5, .25, "E5"), (2.75, .25, "C5"), (3, .5, "Bb4"), (3.5, .5, "C5")],
    [(0, .25, "E5"), (.25, .5, "E5"), (.75, .25, "D5"), (1, .5, "E5"), (1.5, .5, "A5"),
     (2, .25, "G5"), (2.25, .5, "G5"), (2.75, .25, "E5"), (3, .5, "D5"), (3.5, .5, "C5")],
    [(0, .25, "B4"), (.25, .5, "B4"), (.75, .25, "D5"), (1, .5, "E5"), (1.5, .5, "G#5"),
     (2, .25, "B5"), (2.25, .5, "B5"), (2.75, .25, "G#5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, .25, "C6"), (.25, .5, "C6"), (.75, .25, "B5"), (1, .5, "A5"), (1.5, .5, "G5"),
     (2, .25, "E5"), (2.25, .5, "E5"), (2.75, .25, "G5"), (3, .5, "A5"), (3.5, 1, "A5")],
    [(1, .25, "G5"), (1.25, .25, "F5"), (1.5, .5, "D5"), (2, .75, "E5"), (2.75, .25, "D5"), (3, 1, "C5")],
]
GUIDE = ["E4", "D4", "E4", "D4", "E4", "D4", "E4", "E4"]

FORM = [
    ("intro", LOOP, CHORUS[:4]),
    ("a", LOOP*2, A_MELO),
    ("b", [["Dm"], ["E7"], ["F", "G"], ["E7s", "E7"]], B_MELO),
    ("chorus", LOOP*2, CHORUS),
    ("quiet", LOOP, CHORUS[:4]),
    ("last", LOOP*2, CHORUS),
]


def compose(seed=0):
    rng = random.Random(seed)
    events = []
    bars = [(sec, chords[i], lead[i], i, len(chords)) for sec, chords, lead in FORM
            for i in range(len(chords))]
    total = 4*len(bars)

    def add(voice, beat, gain, pan=0, late=0, **kw):
        sixteenth = beat*4
        if abs(sixteenth - round(sixteenth)) < 1e-6 and round(sixteenth) % 2:
            beat += SWING
        at = (beat + late + rng.uniform(0, .007)) % total
        events.append(dict(voice=voice, at=round(at, 4), gain=gain, pan=pan, **kw))

    def vel(v, spread=4):
        return max(1, min(127, round(v) + rng.randint(-spread, spread)))

    def hit(piece, beat, v, gain, pan=0, late=0):
        add("drums", beat, gain, pan, late, piece=piece, velocity=vel(v))

    def bass_pair(root):
        m = root + KEY
        if m + 12 <= 48:
            return m, m + 12
        return (m - 12, m) if m - 12 >= 26 else (m, m)

    for index, (sec, chords, lead, i, count) in enumerate(bars):
        b = 4*index
        full = sec in ("chorus", "last")
        groove = full or sec in ("intro", "a")
        final = i == count - 1
        spans = [(j*4/len(chords), 4/len(chords), *CHORDS[c]) for j, c in enumerate(chords)]
        nxt = bars[(index + 1) % len(bars)]
        next_root, next_tones = CHORDS[nxt[1][0]]
        next_low = bass_pair(next_root)[0]

        # Lead
        for at, length, pitch in lead:
            m = midi(pitch) + KEY
            if sec == "intro":
                add("piano", b + at, .55, .1, pitch=name(m), duration=max(.3, length), velocity=vel(88))
                add("bell", b + at, .08, -.25, pitch=name(m + 12), duration=max(.5, length))
                continue
            soft = sec == "quiet"
            add("pluck", b + at, .3 if soft else .42, -.05, pitch=name(m), duration=max(.38, length))
            add("triangle", b + at, .1 if soft else .08, .08, pitch=name(m),
                duration=max(.2, length*.9), attack=.01)
            if sec == "last":
                add("bell", b + at, .08, -.3, pitch=name(m + 12), duration=max(.5, length))

        for start, span, root, tones in spans:
            low, high = bass_pair(root)
            tones = [t + KEY for t in tones]
            end = start + span
            approach = None
            if end == 4:
                approach = next_low + (-1 if next_low > low else 1)
                if not 26 <= approach <= 48:
                    approach = low

            # Bass: long note, octave pop, then two dotted eighths and a push into the next bar.
            if groove:
                line = []
                if start == 0:
                    line += [(0, low, .85, 92, False), (1.5, high, .38, 80, False)]
                    if full:
                        line.append((.75, high, .18, 58, True))
                if end == 4:
                    line += [(2, low, .7, 90, False), (2.75, low, .65, 82, False), (3.5, approach, .42, 80, False)]
                for at, pitch, length, v, mute in line:
                    add("pick_bass", b + at, .95, pitch=name(pitch), duration=length,
                        velocity=vel(v), muted=mute)
            elif sec == "b":
                if i < 2:
                    for at in (0, 2):
                        add("pick_bass", b + at, .95, pitch=name(low), duration=1.7, velocity=vel(84))
                elif i == 2:
                    for k in range(4):
                        add("pick_bass", b + start + k*.5, .95, pitch=name(low), duration=.42, velocity=vel(82 + 2*k))
                elif start == 0:
                    add("pick_bass", b, .95, pitch=name(low), duration=1.8, velocity=vel(88))
                else:
                    for k in range(8):
                        add("pick_bass", b + 2 + k*.25, .95, pitch=name(low), duration=.22, velocity=vel(70 + 5*k))
            else:
                add("pick_bass", b + start, .8, pitch=name(low), duration=span*.95, velocity=vel(66))

            # Piano stabs in a 3+3+2 grouping; they join the guitar on the last eighth.
            piano_on = full or sec == "intro" or (sec == "a" and i >= 4)
            if piano_on:
                for at in (0, .75, 1.5, 2.5):
                    if start <= at < end:
                        for j, t in enumerate(tones):
                            add("piano", b + at, .52 if full else .7, .28, pitch=name(t + (12 if full and j == 0 else 0)),
                                duration=.3, velocity=vel(76 - 2*j))
            elif sec == "b":
                for k in range(round(span*2)):
                    for t in tones:
                        add("piano", b + start + k*.5, .55, .25, pitch=name(t), duration=.4,
                            velocity=vel(58 + 6*i + (4 if k % 2 == 0 else 0)))
            elif sec == "quiet":
                for j, t in enumerate([root + KEY] + tones):
                    add("piano", b + start + j*.04, .65, .15, pitch=name(t), duration=span*.9, velocity=vel(64))

            # Guitar: muted sixteenth cutting on its own rhythm.
            if groove:
                top = tones + [tones[0] + 12]
                for at, v, mute in [(.5, 76, False), (1.25, 60, True), (1.75, 64, True),
                                    (2.5, 76, False), (3.25, 60, True)]:
                    if start <= at < end:
                        for j, t in enumerate(top[::-1]):
                            add("acoustic_guitar", b + at + j*.008, 1.2 if mute else .6, -.38,
                                pitch=name(t), duration=.2, velocity=vel(v - 3*j, 3), muted=mute)

        # Shared push: guitar and piano hit the next bar's chord an eighth early.
        if groove:
            push = [t + KEY for t in next_tones]
            for j, t in enumerate(push + [push[0] + 12]):
                add("acoustic_guitar", b + 3.5 + j*.008, .6, -.38, pitch=name(t), duration=.4,
                    velocity=vel(78 - 2*j, 3))
            if full or sec == "intro" or (sec == "a" and i >= 4):
                for j, t in enumerate(push):
                    add("piano", b + 3.5, .52 if full else .7, .28, pitch=name(t), duration=.45, velocity=vel(80 - 2*j))

        # Strings
        if full or sec == "quiet":
            g = midi(GUIDE[i]) + KEY
            for octave, gain in ((12, .42), (0, .34)):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=3.85,
                    velocity=vel(60 if sec == "quiet" else 70, 3), attack=.06)
        elif sec == "b":
            g = midi(("D4", "E4", "F4", "G#4")[i]) + KEY
            for octave, gain in ((0, .42), (12, .3)):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=3.9,
                    velocity=vel(62 + 6*i, 3), attack=.08)

        # Drums: four-on-the-floor, with a different layer on top in each section.
        if groove:
            fill = final and sec != "intro"
            for at in range(4):
                hit("kick", b + at, (100 if at == 0 else 90) - (8 if sec == "a" else 0), 1.25)
            if full:
                hit("kick", b + 3.75, 70, 1.0)
            back = "snare" if full else "cross_stick"
            if sec != "intro" or i >= 2:
                for at in (1, 3):
                    if not (fill and at == 3):
                        hit(back, b + at, 104 if full else 86, .8 if full else .7, -.05, late=.01)
            if full:
                hit("snare", b + 1.75, 38, .5, -.05)
            for j in range(16):
                at = j*.25
                if fill and at >= 3:
                    break
                if full and j % 4 == 2:
                    hit("open_hat", b + at, 74, .24, -.25)
                else:
                    hit("closed_hat", b + at, (66, 40, 72 if not full else 60, 46)[j % 4], .25, -.25)
            if fill:
                for at, piece, v, pan in [(3, "snare", 96, -.05), (3.25, "high_tom", 94, -.2),
                                          (3.5, "low_tom", 100, .22), (3.75, "snare", 110, -.05)]:
                    hit(piece, b + at, v, .72, pan)
            if i == 0 and sec != "intro":
                hit("crash", b, 100 if full else 84, .36, -.28)
        elif sec == "b":
            if i < 3:
                hit("kick", b, 96, 1.2)
                hit("kick", b + 2.5, 84, 1.2)
                hit("snare", b + 2, 98, .78, -.05, late=.01)
                for j in range(8):
                    hit("closed_hat", b + j*.5, 70 if j % 2 == 0 else 54, .26, -.25)
            else:
                hit("kick", b, 100, 1.25)
                hit("crash", b, 80, .3, -.28)
                # Triplet snare build into the chorus.
                for k in range(6):
                    hit("snare", b + 2 + k*T, 64 + 8*k, .74, -.05)
        elif sec == "quiet":
            hit("kick", b, 84, 1.0)
            for j in range(8):
                hit("closed_hat", b + j*.5, 56 if j % 2 == 0 else 44, .22, -.25)
            if final:
                for k in range(6):
                    hit("snare", b + 2 + k*T, 60 + 9*k, .74, -.05)

    return dict(kind="bgm", bpm=BPM, length=total, seed=seed, room=.14, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/yoru.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({**result, "events": len(score["events"])}))
