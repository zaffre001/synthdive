"""hare: a 44-bar J-pop band track in E-flat major, 168 BPM. Timing is in quarter notes.

Written in C major and transposed up a minor third; the last chorus and the outro sit a
semitone higher. The verse (IV - I - V - vi) and the chorus (vi - IV - V - I) share four
chords in a different order. Verse chords change on the beat over a four-on-the-floor
kick; chorus chords arrive an eighth note early over a rock eight-beat.
Sections: head chorus 4, riff 4, A-melo 8, B-melo 4, chorus 8, quiet chorus 4,
last chorus 8, outro 4.
The guitars are the sampled electric guitar: a driven rhythm part on the left (palm mutes
in the second half of the A-melo, strums in the chorus) and a lead on the right (the riff
with recorded bends, tremolo picking over the last chorus).
Run from the repository root:
    python3 hare.py output/hare.wav output/hare.json
"""
import json
import random
import sys
from pathlib import Path

from synthdive import render

BPM = 168
KEY = 3
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


# Slash chords keep the upper voices still while the bass walks by step or semitone.
CHORDS = {
    "F": ("F1", "A3 C4 F4"), "Fadd9": ("F1", "A3 C4 G4"), "F7": ("F1", "A3 C4 Eb4"),
    "C": ("C2", "G3 C4 E4"), "C/E": ("E1", "G3 C4 E4"), "Cm/Eb": ("Eb1", "G3 C4 Eb4"),
    "G": ("G1", "G3 B3 D4"), "G/B": ("B1", "G3 B3 D4"), "G/D": ("D1", "G3 B3 D4"),
    "Am": ("A1", "A3 C4 E4"), "Am7": ("A1", "G3 C4 E4"), "Dm7": ("D1", "A3 C4 F4"),
    "E/G#": ("G#1", "G#3 B3 E4"),
}
CHORDS = {k: (midi(r), [midi(p) for p in v.split()]) for k, (r, v) in CHORDS.items()}

A_CHORDS = [["Fadd9"], ["C/E"], ["G"], ["Am7"], ["Fadd9"], ["C/E"], ["Cm/Eb"], ["G/D"]]
B_CHORDS = [["Dm7"], ["C/E"], ["F"], ["G", "E/G#"]]
CHORUS_CHORDS = [["Am"], ["F"], ["G"], ["C", "G/B"], ["Am"], ["F"], ["G"], ["C"]]
QUIET_CHORDS = [["Am"], ["F"], ["G"], ["C", "F7"]]  # F7 is the dominant of the new key's vi
RIFF_CHORDS = [["F"], ["C"], ["G"], ["Am"]]
OUTRO_CHORDS = [["F"], ["C"], ["G"], ["C"]]

# A-melo: pentatonic, eighth notes with rests, four to five notes a bar.
A_MELO = [
    [(.5, .5, "A4"), (1, .5, "G4"), (1.5, 1, "A4"), (3, .5, "C5"), (3.5, .5, "A4")],
    [(0, 1, "G4"), (1.5, .5, "E4"), (2, .5, "G4"), (2.5, 1, "E4")],
    [(.5, .5, "D4"), (1, .5, "E4"), (1.5, 1, "G4"), (3, .5, "A4"), (3.5, .5, "G4")],
    [(0, 1.5, "E4"), (2.5, .5, "D4"), (3, .5, "E4"), (3.5, .5, "G4")],
    [(0, 1, "A4"), (1.5, .5, "A4"), (2, .5, "C5"), (2.5, 1, "D5")],
    [(.5, .5, "C5"), (1, .5, "A4"), (1.5, 1, "G4"), (3, .5, "E4"), (3.5, .5, "G4")],
    [(0, 1, "G4"), (1.5, .5, "G4"), (2, .5, "Bb4"), (2.5, 1, "C5")],
    [(.5, .5, "B4"), (1, .5, "A4"), (1.5, 1.5, "G4"), (3.5, .5, "A4")],
]
# B-melo: the line climbs with the bass and fills in toward the chorus.
B_MELO = [
    [(0, .5, "F4"), (.5, .5, "A4"), (1, 1, "D5"), (2, .5, "C5"), (2.5, .5, "A4"), (3, 1, "C5")],
    [(0, .5, "G4"), (.5, .5, "C5"), (1, 1, "E5"), (2, .5, "D5"), (2.5, .5, "C5"), (3, 1, "D5")],
    [(0, .5, "A4"), (.5, .5, "C5"), (1, .5, "F5"), (1.5, .5, "E5"), (2, .5, "D5"), (2.5, .5, "C5"),
     (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, 1.5, "D5"), (2, 1.5, "E5")],
]
# Chorus: the hook starts on beat one and runs in unbroken eighth notes with repeated pitches.
CHORUS = [
    [(0, .5, "E5"), (.5, .5, "E5"), (1, .5, "D5"), (1.5, .5, "E5"), (2, .5, "G5"), (2.5, .5, "E5"),
     (3, .5, "D5"), (3.5, .5, "C5")],
    [(0, .5, "D5"), (.5, .5, "C5"), (1, .5, "A4"), (1.5, .5, "C5"), (2, 1, "C5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, .5, "D5"), (.5, .5, "D5"), (1, .5, "E5"), (1.5, .5, "G5"), (2, .5, "G5"), (2.5, .5, "E5"),
     (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, 1.5, "E5"), (1.5, .5, "C5"), (2, 1, "D5"), (3, .5, "D5"), (3.5, .5, "E5")],
    [(0, .5, "G5"), (.5, .5, "G5"), (1, .5, "E5"), (1.5, .5, "G5"), (2, .5, "A5"), (2.5, .5, "G5"),
     (3, .5, "E5"), (3.5, .5, "C5")],
    [(0, .5, "E5"), (.5, .5, "D5"), (1, .5, "C5"), (1.5, .5, "D5"), (2, 1, "E5"), (3, .5, "A5"), (3.5, .5, "G5")],
    [(0, .5, "A5"), (.5, .5, "G5"), (1, .5, "G5"), (1.5, .5, "E5"), (2, .5, "D5"), (2.5, .5, "E5"),
     (3, .5, "G5"), (3.5, .5, "E5")],
    [(0, .5, "E5"), (.5, .5, "D5"), (1, 2.5, "C5")],
]
QUIET = CHORUS[:3] + [[(0, 1.5, "E5"), (1.5, .5, "D5"), (2, 2, "C5")]]
# Riff: a pentatonic guitar line packed into four bars over IV - I - V - vi.
RIFF = [
    [(0, .5, "A4"), (.5, .5, "C5"), (1, .5, "D5"), (1.5, .25, "C5"), (1.75, .25, "D5"), (2, .5, "E5"),
     (2.5, .5, "G5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, .75, "E5"), (.75, .75, "D5"), (1.5, .5, "C5"), (2, .5, "G4"), (2.5, .5, "A4"), (3, .5, "C5"), (3.5, .5, "D5")],
    [(0, .5, "D5"), (.5, .5, "E5"), (1, .5, "G5"), (1.5, .25, "E5"), (1.75, .25, "G5"), (2, .5, "A5"),
     (2.5, .5, "G5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, .75, "E5"), (.75, .75, "C5"), (1.5, .5, "A4"), (2, 2, "E5", 2)],
]
# A fourth value is a recorded bend of that many semitones arriving on the written pitch.
# The takes need about 0.7 s to arrive, so bends sit only on notes of two beats or more.
OUTRO = RIFF[:3] + [[(0, .5, "E5"), (.5, .5, "D5"), (1, 3, "C5", 1)]]
GUIDE = ["E4", "F4", "G4", "G4", "E4", "F4", "G4", "G4"]

# (section, chords, lead line, semitones above KEY)
FORM = [
    ("head", CHORUS_CHORDS[:4], CHORUS[:4], 0),
    ("riff", RIFF_CHORDS, RIFF, 0),
    ("a", A_CHORDS, A_MELO, 0),
    ("b", B_CHORDS, B_MELO, 0),
    ("chorus", CHORUS_CHORDS, CHORUS, 0),
    ("quiet", QUIET_CHORDS, QUIET, 0),
    ("last", CHORUS_CHORDS, CHORUS, 1),
    ("outro", OUTRO_CHORDS, OUTRO, 1),
]


def compose(seed=0):
    rng = random.Random(seed)
    events = []
    bars = [(sec, chords[i], lead[i], i, len(chords), KEY + up) for sec, chords, lead, up in FORM
            for i in range(len(chords))]
    total = 4*len(bars)

    def add(voice, beat, gain, pan=0, late=0, **kw):
        at = (beat + late + rng.uniform(0, .006)) % total
        events.append(dict(voice=voice, at=round(at, 4), gain=gain, pan=pan, **kw))

    def vel(v, spread=4):
        return max(1, min(127, round(v) + rng.randint(-spread, spread)))

    def hit(piece, beat, v, gain, pan=0, late=0):
        add("drums", beat, gain, pan, late, piece=piece, velocity=vel(v))

    def bass(beat, pitch, length, v, gain=.95):
        add("pick_bass", beat, gain, pitch=name(pitch), duration=length, velocity=vel(v), muted=False)

    def strum(beat, tones, gain, length, v, up=False, roll=.008, drive=.5):
        for j, t in enumerate(tones[::-1] if up else tones):
            add("electric_guitar", beat + j*roll, gain, -.38, pitch=name(t), duration=length,
                velocity=vel(v - 2*j, 3), drive=drive)

    def piano(beat, tones, gain, length, v, roll=0):
        for j, t in enumerate(tones):
            add("piano", beat + j*roll, gain, .28, pitch=name(t), duration=length, velocity=vel(v - 2*j))

    def voicing(chord, key):
        root, tones = CHORDS[chord]
        return root + key, [t + key for t in tones]

    for index, (sec, chords, lead, i, count, key) in enumerate(bars):
        b = 4*index
        full = sec in ("chorus", "last")
        dance = sec in ("riff", "outro")
        final = i == count - 1
        ending = sec == "outro" and final
        spans = [(j*4/len(chords), 4/len(chords), *voicing(c, key)) for j, c in enumerate(chords)]
        nxt = bars[(index + 1) % len(bars)]
        push = nxt[0] in ("chorus", "last")  # the next chord lands on the last eighth of this bar
        next_low, next_tones = voicing(nxt[1][0], nxt[5])

        def at_beat(t):
            return next(s for s in spans if s[0] <= t < s[0] + s[1])

        # Lead
        for at, length, pitch, *bend in lead:
            m = midi(pitch) + key
            if dance:
                style = dict(articulation="bend", bend_semitones=bend[0], release=1.2 if ending else .3) if bend else {}
                add("electric_guitar", b + at, .9 if bend else .65, .3, pitch=name(m - 12 - (bend[0] if bend else 0)),
                    duration=max(.3, length), velocity=vel(100, 3), drive=.55, **style)
                add("bell", b + at, .14, .1, pitch=name(m), duration=max(.5, length))
                continue
            soft = sec in ("head", "quiet")
            add("pluck", b + at, .32 if soft else .42, -.05, pitch=name(m), duration=max(.38, length))
            add("triangle", b + at, .1 if soft else .08, .08, pitch=name(m), duration=max(.2, length*.9), attack=.01)
            if sec == "last":
                add("bell", b + at, .07, -.3, pitch=name(m + 12), duration=max(.5, length))

        # Bass
        if ending:
            bass(b, spans[0][2], 3.6, 96)
        elif dance or sec == "a":
            # Octave eighths: root on the beat, octave on the off-beat.
            for k in range(8):
                low = at_beat(k*.5)[2]
                high = low + 12 if low + 12 <= 48 else low
                loud = 90 if dance else 80
                bass(b + k*.5, high if k % 2 else low, .42, loud - (12 if k % 2 else 0))
        elif sec == "b":
            if i < 2:
                bass(b, spans[0][2], 3.7, 84)
            else:
                for k in range(7 if final else 8):
                    bass(b + k*.5, at_beat(k*.5)[2], .44, 78 + 3*k)
        elif full:
            for k in range(1, 7):
                bass(b + k*.5, at_beat(k*.5)[2], .44, 90 if k % 2 == 0 else 82)
            if not push:
                bass(b + 3.5, spans[-1][2], .44, 82)
        elif sec == "quiet":
            for start, span, low, tones in spans:
                bass(b + start, low, span*.95 - (.5 if final and start else 0), 70, .85)
        if push:
            bass(b + 3.5, next_low, .95, 98)

        # Guitar
        if sec == "a" and i >= 4:
            # Palm-muted eighths an octave above the bass line.
            for k in range(8):
                add("electric_guitar", b + k*.5, .6, -.38, pitch=name(at_beat(k*.5)[2] + 12), duration=.32,
                    velocity=vel(96 if k % 2 == 0 else 82, 3), articulation="palm_mute", release=.03, drive=.65)
        elif sec == "b":
            for start, span, low, tones in spans:
                strum(b + start, tones + [tones[0] + 12], .4, span*.95 - (.5 if final and start else 0),
                      78 + 4*i, roll=.02, drive=.3)
        elif full:
            for k in range(2, 7):
                tones = at_beat(k*.5)[3]
                strum(b + k*.5, tones + [tones[0] + 12], .3, .42, 80 if k % 2 == 0 else 70, up=k % 2 == 1)
        elif sec == "quiet":
            for start, span, low, tones in spans:
                strum(b + start, tones + [tones[0] + 12], .45, span*.95 - (.5 if final and start else 0),
                      72, roll=.03, drive=.1)
        if push:
            strum(b + 3.5, next_tones + [next_tones[0] + 12], .38, .95, 92)

        # Piano
        if sec == "head":
            for start, span, low, tones in spans:
                piano(b + start, [low + 24] + tones, .65, span*.95, 66, roll=.03)
        elif ending:
            piano(b, [spans[0][2] + 24] + spans[0][3], .6, 3.6, 84, roll=.02)
        elif dance:
            for at in (.5, 1.5, 2.5, 3.5):
                piano(b + at, at_beat(at)[3], .55, .3, 76)
        elif sec == "a":
            piano(b, spans[0][3], .6, 1.0, 62)
            for at in (1.5, 2.5, 3.5):
                piano(b + at, spans[0][3], .6, .3, 60)
        elif sec == "b":
            for k in range(7 if final else 8):
                piano(b + k*.5, at_beat(k*.5)[3], .42, .4, 58 + 6*i + (4 if k % 2 == 0 else 0))
        elif full:
            for at, length in ((1.5, .45), (2.5, .9)):
                tones = at_beat(at)[3]
                piano(b + at, [tones[0] + 12] + tones[1:], .52, length, 76)
        if push:
            piano(b + 3.5, [next_tones[0] + 12] + next_tones[1:], .52, 1.9, 84)

        # Strings
        if full:
            g = midi(GUIDE[i]) + key
            for octave, gain in ((12, .42), (0, .34)):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=3.85, velocity=vel(72, 3), attack=.06)
            if sec == "last":
                add("electric_guitar", b, .5, .3, pitch=name(g + 12), duration=3.85, velocity=vel(92, 3),
                    articulation="tremolo_picking", drive=.5)
        elif sec == "b":
            g = midi(("D4", "E4", "F4", "G4")[i]) + key
            for octave, gain in ((0, .42), (12, .3)):
                add("strings", b, gain, .3, pitch=name(g + octave), duration=3.9, velocity=vel(62 + 6*i, 3), attack=.08)

        # Drums: each section has its own beat.
        if sec == "head":
            if final:
                for at, piece, v, pan in [(2, "snare", 80, -.05), (2.5, "snare", 90, -.05), (3, "high_tom", 96, -.2),
                                          (3.25, "high_tom", 90, -.2), (3.5, "low_tom", 102, .22),
                                          (3.75, "snare", 110, -.05)]:
                    hit(piece, b + at, v, .72, pan)
        elif ending:
            hit("kick", b, 104, 1.25)
            hit("crash", b, 100, .36, -.28)
        elif dance:
            # Four-on-the-floor with the open hat on every off-beat.
            fill = final
            for at in range(4):
                hit("kick", b + at, 102 if at == 0 else 92, 1.25)
            for at in (1, 3):
                hit("snare", b + at, 104, .8, -.05, late=.01)
            for at in (.5, 1.5, 2.5, 3.5):
                if not (fill and at == 3.5):
                    hit("open_hat", b + at, 76, .24, -.25)
            if fill:
                hit("snare", b + 3.5, 100, .72, -.05)
                hit("snare", b + 3.75, 108, .72, -.05)
            if i == 0:
                hit("crash", b, 100, .36, -.28)
        elif sec == "a":
            # Same kick, tighter: closed hat on the off-beats, guitar out.
            for at in range(4):
                hit("kick", b + at, 94 if at == 0 else 84, 1.25)
            for at in (1, 3):
                if i < 4:
                    hit("cross_stick", b + at, 86, .7, -.05, late=.01)
                else:
                    hit("snare", b + at, 90, .7, -.05, late=.01)
            for at in (.5, 1.5, 2.5, 3.5):
                hit("closed_hat", b + at, 72, .26, -.25)
            if final:
                hit("snare", b + 3.5, 96, .72, -.05)
        elif sec == "b":
            if i < 2:
                # Half-time: the backbeat moves to beat three.
                hit("kick", b, 96, 1.2)
                hit("kick", b + 2.5, 84, 1.2)
                hit("snare", b + 2, 98, .78, -.05, late=.01)
                for j in range(8):
                    hit("closed_hat", b + j*.5, 70 if j % 2 == 0 else 54, .26, -.25)
            else:
                for at in range(4):
                    hit("kick", b + at, 96, 1.25)
                for k in range(8 if i == 2 else 6):
                    hit("snare", b + k*.5, 58 + 5*k + 12*(i - 2), .7, -.05)
                if final:
                    hit("snare", b + 3.25, 100, .74, -.05)
        elif full:
            # Rock eight-beat; the ride replaces the hat in the second half.
            for at in (0, 1.5, 2):
                hit("kick", b + at, 104 if at == 0 else 92, 1.25)
            fill = final
            for at in (1, 3):
                hit("snare", b + at, 106, .8, -.05, late=.01)
            for j in range(8):
                if fill and j >= 6:
                    break
                if push and j == 7:
                    continue
                if i < 4:
                    hit("closed_hat", b + j*.5, 72 if j % 2 == 0 else 56, .25, -.25)
                else:
                    hit("ride", b + j*.5, 78 if j % 2 == 0 else 60, .24, .25)
            if fill:
                for at, piece, v, pan in [(3.25, "high_tom", 94, -.2), (3.5, "low_tom", 100, .22),
                                          (3.75, "snare", 110, -.05)]:
                    hit(piece, b + at, v, .72, pan)
        elif sec == "quiet":
            if i == 0:
                hit("crash", b, 84, .3, -.28)
            if i >= 2:
                for at in range(4):
                    hit("kick", b + at, 80 + 6*(i - 2) + 2*at, 1.15)
            if final:
                for k in range(6):
                    hit("snare", b + k*.5, 60 + 7*k, .72, -.05)
                hit("snare", b + 3.25, 104, .74, -.05)
        if push:
            # The whole band hits the early chord together.
            hit("kick", b + 3.5, 100, 1.25)
            if nxt[3] in (0, 4):
                hit("crash", b + 3.5, 100, .36, -.28)
            else:
                hit("open_hat", b + 3.5, 82, .25, -.25)

    return dict(kind="bgm", bpm=BPM, length=total, seed=seed, room=.14, events=events)


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/hare.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    print(json.dumps({**result, "events": len(score["events"])}))
