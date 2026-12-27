"""썰물의 종 · Four loop scores for SynthDive. Run python3 -m tidebell.compose.

Timing is in quarter notes. A bare pitch in a melody lasts an eighth,
'pitch:1.5' a dotted quarter, '-' a rest. A bar is checked before scoring it.
The bell call is the same five pitches in four different rhythmic settings.
"""
import argparse
import json
import random
import wave
from pathlib import Path

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.parts import key, name

CALL = "A4 D5 E5 C#5 D5".split()
ROOT = Path(__file__).resolve().parent


def move(pitch, semitones):
    return name(key(pitch) + semitones) if semitones else pitch


def call(*durations):
    assert len(durations) == len(CALL)
    return " ".join(f"{p}:{d}" for p, d in zip(CALL, durations))


def line(score):
    position = 0
    for token in score.split():
        pitch, _, duration = token.partition(":")
        size = float(duration or .5)
        if pitch != "-":
            yield position, pitch, size
        position += size


# Bass and its moving partner, followed by a four-note open voicing.
CHORD = {
    "D":   "D2 A2 F#3 A3 D4 E4",     "D/F#": "F#2 A2 A3 D4 E4 F#4",
    "D/A": "A2 D3 F#3 A3 D4 F#4",   "G":    "G2 D3 G3 B3 D4 A4",
    "G/B": "B2 D3 G3 B3 D4 F#4",    "G/A":  "A2 E3 G3 B3 D4 E4",
    "Gm":  "G2 D3 G3 Bb3 D4 F4",    "Gm6":  "G2 D3 G3 Bb3 D4 E4",
    "A":   "A2 E3 A3 C#4 E4 A4",    "A7":   "A2 E3 G3 A3 C#4 E4",
    "As":  "A2 E3 G3 A3 D4 E4",     "A/C#": "C#3 E3 A3 C#4 E4 A4",
    "Bm":  "B2 F#3 A3 B3 D4 F#4",   "Bm/A": "A2 F#3 F#3 B3 D4 F#4",
    "Em":  "E2 B2 G3 B3 D4 F#4",    "Em/G": "G2 B2 G3 B3 D4 E4",
    "F#m": "F#2 C#3 F#3 A3 C#4 E4", "F#7":  "F#2 C#3 F#3 A#3 C#4 E4",
    "C":   "C3 G2 G3 C4 E4 G4",     "C/E":  "E2 C3 G3 C4 E4 G4",
    "Bb":  "Bb2 F3 F3 Bb3 D4 A4",   "F":    "F2 C3 F3 A3 C4 F4",
    "F/A": "A2 F3 F3 A3 C4 F4",     "Dm":   "D2 A2 F3 A3 D4 F4",
    "Dm/A":"A2 D3 F3 A3 D4 F4",     "Dm/F": "F2 A2 F3 A3 D4 F4",
    "Dm/C":"C3 A2 F3 A3 D4 F4",     "Eb":   "Eb2 Bb2 G3 Bb3 Eb4 G4",
    "Ed":  "E2 Bb2 G3 Bb3 D4 G4",   "A9b":  "A2 E3 G3 Bb3 C#4 E4",
}


class Score:
    def __init__(self, bpm, bar, bars, seed, room, decay, peak):
        self.bar = bar
        self.speed = bpm / 60
        self.rng = random.Random(seed)
        self.data = dict(kind="bgm", length=bars*bar, bpm=bpm, seed=seed, room=room,
                         reverb_seconds=decay, peak_db=peak, parts={}, events=[])
        # A single identifiable instrument. A harp attack, a wooden body and a bell tail.
        self.data["parts"]["tidebell"] = {"layers": [
            dict(voice="harp", pan=-.11, gain=.72, release=.82),
            dict(voice="marimba", pan=.12, gain=.47, octave=-1),
            dict(voice="bell", gain=.124, attack=.004),
        ]}

    def note(self, voice, at, pitch, duration, vel, gain, pan=0, *, late=0, **kw):
        if gain <= 0:
            return
        onset = max(0, at + self.speed*(late + self.rng.uniform(-.004, .004)))
        event = dict(at=round(onset, 5), pitch=pitch, duration=round(duration, 5),
                     gain=round(gain, 5), pan=round(pan, 3), **kw)
        if voice in self.data["parts"]:
            event["part"] = voice
        else:
            event["voice"] = voice
        if vel:
            event["velocity"] = int(vel) + self.rng.randint(-2, 2)
        self.data["events"].append(event)

    def drum(self, at, piece, vel, gain, pan=0, **kw):
        self.data["events"].append(dict(voice="drums", at=round(at, 5), piece=piece,
                                        velocity=vel, gain=gain, pan=pan, **kw))

    def sing(self, start, notes, voice, vel, gain, pan=0, shift=0, gate=.93,
             lead=.023, **kw):
        for offset, pitch, size in line(notes):
            attack = (3 if offset == 0 else 0) + (2 if size >= 1 else -5 if size <= .3 else -2)
            self.note(voice, start+offset, move(pitch, shift), size*gate,
                      vel+attack, gain, pan, late=-lead, **kw)

    def chime(self, start, notes, gain, pan=.18, shift=0):
        for offset, pitch, size in line(notes):
            self.note("tidebell", start+offset, move(pitch, shift), min(2.5, size+1.12),
                      72 if size < 1 else 77, gain, pan)

    def harmony(self, start, pitches, duration, vel, gain, voice="strings", **kw):
        for i, pitch in enumerate(pitches):
            self.note(voice, start, pitch, duration, vel, gain, (-.32, .27, -.13, .39)[i], **kw)


def bars(music, size):
    for measure in music:
        total = sum(float(t.partition(":")[2] or .5) for t in measure.split())
        if total != size:
            raise ValueError(f"Expected {size} beats, got {total}: {measure}")
    return music


# 01 · At the quay. Guitar fingers keep the two big beats of 6/8.
V_CALL = call(.5, .75, .25, .5, 1)
V_A = [
    V_CALL, "B4:1 A4 G4:1 -", "F#4 A4 D5:1 E5 F#5", "E5:1.5 - A4 B4",
    "D5:.75 C#5:.25 B4 F#4 A4:1", "G4 E4:1 B4:1 D5",
    "C#5 B4 G4 A4:1 C#5", "D5:2 -:1",
]
V_B = [
    "F#5:1.5 E5 D5 B4", "C#5:.75 B4:.25 A4 E4:1 F#4",
    "G4:1 B4 E5:1 D5", "C#5:1 A#4 F#4:1 -",
    "B4 D5 F#5:1 E5 D5", "G5:1.5 F#5 E5 D5",
    "Bb4:1 A4 G4:1 E4", "A4:1 B4 C#5:1 -",
]
V_RETURN = V_A[:4] + ["B4:.75 D5:.25 E5 F#5:1 A5", "G5 E5:1 D5 B4 G4",
                      "A4 D5 E5:.75 C#5:.25 A4 C#5", "D5:1.5 -:1.5"]


def village():
    s = Score(96, 3, 32, 17, .31, 1.38, -5.2)
    chords = ("D G D/F# A Bm Em A7 D " "D G/B Bm A G Em A7 D "
              "Bm F#m Em F#7 Bm G Gm6 A7 " "D G D/F# A G Em A7 D").split()
    replies = {1: "-:1.5 D4 F#4 G4", 3: "A4 - E4 F#4 E4:1",
               5: "B3 E4 G4 -:1.5", 7: "-:1 D4 E4 F#4 A4"}
    for i, (chord, melody) in enumerate(zip(chords, bars(V_A + V_A + V_B + V_RETURN, 3))):
        sec, m = divmod(i, 8)
        b = 3*i
        root, fifth, *v = CHORD[chord].split()
        # Trade the tune from one side of the street to the other.
        if sec == 1:
            s.sing(b, melody, "clarinet", 76, .72, .15, -12, gate=.88, lead=.044, release=.23)
            if m in (1, 3, 5, 7):
                s.sing(b, replies[m], "flute", 73, .63, -.22, 12, gate=.82)
        else:
            voice = "oboe" if sec == 2 else "flute"
            s.sing(b, melody, voice, 78 if sec == 2 else 82, .65 if sec == 2 else .87,
                   -.14, gate=.91, release=.205)
            if sec != 2 and m in replies:
                s.sing(b, replies[m], "clarinet", 70, .59, .24, gate=.78, lead=.042)
        if sec == 3 or sec == 0 and m != 0:
            s.sing(b, melody, "piano", 68, .3, .03, gate=.86, lead=0)
        if i in (0, 8, 24):
            s.chime(b, V_CALL, .47 if i == 0 else .37, shift=12)
        if sec == 2 or sec == 3 and m >= 3:
            s.harmony(b, v[:3], 2.84, 56 + 3*(m > 3), .25, release=.5)
        s.note("pizzicato", b, root, .77, 84, .68, .04)
        if m != 7 or sec == 2:
            s.note("pizzicato", b+1.5, fifth, .56, 72, .56, .06)
        # Thumb, two upper fingers, then a tiny brushed upstroke.
        s.note("acoustic_guitar", b+.015, v[0], 1.48, 76, .54, -.31)
        for j in range(2):
            s.note("acoustic_guitar", b+.51+.025*j, v[1+j], .82, 68+j*3, .51, -.3)
        if m == 7 and sec != 2:
            for j, p in enumerate(("A3", "D4", "F#4", "A4")):
                s.note("harp", b+1.5+j*.32, p, 1.04, 68+2*j, .51, .34)
            continue
        s.note("acoustic_guitar", b+1.516, v[1], 1.09, 72, .51, -.29)
        if m % 2 == 0:
            for j, p in enumerate(v[2:]):
                s.note("acoustic_guitar", b+2.02+j*.018, p, .49, 66, .5, -.32)
        else:
            s.note("harp", b+2, v[3], .97, 68, .47, .32)
            s.note("harp", b+2.5, v[2], .69, 63, .46, .35)
        if sec in (1, 3) and m in (0, 2, 4, 6):
            for j, p in enumerate((v[2], v[1], v[2])):
                s.note("marimba", b+1.5+j*.5, p, .34, 62+3*j, .31, .31)
    return s.data


# 02 · The causeway. A long path over moving bass, then the horizon opens out.
F_A = [
    "A4:1 D5:1.5 E5 C#5:1", "D5:2.5 - B4 D5",
    "F#5:1.5 A5 E5:1 D5:1", "G5:2.5 E5 D5 A4",
    "B4:1 F#5:2 E5 D5", "A4:1 B4:1 D5:1.5 B4",
    "G4 A4 B4:1 E5:1.5 D5", "C#5:2 -:1 A4 B4",
]
F_B = [
    "D5:1.5 F#5 B5:1.5 A5", "G5:1.5 F#5 D5:2",
    "E5:1 A4 B4 C#5:1 E5:1", "A5:2.5 - F#5 A5",
    "B5:2 A5 G5 F#5 E5", "D5:1.5 F#5 A5:1 F#5:1",
    "G5:1 D5 F5 E5:1 C5:1", "D5:3 -:1",
]
F_C = [
    "B4:1.5 D5 F#5:1.5 E5", "D5:2 - A4 B4 D5",
    "C#5:1 A4:2 F#4 A4", "B4:3 -:1",
    "G4:1 D5:1.5 B4 G4 B4", "Bb4:1 D5:1 G5:1 F5 D5",
    "E5:1.5 D5 A4:1 B4:1", "C#5:2 -:2",
]
F_END = F_A[:4] + [
    "B4 D5 F#5:1 B5:1.5 A5", "G5:1 D5:1 F#5 E5 D5 B4",
    "C5:1.5 E5 G5:1 E5 D5", "C#5:2 A4:1 -:1",
]


def field():
    s = Score(120, 4, 32, 31, .39, 2.25, -4.9)
    chords = ("D G/B D/F# C Bm G Em A7 " "Bm G A D/F# G D/F# C D "
              "Bm G A/C# Bm Em Gm As A7 " "D G/B D/F# C Bm G C A7").split()
    s.data["parts"]["distant"] = dict(layers=[dict(voice="horn", pan=.12)],
                                      effects=dict(reverb_send=1.7, lowpass=6200))
    melody = bars(F_A + F_B + F_C + F_END, 4)
    for i, (chord, phrase) in enumerate(zip(chords, melody)):
        b = 4*i
        sec, m = divmod(i, 8)
        root, fifth, *v = CHORD[chord].split()
        strong = sec == 3 or sec == 1 and m < 7
        if sec == 0:
            s.sing(b, phrase, "horn", 83, .69, -.11, -12, lead=.035, release=.3)
            s.sing(b, phrase, "strings", 75, .38, -.24, -12, lead=.042, release=.43)
            if m >= 4:
                s.sing(b, phrase, "flute", 71, .44, .19, release=.26)
        elif sec == 2:
            s.sing(b, phrase, "flute", 79, .81, -.2, gate=.95, release=.29)
            s.sing(b, phrase, "piano", 64, .42, .12, lead=0, release=.86)
            if m in (1, 3, 5):
                s.sing(b, ("-:2 G3 B3:1 D4" if m == 1 else
                           "-:1 F#3:1 B3:1.5 A3" if m == 3 else "G3:2 Bb3:1 D4:1"),
                       "clarinet", 68, .52, .18, lead=.044)
        else:
            s.sing(b, phrase, "strings", 89, .68, -.21, gate=.97, lead=.04, release=.32)
            s.sing(b, phrase, "flute", 79, .45, .13, release=.26)
            s.sing(b, phrase, "distant", 82, .48, shift=-12, lead=.037)
            if sec == 3 and m >= 4:
                s.sing(b, phrase, "strings", 78, .34, .25, -12, lead=.039)
        if i in (0, 24):
            s.chime(b, call(1, 1.5, .5, 1, 1), .46, shift=12)
        if i in (7, 15, 23):
            s.chime(b+2, "A4 D5 E5:1", .36)
        # The middle eight take away the tread, leaving wind and water.
        s.harmony(b, v[:3], 3.92, 56 if sec == 2 else 66, .26 if sec == 2 else .31, release=.56)
        s.note("strings", b, root, 3.88, 68 if strong else 62, .43, .12, release=.62)
        if sec == 2:
            for j, p in enumerate((root, fifth, v[0], v[1], v[3], v[2], v[1], fifth)):
                if m in (1, 3, 7) and j in (5, 6):
                    continue
                s.note("harp", b+j*.5, p, 2.3-.14*j, 74-3*(j%3), .63, .28, release=.9)
            if m < 6:
                continue
        else:
            for j, p in enumerate((v[1], v[2], v[3], v[2])):
                s.note("harp", b+(.5, 1, 2.5, 3.5)[j], p, 1.24, 70-3*(j%2), .43, .34)
        # Off-beat chord changes give the strings lift without a marching snare.
        for j, p in enumerate((root, fifth, v[0], fifth, root, v[0], fifth, v[1])):
            if m == 7 and j >= 4:
                break
            if sec == 2 and j % 2:
                continue
            s.note("spiccato", b+j*.5, p, .41, (84, 62, 73, 66, 81, 69, 75, 61)[j],
                   .52 if strong else .42, -.1, release=.2)
        for j in (0, 2):
            s.note("pizzicato", b+j, root if j == 0 else fifth, .75, 85-j*5, .59, .06)
        if m in (0, 4) or strong and m in (2, 6):
            s.note("timpani", b, root, 1.96, 91 if strong else 78, .49, -.19)
            s.drum(b, "kick", 78, .48)
        if strong and m not in (3, 7):
            s.drum(b+2.5, "kick", 66, .37)
            s.note("timpani", b+3.5, fifth, .43, 70, .34, -.19)
        if i in (8, 24):
            s.drum(b, "crash", 67, .22, .32)
        if m == 7 and sec != 1:
            for k, p in enumerate(["A2", "E3", "A3", "C#4", "E4", "A4", "C#5", "E5"]):
                s.note("harp", b+2+k*.25, p, 1.2, 63+3*k, .46, -.28)
            for k in range(8):
                s.note("timpani", b+2+k*.25, "A2", .22, 43+5*k, .28, -.17, release=.27)
    return s.data


# 03 · Five beats under the belfry. Water marks off 3 + 2.
# Each row is a pedal, a pair of sustained shadows, and piano resonance.
D_ROOMS = [
    "D2 A2 E3 D3 A3 E4",    "D2 Bb2 F3 D3 F3 Bb3", "D2 A2 Eb3 C3 G3 Eb4",  "C#2 A2 E3 C#3 G3 D4",
    "D2 A2 E3 D3 F3 A3",    "F2 C3 E3 F3 A3 C4",   "Eb2 Bb2 F3 Eb3 Bb3 D4","D2 A2 E3 D3 A3 F4",
    "Bb2 F3 E4 Bb2 D3 A3",  "G2 D3 Bb3 G3 Bb3 D4", "Eb2 Bb2 A3 Eb3 G3 Bb3","A2 E3 G3 A3 Bb3 E4",
    "D2 A2 F3 D3 A3 E4",    "D2 Bb2 E3 D3 G3 Bb3", "C#2 G2 E3 C#3 A3 E4",  "D2 A2 E3 D3 A3 D4",
]
D_WIND = {
    1: "D4:1.5 A3 Bb3:2 -:1",
    2: "-:1 G3:1.5 F3 Eb3:1.5 -",
    3: "E3:2.5 -:2.5",
    4: "A3:1 D4:1.5 E4 C#4:1 D4:1",
    5: "C4:1 A3:2 - G3 A3 C4",
    6: "D4:2 Eb4 D4 Bb3:1 G3:1",
    7: "A3:3 -:2",
    8: "A4:1.5 F4 D4:1 E4:1.5 -",
    9: "G4:1 A4 Bb4:1.5 D5:1 C5:1",
    10: "Bb4:1 A4:1 G4 Eb4 D4:1.5 -",
    11: "C#4:2.5 -:2.5",
    13: "-:2 G3:1 Bb3:1 A3:1",
    14: "E4:1.5 D4 C#4:1 A3:1 -:1",
}


def dungeon():
    s = Score(75, 5, 16, 53, .53, 4.85, -5.6)
    s.data["parts"]["tidebell"]["effects"] = dict(
        reverb_send=1.65, lowpass=6200, delay=1.5, delay_mix=.28, delay_feedback=.29)
    s.data["parts"]["well"] = dict(layers=[dict(voice="piano", release=2.35)],
                                   effects=dict(lowpass=3100, reverb_send=1.25))
    for i, room in enumerate(D_ROOMS):
        b = i*5
        root, lower, upper, *p = room.split()
        quiet = i in (3, 7, 11, 15)
        swell = 8 <= i <= 11
        s.note("strings", b, root, 2.47 if quiet else 4.98, 66 if swell else 59, .48, .03,
               attack=.32, release=.9)
        s.note("pad", b, lower, 5.7, None, .043, -.24)
        s.note("strings", b+.31, upper, 2.4 if quiet else 4.28, 63 if swell else 52,
               .34 if swell else .22, .28, articulation="tremolo", attack=.46, release=1)
        # Let the silence after each fourth bar belong to the room.
        if i in (0, 4, 8, 12):
            s.note("well", b, root, 3.9, 74, .69, -.13)
            s.note("timpani", b, "D2" if i != 8 else "Bb2", 2.2, 71, .44, .07, release=2)
        if i in (0, 12):
            s.chime(b+.5, call(1, 1.5, 1, 1, 2), .54, -.25, shift=0 if i == 0 else 12)
            s.sing(b+.5, call(1, 1.5, 1, 1, 2), "well", 68, .46, .28, -12,
                   gate=1.45, lead=0)
        if i in D_WIND:
            voice = "flute" if swell else "bassoon" if i < 4 else "clarinet"
            s.sing(b, bars([D_WIND[i]], 5)[0], voice, 69 if swell else 63,
                   .56 if swell else .45, -.15 if swell else .13,
                   lead=.032, gate=.92, release=.55)
        if quiet:
            if i == 11:
                s.chime(b+3.25, "A4 D5 - E5", .42)
            if i == 15:
                s.note("well", b+.16, "A3", 2.1, 56, .49, -.2)
            continue
        for j, pos in enumerate((0, 1.5, 3, 4.5)):
            if (i < 4 or i >= 12) and j in (1, 3):
                continue
            v = (66, 53, 61, 48)[j]
            s.note("well", b+pos, p[(0, 1, 2, 1)[j]], 1.68, v, .57, -.26+.18*j)
            if 4 <= i < 12:
                s.note("marimba", b+pos+.012, p[(1, 2, 1, 0)[j]], .35, v+5, .47, .32)
        if swell:
            s.note("strings", b, lower, 4.94, 71, .46, -.24)
            s.note("strings", b+.43, move(upper, 12), 3.93, 55, .23, .34,
                   articulation="tremolo", attack=.72)
            for j in (0, 1, 2.5, 3, 4):
                s.note("pizzicato", b+j, root if j in (0, 3) else lower,
                       .34, 78 if j in (0, 3) else 65, .51, .06)
        if i in (2, 6, 10, 14):
            s.chime(b+2.5, "A4 D5:1 Eb5:1", .29, .24)
        # Short drops with a bent attack, alternating left and right walls.
        for j, pos in enumerate((.84, 2.71, 4.22) if i%2 else (1.87, 3.68)):
            freq = (1174.66, 1760, 880, 1318.51)[(i+j)%4]
            s.note("sine", b+pos, freq*1.16, .115, None, .012, (-1)**(i+j)*.52,
                   end_pitch=freq, attack=.009)
            s.note("bell", b+pos+.04, freq, .78, None, .016, (-1)**(i+j)*.44, attack=.011)
    return s.data


# 04 · The bronze watch. The bell call now cuts across the low strings.
B_CALL = call(.5, 1, .5, .5, 1.5)
B_A = [
    B_CALL, "- F5:1 E5 D5 A4 C5 D5",
    "Bb4:1 D5 G5:1 F5 E5 D5", "C#5:1.5 A4 E5:1 - E5",
    "F5:1 A5:1.5 G5 F5 E5", "D5:1.5 A4 Bb4 C5 D5 F5",
    "E5:1 G5:1.5 F5 E5 D5", "C#5:1 A4:1 -:1 E5 C#5",
]
B_B = [
    "D5 F5 A5:1.5 G5 F5 D5", "C5:1 G5:2 - E5",
    "D5 F5 Bb5:1.5 A5 F5 E5", "F5:1 A5:1.5 C6 A5 F5",
    "G5:1 D5 Bb4 D5:1 G5 A5", "Bb5:1.5 A5 F5:1 D5:1",
    "G5 F5 E5:1 D5 E5 G5 Bb5", "A5:1.5 E5 C#5:1 -:1",
]
B_C = [
    "D4:1 - A3 D4 - F4 E4", "D4:1.5 -:2.5",
    "Eb4:1 - Bb3 Eb4 - G4 F4", "Eb4:1.5 -:2.5",
    "F4:1 D4:1 A3 C4 D4 F4", "G4:1 D4:1 Bb3 D4 G4 A4",
    "Bb4:1 A4 G4 E4:1 G4 E4", "C#4:2 -:2",
]
B_D = [
    "D5:1.5 F5 Bb5:2", "A5:1.5 G5 E5:1 C5:1",
    "F5:1 C5:1 A4:1.5 C5", "D5:2.5 A4 D5 F5",
    "G5:2 F5:1 D5:1", "Eb5:1 Bb4:1 G5:1.5 F5",
    "E5:1 D5:1 A4:1 D5:1", "C#5:2 - E5 F5 G5",
]
B_E = B_A[:4] + [
    "A5:1.5 G5 F5:1 D5:1", "Bb5:1 A5 G5 F5 D5 C5 Bb4",
    "G4 Bb4 D5 E5 G5:1 E5 D5", "C#5:1.5 A4 -:2",
]


def battle():
    s = Score(160, 4, 40, 67, .27, 1.82, -2.8)
    chords = ("Dm Dm/C Gm A7 Dm Bb Ed A9b "
              "Dm C Bb F Gm Bb Ed A7 "
              "Dm Dm Eb Eb Dm/F Gm Ed A9b "
              "Bb C F/A Dm Gm Eb As A7 "
              "Dm Dm/C Gm A7 Dm/F Bb Ed A9b").split()
    s.data["parts"]["horn_strings"] = dict(
        layers=[dict(voice="horn", pan=.2), dict(voice="strings", pan=-.2, gain=.56)],
        effects=dict(lowpass=5200, reverb_send=1.52))
    music = bars(B_A + B_B + B_C + B_D + B_E, 4)
    for i, (chord, melody) in enumerate(zip(chords, music)):
        sec, m = divmod(i, 8)
        b = i*4
        root, fifth, *v = CHORD[chord].split()
        tutti = sec == 4 or sec == 3 and m < 6
        duel = sec == 2 and m < 4
        fill = m == 7
        if sec in (0, 4):
            s.sing(b, melody, "trumpet", 91, .64, .13, gate=.84, lead=.014)
            s.sing(b, melody, "strings", 88, .57, -.26, lead=.038, release=.27)
            if sec == 4 or m in (0, 4, 6):
                s.sing(b, melody, "horn", 82, .42, .25, -12, lead=.034)
            if m == 0:
                s.chime(b, B_CALL, .58, .07, shift=12)
        elif sec == 2:
            s.sing(b, melody, "trombone", 93, .63, -.14, gate=.8, lead=.027)
            s.sing(b, melody, "horn", 89, .62, .16, gate=.83, lead=.035)
            if m in (1, 3):
                reply = "-:1.5 A4 D5 E5:.25 F5:.25 E5 D5"
                if m == 3:
                    reply = "-:1.5 Bb4 Eb5 F5:.25 G5:.25 F5 Eb5"
                s.sing(b, reply, "flute", 90, .64, -.16, gate=.86)
                s.sing(b, reply, "strings", 87, .62, .22, lead=.032)
                s.chime(b, reply, .4, shift=12)
        else:
            s.sing(b, melody, "strings", 94, .78, -.25, lead=.04, gate=.93, release=.28)
            s.sing(b, melody, "flute", 84, .51, .12)
            if sec == 3:
                s.sing(b, melody, "horn_strings", 91, .58, shift=-12, lead=.036)
                if m in (0, 2, 4):
                    s.chime(b, melody, .31, shift=0)
        if not duel:
            for p in (v[0], v[2]):
                s.note("horn_strings", b, p, 3.65 if not fill else 1.7, 70, .22)
        # Set up a clipped three-three-two pattern, then turn it into straight eighths.
        bass = (root, fifth, root, move(root, 12), fifth, root, fifth, v[0])
        for j, p in enumerate(bass):
            if (fill and j >= 4) or (duel and j in (2, 5, 7)):
                continue
            accent = j in ((0, 2, 4, 6) if sec == 3 else (0, 3, 6))
            s.note("spiccato", b+j*.5, p, .4, 94 if accent else 74, .56, -.19, release=.14)
            if not duel:
                s.note("spiccato", b+j*.5+.016, v[(0, 1, 2, 0, 1, 2, 1, 0)[j]],
                       .32, 82 if accent else 65, .34, .34, release=.16)
            if accent:
                s.note("strings", b+j*.5, root, .43, 91, .53, .14, articulation="staccato")
        if not duel:
            s.note("strings", b, root, 1.93 if fill else 3.8, 80, .43, .07, release=.25)
        brass_hits = (0, 1.5, 3) if sec in (0, 4) else (.5, 2.5) if sec == 1 else (0, 2)
        if duel:
            brass_hits = (0, 1.5) if m % 2 == 0 else (0,)
        for at in brass_hits:
            if fill and at >= 2:
                continue
            long = sec == 3
            s.note("tuba", b+at, root, 1.75 if long else .65, 88, .37, .09)
            if sec != 2:
                s.note("trombone", b+at, v[0], 1.68 if long else .54,
                       83 if tutti else 78, .35, -.15, release=.15)
                if tutti:
                    s.note("horn", b+at, v[2], 1.55 if long else .56, 81, .31, .23)
        # Low drums and short rolls. Pull the kit back for the four-bar dialogue.
        if m in (0, 4) and not duel:
            s.drum(b, "crash", 89 if m == 0 else 73, .27, .33)
        kicks = (0, 1.5, 3) if duel else (0, 1.5, 2, 3.5) if m % 2 else (0, .75, 2, 2.5)
        for pos in kicks:
            if fill and pos >= 2:
                continue
            s.drum(b+pos, "kick", 95 if int(pos) == pos else 74, .78)
        for pos in ((0, 1.5, 3) if m%2==0 else (0, 2.5)):
            if not fill or pos < 2:
                s.note("timpani", b+pos, root, 1, 89 if pos == 0 else 73, .51, -.17, release=.58)
        if not duel:
            for pos in (1, 3):
                if not fill or pos == 1:
                    s.drum(b+pos, "snare", 85 if sec != 3 else 77, .47, -.06)
            for j in range(4 if fill else 8):
                s.drum(b+j*.5, "ride" if sec == 3 else "closed_hat",
                       (65 if j%2 == 0 else 49), .22, .29)
        if fill:
            if sec in (0, 4):
                for j, piece in enumerate(("snare", "snare", "high_tom", "high_tom", "low_tom", "low_tom")):
                    s.drum(b+2+j/3, piece, (72, 63, 78, 67, 84, 79)[j], .48, -.28+j*.1)
                scale = "A3 Bb3 C#4 E4 G4 A4 Bb4 C#5" if sec == 0 else "G5 E5 C#5 Bb4 A4 G4 E4 C#4"
                for j, p in enumerate(scale.split()):
                    s.note("strings", b+2+.25*j, p, .26, 78+2*j, .44, -.2, release=.13)
                    s.note("harp", b+2+.25*j, p, .7, 76+2*j, .47, .17)
                s.drum(b+3.5, "kick", 87, .74)
            elif sec == 1:
                # Cut to the low voices with a pair of unison blows.
                for pos in (2, 2.75):
                    s.drum(b+pos, "low_tom", 90, .59)
                    s.note("trombone", b+pos, "A2", .45, 92, .64, -.18)
            elif sec == 2:
                for j in range(12):
                    s.note("timpani", b+2+j/6, "A2", .16, 48+4*j, .34, .07, release=.19)
                s.chime(b+2, "A4 C#5 E5 A5", .41)
            else:
                s.drum(b+2, "snare_roll", 88, .4, -.07, duration=1.95)
                s.note("horn", b+2, "A3", 1.9, 84, .61, .24)
    return s.data


def one_shot(s, seconds):
    """Convert the quarter-note gesture to seconds, allowing its tail to ring out."""
    result = s.data
    unit = 60 / result.pop("bpm")
    result.update(kind="sfx", length=seconds)
    for event in result["events"]:
        for field in ("at", "duration"):
            if field in event:
                event[field] = round(event[field]*unit, 6)
    return result


def entry():
    # Optional single-bar sting. The fight starts at 1.500 s, under the decay.
    s = Score(160, 4, 1, 73, .29, 1.65, -5.3)
    s.drum(0, "crash", 94, .32, .23)
    for at, p in ((0, "D2"), (1.5, "Bb2"), (2.5, "A2")):
        s.drum(at, "kick", 97, .85)
        s.note("timpani", at, p, 1.05, 96, .52, -.25)
        s.note("trombone", at, move(p, 12), .65, 93, .68, -.12)
        s.note("tuba", at, p, .82, 87, .58, .04)
    s.sing(0, "D5:1 - Bb4:1 A4:1.5", "trumpet", 94, .59, .18, gate=.81)
    s.sing(0, "D5:1 - Bb4:1 A4:1.5", "horn", 90, .61, -.28, -12, gate=.83)
    for j, p in enumerate("A3 D4 E4 F4 G4 A4 Bb4 C#5 E5 F5 G5 A5".split()):
        s.note("spiccato", 1+j/4, p, .27, 79+j, .61, .26, release=.13)
        s.note("harp", 1+j/4, p, .63, 72+j, .56, -.23)
    s.drum(2, "snare_roll", 87, .49, -.06, duration=1.96)
    return one_shot(s, 3.5)


def ending():
    # Concert ending for the listening edit only. The game loops have no cadence glued on.
    s = Score(160, 4, 1, 79, .4, 2.15, -5.6)
    s.drum(0, "kick", 94, .82)
    s.drum(0, "crash", 88, .31, .32)
    s.note("timpani", 0, "D2", 2.4, 96, .52, -.21)
    s.note("tuba", 0, "D2", 1.43, 88, .5)
    s.note("trombone", 0, "A2", 1.4, 85, .49, -.26)
    s.note("trumpet", 0, "D5", 1.4, 87, .56, .12)
    s.harmony(0, ["D3", "A3", "F#4", "D5"], 2.5, 82, .48, release=1.1)
    s.chime(.6, V_CALL, .53, shift=12)
    return one_shot(s, 3.5)


CUES = (
    ("village", "01-village", village),
    ("field", "02-field", field),
    ("dungeon", "03-dungeon", dungeon),
    ("battle", "04-battle", battle),
    ("battle", "04-entry", entry),
    ("", "coda", ending),
)


def read(path):
    with wave.open(str(path), "rb") as fd:
        assert (fd.getframerate(), fd.getnchannels(), fd.getsampwidth()) == (RATE, 2, 2)
        return np.frombuffer(fd.readframes(fd.getnframes()), "<i2").reshape(-1, 2)


def listening_edit(paths, target, lengths):
    # Brief fades belong only to this edit. Leave the game loops intact.
    frames = (sum(lengths) + 5)*RATE
    mix = np.zeros((frames, 2), dtype=np.float32)
    start = 0
    for i, (path, seconds) in enumerate(zip(paths[:4], lengths)):
        if i == 3:
            sting = read(paths[4])
            mix[start:start+len(sting)] += sting
            start += round(1.5*RATE)
        size = seconds*RATE
        part = read(path)[:size].astype(np.float32)
        attack = round(.006*RATE)
        release = round((.04 if i == 3 else .23)*RATE)
        part[:attack] *= np.linspace(0, 1, attack)[:, None]
        part[-release:] *= np.linspace(1, 0, release)[:, None]
        mix[start:start+size] += part
        start += size
    coda = read(paths[5])
    assert start + len(coda) == frames
    mix[start:] += coda
    mix *= min(1, 30500 / np.abs(mix).max())
    with wave.open(str(target), "wb") as out:
        out.setparams((2, 2, RATE, 0, "NONE", ""))
        out.writeframes(np.rint(mix).astype("<i2").tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Base directory for rendered assets")
    root = parser.parse_args().out
    paths = []
    lengths = []
    for folder, title, compose in CUES:
        score = compose()
        wav = root / folder / "output" / (title + ".wav")
        report = render(score, wav)
        if report["loop"]:
            if report["frames"] % RATE:
                raise ValueError(f"{title} must span whole seconds for the listening edit")
            lengths.append(report["frames"] // RATE)
        wav.with_suffix(".json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
        print(title, report["seconds"], "s", report["peak_dbfs"], "dBFS", flush=True)
        paths.append(wav)
    listening_edit(paths, root / "output" / "00-tour.wav", (15, 16, 16, 12))
    listening_edit(paths, root / "output" / "Tidebell.wav", lengths)


if __name__ == "__main__":
    main()
