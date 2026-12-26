"""skyline: a 16-bar synth-pop loop in D major, 118 BPM. Timing is in quarter notes.

Bars 1-8 are the verse, bars 9-16 the chorus (IV-V-iii-vi-ii-V-I-V).
Run with the synthdive package on PYTHONPATH:
    python3 skyline.py output/skyline.wav output/skyline.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 118
# name, pad voicing, bass root (low, high octave), approach note into the next bar
BARS = [
    ("Dadd9", "F#3 A3 D4 E4", "D2 D2", "C#2"),
    ("Bm7", "F#3 A3 B3 D4", "B1 B2", "A1"),
    ("Gmaj7", "F#3 G3 B3 D4", "G1 G2", "G#1"),
    ("A", "E3 A3 C#4 E4", "A1 A2", "C#2"),
    ("Dadd9", "F#3 A3 D4 E4", "D2 D2", "E1"),
    ("F#m7", "E3 F#3 A3 C#4", "F#1 F#2", "F#1"),
    ("Gmaj7", "F#3 G3 B3 D4", "G1 G2", "G#1"),
    ("G/A", "G3 A3 B3 D4", "A1 A2", "G#1"),
    ("Gmaj7", "F#3 G3 B3 D4", "G1 G2", "G#1"),
    ("A", "E3 A3 C#4 E4", "A1 A2", "G1"),
    ("F#m7", "E3 F#3 A3 C#4", "F#1 F#2", "A1"),
    ("Bm7", "F#3 A3 B3 D4", "B1 B2", "F#1"),
    ("Em7", "E3 G3 B3 D4", "E1 E2", "G#1"),
    ("A", "E3 A3 C#4 E4", "A1 A2", "C#2"),
    ("Dadd9", "F#3 A3 D4 E4", "D1 D2", "B1"),
    ("G/A", "G3 A3 B3 D4", "A1 A2", "C#2"),
]
# Lead line per bar: (beat, length, pitch). Phrases start off the beat and
# push across the bar line instead of landing on beat one.
LEAD = [
    [(.5, .5, "F#4"), (1, .5, "A4"), (1.5, 1, "B4"), (2.75, .25, "A4"), (3, .5, "E4"), (3.5, 1.5, "F#4")],
    [(1.5, .5, "D5"), (2, .75, "C#5"), (2.75, .75, "B4"), (3.5, .5, "A4")],
    [(0, .75, "B4"), (.75, .75, "A4"), (1.5, 1, "F#4"), (3, .5, "D4"), (3.5, .5, "E4")],
    [(0, 1.5, "E4"), (2, .5, "E4"), (2.5, .5, "F#4"), (3, .5, "A4"), (3.5, 1.25, "A4")],
    [(1, .5, "A4"), (1.5, 1, "B4"), (2.75, .25, "A4"), (3, .5, "D5"), (3.5, 1.5, "C#5")],
    [(1.5, .5, "E5"), (2, .75, "C#5"), (2.75, .75, "A4"), (3.5, .5, "B4")],
    [(0, .75, "D5"), (.75, .75, "B4"), (1.5, 1.5, "A4"), (3, .5, "G4"), (3.5, .5, "F#4")],
    [(0, 2, "E4"), (2.5, .5, "F#4"), (3, .5, "A4"), (3.5, .5, "D5")],
    [(0, 1.5, "F#5"), (1.5, .5, "E5"), (2, .75, "D5"), (2.75, .75, "E5"), (3.5, 1.5, "E5")],
    [(1.5, .5, "C#5"), (2, .5, "D5"), (2.5, 1, "E5"), (3.5, 1.5, "A5")],
    [(1.5, .5, "F#5"), (2, .75, "E5"), (2.75, .75, "F#5"), (3.5, 1.5, "D5")],
    [(1.5, .5, "B4"), (2, .5, "D5"), (2.5, .5, "F#5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, 1.5, "G5"), (1.5, .5, "F#5"), (2, .75, "E5"), (2.75, .75, "D5"), (3.5, 1.5, "C#5")],
    [(1.5, .5, "E5"), (2, .5, "D5"), (2.5, .5, "C#5"), (3, .5, "D5"), (3.5, 2, "F#5")],
    [(2, .5, "E5"), (2.5, .5, "D5"), (3, .5, "A4"), (3.5, 1.5, "B4")],
    [(1.5, .5, "A4"), (2, 1.5, "E5")],
]
# Sustained string line under the chorus, moving by step through the chord thirds and sevenths.
GUIDE = ["B4", "C#5", "C#5", "D5", "D5", "C#5", "D5", "B4"]


def up(pitch, octaves=1):
    return pitch[:-1] + str(int(pitch[-1]) + octaves)


def compose(seed=0):
    rng = random.Random(seed)
    events = []
    total = 4 * len(BARS)

    def add(voice, beat, gain, pan=0, late=0, **kw):
        at = (beat + late + rng.uniform(0, .01)) % total
        events.append(dict(voice=voice, at=round(at, 4), gain=gain, pan=pan, **kw))

    def vel(v, spread=4):
        return max(1, min(127, v + rng.randint(-spread, spread)))

    def hit(piece, beat, v, gain, pan=0, late=0):
        add("drums", beat, gain, pan, late, piece=piece, velocity=vel(v))

    for bar, (_, voicing, bass, approach) in enumerate(BARS):
        b = 4 * bar
        chorus = bar >= 8
        chord = voicing.split()
        ahead = BARS[(bar + 1) % len(BARS)][1].split()
        low, high = bass.split()

        # Pad holds the bar. The A bar in the verse resolves a suspended fourth halfway.
        if bar == 3:
            for i, p in enumerate("E3 A3 D4 E4".split()):
                add("pad", b, .07, -.5 + i*.33, pitch=p, duration=2, attack=.08)
            for i, p in enumerate(chord):
                add("pad", b + 2, .07, -.5 + i*.33, pitch=p, duration=2, attack=.08)
        else:
            for i, p in enumerate(chord):
                add("pad", b, .08 if chorus else .07, -.5 + i*.33, pitch=p, duration=4, attack=.1)

        # Electric-piano stabs. The last one plays the next bar's chord early.
        stabs = [(0, .7), (.75, .4), (1.5, .7), (2.5, .8)] if chorus else [(0, 1.1), (1.5, .45), (2.5, .8)]
        for at, length in stabs:
            for i, p in enumerate(chord[1:]):
                add("bell", b + at, .1, .2 + i*.12, pitch=up(p), duration=length)
        for i, p in enumerate(ahead[1:]):
            add("bell", b + 3.5, .11, .2 + i*.12, pitch=up(p), duration=.9)

        # Bass: a syncopated line in the verse, driving octaves in the chorus.
        if chorus:
            for j in range(7):
                add("pick_bass", b + j*.5, .95, pitch=high if j % 2 else low,
                    duration=.42, velocity=vel(88 if j % 2 == 0 else 76))
            add("pick_bass", b + 3.5, .95, pitch=approach, duration=.42, velocity=vel(80))
        else:
            for at, pitch, length, v, mute in [(0, low, 1.05, 90, False), (1.5, low, .45, 78, False),
                                               (2, low, .2, 58, True), (2.5, high, .7, 84, False),
                                               (3.5, approach, .42, 76, False)]:
                add("pick_bass", b + at, .95, pitch=pitch, duration=length,
                    velocity=vel(v), muted=mute)

        # Lead: a plucked synth, doubled an octave up with a soft sustained layer in the chorus.
        for at, length, pitch in LEAD[bar]:
            push = at % 1 != 0
            add("pluck", b + at, .42 if chorus else .38, -.06, pitch=pitch, duration=max(.45, length))
            add("triangle", b + at, .1 if chorus else .07, .1, pitch=pitch,
                duration=length*.92, attack=.012)
            if chorus:
                add("bell", b + at, .1 if push else .08, -.3, pitch=up(pitch), duration=max(.6, length))
        if chorus:
            add("strings", b, .5, .3, pitch=GUIDE[bar - 8], duration=3.8, velocity=vel(66, 3), attack=.06)
            # Palm-muted guitar ticking sixteenths between two chord tones.
            for j, at in enumerate((0, .5, .75, 1.5, 2, 2.5, 2.75, 3.25)):
                add("acoustic_guitar", b + at, 1.5, -.42, pitch=up(chord[1 + j % 2]),
                    duration=.22, velocity=vel(74 if at % 1 == 0 else 64), muted=True)

        # Drums. Snares sit a hair late; offbeat hats open up in the chorus.
        fill = bar % 8 == 7
        kicks = (0, 1, 2, 3) if chorus else (0, 1.5, 2.5)
        for at in kicks:
            if not (fill and at >= 2.5):
                hit("kick", b + at, 100 if at == 0 else 88, 1.25)
        for at in (1, 3):
            if not (fill and at == 3):
                hit("snare", b + at, 104, .8, -.05, late=.012)
        for j in range(8):
            at = j * .5
            if fill and at >= 2.5:
                break
            off = j % 2 == 1
            if chorus and off:
                hit("open_hat", b + at, 74, .24, -.25)
            else:
                hit("closed_hat", b + at, 58 if off else 76, .27, -.25)
        if not chorus and bar % 2 == 1 and not fill:
            hit("closed_hat", b + 3.75, 50, .25, -.25)
        if fill:
            for at, piece, v, pan in [(2.5, "high_tom", 84, -.2), (2.75, "high_tom", 92, -.2),
                                      (3, "snare", 100, -.05), (3.25, "low_tom", 90, .22),
                                      (3.5, "low_tom", 98, .22), (3.75, "snare", 110, -.05)]:
                hit(piece, b + at, v, .7, pan)
        if bar % 8 == 0:
            hit("crash", b, 96 if chorus else 84, .34, -.28)

    return dict(kind="bgm", bpm=BPM, length=total, seed=seed, room=.16, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/skyline.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps(result))
