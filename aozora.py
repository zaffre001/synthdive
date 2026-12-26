"""aozora: a 40-bar J-pop style band track, 158 BPM. Timing is in quarter notes.

Written in C and transposed: A major for most of the song, B-flat major from
the last chorus. Sections: intro 4, A-melo 8, B-melo 4, chorus 8, quiet chorus 4,
last chorus 8 (key up), outro 4.
Run with the synthdive package on PYTHONPATH:
    python3 aozora.py output/aozora.wav output/aozora.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 158
KEY, KEY_UP = -3, -2
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


# Chord: bass root, three upper voices (all written in C).
CHORDS = {
    "F": ("F2", "A3 C4 E4"), "G": ("G2", "G3 B3 D4"), "G7": ("G2", "B3 D4 F4"),
    "Gsus": ("G2", "G3 C4 D4"), "Em": ("E2", "G3 B3 D4"), "Am": ("A2", "G3 C4 E4"),
    "Dm": ("D2", "A3 C4 F4"), "C": ("C2", "G3 C4 E4"), "E7": ("E2", "G#3 B3 D4"),
    "Gm": ("G2", "Bb3 D4 F4"), "C7": ("C2", "Bb3 C4 E4"),
}
CHORDS = {k: (midi(r), [midi(p) for p in v.split()]) for k, (r, v) in CHORDS.items()}

# Chorus melody: major pentatonic (C D E G A), peak on C6 in bar 6, phrases pushed across bar lines.
CHORUS = [
    [(0, 1, "C5"), (1, .5, "D5"), (1.5, 1, "E5"), (2.5, .5, "D5"), (3, .5, "C5"), (3.5, 1, "D5")],
    [(1, .5, "D5"), (1.5, .5, "E5"), (2, .75, "G5"), (2.75, .75, "E5"), (3.5, 1, "E5")],
    [(1, .5, "D5"), (1.5, .5, "E5"), (2, .5, "G5"), (2.5, 1, "A5"), (3.5, 1.5, "G5")],
    [(1.5, .5, "E5"), (2, .5, "D5"), (2.5, .5, "C5"), (3, .5, "A4"), (3.5, .5, "C5")],
    [(0, 1, "D5"), (1, .5, "E5"), (1.5, 1, "G5"), (2.5, .5, "E5"), (3, .5, "D5"), (3.5, 1, "E5")],
    [(1, .5, "E5"), (1.5, .5, "G5"), (2, .75, "A5"), (2.75, .75, "C6"), (3.5, 2.5, "C6")],
    [(2.5, .5, "A5"), (3, .5, "G5"), (3.5, 1.5, "E5")],
    [(3, .5, "G4"), (3.5, .5, "A4")],
]
# A-melo: low register, sixteenth-note syncopation with rests.
A_MELO = [
    [(.5, .25, "A4"), (.75, .25, "A4"), (1, .5, "C5"), (1.75, .25, "A4"), (2, .5, "G4"), (2.75, .75, "E4"), (3.5, .5, "E4")],
    [(0, .5, "E4"), (.75, .25, "E4"), (1, .25, "G#4"), (1.25, .5, "B4"), (2, .75, "B4"), (2.75, .25, "A4"), (3, .25, "G#4"), (3.5, 1, "A4")],
    [(1, .25, "C5"), (1.25, .25, "C5"), (1.5, .5, "D5"), (2.25, .25, "C5"), (2.5, .5, "A4"), (3.25, .25, "G4"), (3.5, .5, "A4")],
    [(0, .75, "Bb4"), (.75, .75, "A4"), (1.5, .5, "G4"), (2.5, .25, "E4"), (2.75, .25, "G4"), (3, .5, "Bb4"), (3.5, .5, "C5")],
    [(0, .75, "A4"), (.75, .25, "A4"), (1, .5, "C5"), (1.75, .25, "D5"), (2, .5, "E5"), (2.75, .75, "C5"), (3.5, .5, "A4")],
    [(0, .5, "B4"), (.75, .25, "B4"), (1, .25, "D5"), (1.25, .5, "E5"), (2, .75, "D5"), (2.75, .25, "B4"), (3, .25, "G#4"), (3.5, 1, "A4")],
    [(1, .25, "C5"), (1.25, .25, "D5"), (1.5, .5, "E5"), (2.25, .25, "D5"), (2.5, .5, "C5"), (3.25, .25, "A4"), (3.5, .5, "C5")],
    [(0, 1.5, "D5"), (2, .5, "C5"), (2.5, .5, "Bb4"), (3, 1, "G4")],
]
# B-melo: longer notes climbing toward the chorus, ending with its pickup.
B_MELO = [
    [(0, 1.5, "F4"), (1.5, .5, "A4"), (2, 1, "D5"), (3, .5, "C5"), (3.5, .5, "D5")],
    [(0, 1.5, "G4"), (1.5, .5, "B4"), (2, 1, "E5"), (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, 1, "A4"), (1, .5, "C5"), (1.5, .5, "E5"), (2, 1, "F5"), (3, .5, "E5"), (3.5, .5, "F5")],
    [(0, 2.5, "G5"), (3, .5, "G4"), (3.5, .5, "A4")],
]
OUTRO = [CHORUS[0], CHORUS[1], [(1, .5, "G5"), (1.5, 2.5, "C6")], []]
ROYAL = [["F"], ["G"], ["Em"], ["Am"]]
MARUSA = [["F"], ["E7"], ["Am"], ["Gm", "C7"]]
GUIDE = ["A4", "B4", "B4", "C5", "C5", "B4", "C5", "C5"]

# (section, key, chords per bar, lead per bar)
FORM = [
    ("intro", KEY, ROYAL, CHORUS[:4]),
    ("a", KEY, MARUSA*2, A_MELO),
    ("b", KEY, [["Dm"], ["Em"], ["F"], ["Gsus", "G"]], B_MELO),
    ("chorus", KEY, ROYAL + [["Dm"], ["G7"], ["C"], ["C"]], CHORUS),
    ("quiet", KEY, ROYAL, CHORUS[:4]),
    ("chorus", KEY_UP, ROYAL + [["Dm"], ["G7"], ["C"], ["C"]], CHORUS),
    ("outro", KEY_UP, [["F"], ["G"], ["C"], ["C"]], OUTRO),
]


def compose(seed=0):
    rng = random.Random(seed)
    events = []
    bars = [(sec, key, chords[i], lead[i], i, len(chords), n)
            for n, (sec, key, chords, lead) in enumerate(FORM) for i in range(len(chords))]
    total = 4*len(bars)

    def add(voice, beat, gain, pan=0, late=0, **kw):
        at = (beat + late + rng.uniform(0, .008)) % total
        events.append(dict(voice=voice, at=round(at, 4), gain=gain, pan=pan, **kw))

    def vel(v, spread=4):
        return max(1, min(127, round(v) + rng.randint(-spread, spread)))

    def hit(piece, beat, v, gain, pan=0, late=0):
        add("drums", beat, gain, pan, late, piece=piece, velocity=vel(v))

    def bass_pair(root, key):
        m = root + key
        if m + 12 <= 48:
            return m, m + 12
        return (m - 12, m) if m - 12 >= 26 else (m, m)

    for index, (sec, key, chords, lead, i, count, part) in enumerate(bars):
        b = 4*index
        loud = sec in ("intro", "chorus") or (sec == "outro" and i < 2)
        last_chorus = sec == "chorus" and key == KEY_UP
        spans = [(j*4/len(chords), 4/len(chords), *CHORDS[c]) for j, c in enumerate(chords)]
        nxt = bars[(index + 1) % len(bars)]
        next_low = bass_pair(CHORDS[nxt[2][0]][0], nxt[1])[0]

        # Lead. The intro and outro state the chorus hook on piano octaves.
        for at, length, pitch in lead:
            m = midi(pitch) + key
            if sec in ("intro", "outro"):
                for octave in (0, 12):
                    add("piano", b + at, .62, .08, pitch=name(m + octave), duration=length,
                        velocity=vel(96 - octave//2))
                continue
            soft = sec == "quiet"
            add("pluck", b + at, .3 if soft else .42, -.05, pitch=name(m), duration=max(.4, length))
            add("triangle", b + at, .1 if soft else .08, .08, pitch=name(m),
                duration=length*.92, attack=.012)
            if last_chorus:
                add("bell", b + at, .09, -.3, pitch=name(m + 12), duration=max(.6, length))

        for start, span, root, tones in spans:
            low, high = bass_pair(root, key)
            tones = [t + key for t in tones]
            end = start + span
            approach = next_low + (-1 if next_low > low else 1) if end == 4 else None
            if approach is not None and not 26 <= approach <= 48:
                approach = low

            # Bass
            if loud:
                steps = [start + k*.5 for k in range(round(span*2))]
                for k, at in enumerate(steps):
                    pitch = high if k % 2 else low
                    if approach is not None and at == 3.5:
                        pitch = approach
                    add("pick_bass", b + at, .95, pitch=name(pitch), duration=.42,
                        velocity=vel(90 if k % 2 == 0 else 78))
            elif sec == "a":
                line = [(0, low, .4, 90, False), (.75, low, .2, 60, True), (1.5, high, .4, 84, False)]
                if span == 4:
                    line += [(2.5, low, .4, 86, False), (3.25, high, .2, 62, True)]
                for at, pitch, length, v, mute in line:
                    add("pick_bass", b + start + at, .95, pitch=name(pitch), duration=length,
                        velocity=vel(v), muted=mute)
                if approach is not None:
                    add("pick_bass", b + 3.5, .95, pitch=name(approach), duration=.4, velocity=vel(78))
            elif sec == "b":
                if i < 2:
                    for at in (0, 2):
                        add("pick_bass", b + at, .95, pitch=name(low), duration=1.7, velocity=vel(84))
                else:
                    for k in range(round(span*2)):
                        add("pick_bass", b + start + k*.5, .95, pitch=name(low), duration=.42,
                            velocity=vel(76 + 3*(start + k*.5)*(i - 1)))
            elif sec == "quiet":
                add("pick_bass", b + start, .8, pitch=name(low), duration=span*.95, velocity=vel(66))
            elif i == 2:
                add("pick_bass", b, .95, pitch=name(low), duration=6, velocity=vel(92))

            # Piano
            if loud:
                # Busy sixteenth-note broken chords an octave up.
                figure = [tones[0], tones[2], tones[1], tones[2]]
                for k in range(round(span*4)):
                    at = start + k*.25
                    add("piano", b + at, .56, .3, pitch=name(figure[k % 4] + 12), duration=.3,
                        velocity=vel(78 if k % 4 == 0 else 60))
            elif sec == "a":
                for at in ((0, 1.5, 2.75) if span == 4 else (0, 1.5)):
                    for j, t in enumerate(tones):
                        add("piano", b + start + at, .55, .25, pitch=name(t), duration=.3,
                            velocity=vel(74 - 2*j))
            elif sec == "b":
                for k in range(round(span*2)):
                    for t in tones:
                        add("piano", b + start + k*.5, .5, .25, pitch=name(t), duration=.4,
                            velocity=vel(60 + 5*i + (4 if k % 2 == 0 else 0)))
            elif sec == "quiet":
                for j, t in enumerate([root + key] + tones):
                    add("piano", b + start + j*.04, .6, .15, pitch=name(t), duration=span*.9,
                        velocity=vel(64))
                for k, t in enumerate((tones[1], tones[2], tones[0] + 12)):
                    add("piano", b + start + 2 + k*.5, .5, .2, pitch=name(t + 12), duration=.8,
                        velocity=vel(58))
            elif i == 2:
                for t in [root + key] + tones + [tones[0] + 12]:
                    add("piano", b, .6, .15, pitch=name(t), duration=7, velocity=vel(88))

            # Strummed guitar in the loud sections: down on the beat, up-strokes between.
            if loud:
                shape = [root + key + 12] + tones + [tones[0] + 12]
                strokes = [(0, .9, 80, False), (1, .45, 72, False), (1.5, .4, 62, True),
                           (2.5, .4, 64, True), (3, .45, 74, False), (3.5, .4, 62, True)]
                for at, length, v, upstroke in strokes:
                    if not start <= at < end:
                        continue
                    notes = shape[:1:-1] if upstroke else shape
                    for j, t in enumerate(notes):
                        add("acoustic_guitar", b + at + j*.012, .5, -.35, pitch=name(t),
                            duration=length, velocity=vel(v - 3*j, 3))
            elif sec == "b":
                for j, t in enumerate([root + key + 12] + tones):
                    add("acoustic_guitar", b + start + j*.015, .5, -.35, pitch=name(t),
                        duration=span*.9, velocity=vel(70))

        # Strings: a slow line under the choruses, a rising line in the B-melo.
        if sec == "chorus" or sec == "quiet":
            g = midi(GUIDE[i]) + key
            for octave, gain in ((0, .5), (-12, .35)):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=3.85,
                    velocity=vel(60 if sec == "quiet" else 72, 3), attack=.06)
        elif sec == "b":
            g = midi(("D4", "E4", "F4", "G4")[i]) + key
            add("strings", b, .45, .3, pitch=name(g), duration=3.9, velocity=vel(62 + 6*i, 3), attack=.08)
            add("strings", b, .3, .3, pitch=name(g + 12), duration=3.9, velocity=vel(58 + 6*i, 3), attack=.08)

        # Drums
        final = i == count - 1
        if loud:
            fill = final and sec == "chorus"
            for at in range(4):
                if not (fill and at == 3):
                    hit("kick", b + at, 102 if at == 0 else 92, 1.25)
            for at in (1, 3):
                if not (fill and at == 3):
                    hit("snare", b + at, 106, .8, -.05, late=.01)
            for j in range(8):
                if fill and j >= 6:
                    break
                if j % 2:
                    hit("open_hat", b + j*.5, 76, .24, -.25)
                else:
                    hit("closed_hat", b + j*.5, 70, .26, -.25)
            if fill:
                for at, piece, v, pan in [(3, "snare", 100, -.05), (3.25, "high_tom", 96, -.2),
                                          (3.5, "low_tom", 100, .22), (3.75, "snare", 112, -.05)]:
                    hit(piece, b + at, v, .72, pan)
            if i == 0:
                hit("crash", b, 100, .36, -.28)
        elif sec == "a":
            for at in (0, 1.75, 2.5):
                hit("kick", b + at, 98 if at == 0 else 84, 1.2)
            for at in (1, 3):
                hit("snare", b + at, 100, .75, -.05, late=.012)
            hit("snare", b + 2.25, 40, .5, -.05)
            for j in range(16):
                if final and j >= 12:
                    break
                if j in (7, 15) and i % 2:
                    hit("open_hat", b + j*.25, 66, .22, -.25)
                else:
                    hit("closed_hat", b + j*.25, (74, 44, 60, 48)[j % 4], .25, -.25)
            if final:
                for at, piece, v, pan in [(3, "high_tom", 90, -.2), (3.25, "high_tom", 96, -.2),
                                          (3.5, "low_tom", 100, .22), (3.75, "low_tom", 108, .22)]:
                    hit(piece, b + at, v, .7, pan)
            if i == 0:
                hit("crash", b, 86, .32, -.28)
        elif sec == "b":
            if i < 3:
                for at in ((0, 2) if i < 2 else (0, 1, 2, 3)):
                    hit("kick", b + at, 96, 1.2)
                hit("snare", b + 3 if i < 2 else b + 1, 98, .75, -.05, late=.01)
                if i == 2:
                    hit("snare", b + 3, 102, .75, -.05, late=.01)
                for j in range(8):
                    hit("closed_hat", b + j*.5, 72 if j % 2 == 0 else 56, .26, -.25)
            else:
                # Snare build: eighths, then sixteenths, getting louder into the chorus.
                steps = [k*.5 for k in range(4)] + [2 + k*.25 for k in range(8)]
                for k, at in enumerate(steps):
                    hit("snare", b + at, 62 + 4.5*k, .72, -.05)
                for at in range(4):
                    hit("kick", b + at, 96, 1.2)
        elif sec == "quiet" and final:
            for k in range(8):
                hit("snare", b + 2 + k*.25, 56 + 8*k, .72, -.05)
            hit("kick", b + 2, 90, 1.1)
            hit("kick", b + 3, 96, 1.1)
        elif sec == "outro" and i == 2:
            hit("kick", b, 104, 1.25)
            hit("crash", b, 104, .4, -.28)

    return dict(kind="bgm", bpm=BPM, length=total, seed=seed, room=.15, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/aozora.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({**result, "events": len(score["events"])}))
