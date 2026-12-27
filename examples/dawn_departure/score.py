"""Dawn Departure • a one-shot game cinematic in song form for orchestra and SATB.

6/8 with two pulses per bar, written as three quarter-note beats. B flat major,
with the last chorus a tone higher in C. Count bars and beats from zero. The
tempo changes by bar, so the parts are written in beats and converted to
seconds at the end. Attack and release times are always seconds.

    python3 -m examples.dawn_departure.score
"""
import json
import random
from pathlib import Path

import numpy as np

from synthdive import engrave, render
from synthdive.audio import RATE, export
from synthdive.choir import SECTIONS
from synthdive.engine import mix_project

HERE = Path(__file__).resolve().parent
OUT = HERE/"output"
BAR = 3
LEAD_IN = .7
TAIL = 5.6

# Section, first bar, bars.
FORM = (
    ("intro", 0, 4), ("verse 1", 4, 8), ("pre-chorus 1", 12, 4), ("chorus 1", 16, 8),
    ("verse 2", 24, 6), ("pre-chorus 2", 30, 2), ("chorus 2", 32, 8),
    ("bridge", 40, 8), ("final chorus", 48, 8), ("outro", 56, 4),
)
BARS = 60
# Quarter notes per minute in each bar. The choruses push forward, the bridge
# broadens, and the last chorus is slower than the first two.
TEMPO = (
    90, 90, 92, 94,
    98, 98, 98, 98, 98, 98, 98, 98,
    100, 101, 102, 103,
    104, 104, 104, 104, 104, 104, 104, 102,
    102, 102, 102, 102, 102, 102,
    104, 104,
    105, 105, 105, 105, 105, 105, 105, 94,
    86, 86, 86, 84, 88, 90, 90, 80,
    100, 100, 100, 100, 100, 100, 100, 96,
    92, 86, 78, 78,
)
STARTS = [0.0]
for _bpm in TEMPO:
    STARTS.append(STARTS[-1]+BAR*60/_bpm)


def clock(beat):
    """Seconds from the start of the file to a beat."""
    bar = max(0, min(int(beat//BAR), BARS-1))
    return LEAD_IN+STARTS[bar]+(beat-bar*BAR)*60/TEMPO[bar]


NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(note):
    accidental = note[1:-1]
    return 12*(int(note[-1])+1)+STEPS[note[0]]+{"": 0, "#": 1, "b": -1}[accidental]


def shift(note, semitones):
    m = midi(note)+semitones
    return NAMES[m % 12]+str(m//12-1)


def up(note, octaves=1):
    return shift(note, 12*octaves)


def tokens(text):
    """Pitch or None, beats and accent for each note of a written line."""
    for token in text.replace("|", " ").split():
        p, _, beats = token.partition("/")
        accent = 7 if p.endswith("!") else -7 if p.endswith("~") else 0
        yield (None if p == "." else p.rstrip("!~")), float(beats or .5), accent


def tr(text, semitones):
    out = []
    for token in text.replace("|", " ").split():
        p, _, beats = token.partition("/")
        mark = p[len(p.rstrip("!~")):]
        p = p.rstrip("!~")
        out.append((p if p == "." else shift(p, semitones))+mark+"/"+(beats or ".5"))
    return " ".join(out)


# The two ideas. The verse rests on the downbeat and lilts in the second pulse.
# The chorus leaps a sixth from an upbeat and ties its high note over the bar.
VERSE = ("D4/1.5 D4/.75 Eb4/.25 G4/.5 F4/1.5 ./1.5 | D4/1.5 D4/.75 Eb4/.25 G4/.5 A4/1.5 G4/.5 F4/1 | "
         "Bb4/1.5 Bb4/.75 A4/.25 G4/.5 F4/1.5 D4/1 F4/.5 | G4/1.5 F4/.75 Eb4/.25 D4/.5 C4/2.5 ./.5")
VERSE_2 = ("D5/1.5 D5/.75 Eb5/.25 G5/.5 F5/1.5 ./1.5 | D5/1.5 D5/.75 Eb5/.25 G5/.5 A5/1.5 G5/.5 F5/1 | "
           "Bb5/1.5 Bb5/.75 A5/.25 G5/.5 F5/1.5 G5/.5 A5/1")
PRE = "Eb4/1 G4/.5 Bb4/1.5 | F4/1 Bb4/.5 D5/1.5 | G4/1 Bb4/1 Eb5/1"
PRE_2 = "D5/1 Eb5/1 F5/1 | G5/1.5 Eb5/1"
# Seven bars. Each chorus ends differently on the eighth.
CHORUS = ("D5!/1.5 C5/.5 Bb4/1 | C5/1 D5/.5 F5/3 D5/.5 Bb4/1 | Bb4/1 G4/.5 C5/1 E5/.5 | "
          "G5!/1.5 F5/.5 D5/1 | Db5/1.5 Bb4/.5 Db5/1 | Eb5/1.5 C5/.5 Eb5/1")
BRIDGE = ("G5/1.5 G5/.75 F5/.25 D5/.5 C5/1.5 ./1.5 | Eb5/1.5 Eb5/.75 D5/.25 Bb4/.5 A4/1.5 ./.5 F#5/.5 A5/.5 | "
          "G5/1.5 F5/.5 Eb5/.5 D5/.5 C5/1.5 ./.5 A5/.5 Bb5/.5 | C6/3 B5/1.5 D6/1 ./.5")
TAG = "Ab5/1.5 Eb5/.5 Ab5/1 | Bb5/1.5 F5/.5 Bb5/1"

# Bass, then three inner notes from low to high.
CHORDS = {
    "Bb5": "Bb1 F3 Bb3 F4", "Eb/Bb": "Bb1 G3 Bb3 Eb4", "Bb": "Bb1 F3 Bb3 D4",
    "Eb7M": "Eb2 G3 Bb3 D4", "Bb/D": "D2 F3 Bb3 D4", "F": "F2 A3 C4 F4",
    "Fsus": "F2 Bb3 C4 F4", "F7": "F2 A3 C4 Eb4", "Gm": "G2 G3 Bb3 D4",
    "Gm7": "G1 F3 Bb3 D4", "Bb/F": "F2 F3 Bb3 D4", "Eb": "Eb2 G3 Bb3 Eb4",
    "Cm7": "C2 G3 Bb3 Eb4", "Dm/A": "A1 F3 A3 D4", "C/E": "E2 G3 C4 E4",
    "Gb": "Gb2 Gb3 Bb3 Db4", "Ab": "Ab2 Ab3 C4 Eb4", "Dm7": "D2 F3 A3 C4",
    "D": "D2 F#3 A3 D4", "Gsus": "G1 G3 C4 D4", "G": "G1 G3 B3 D4",
    "C": "C2 G3 C4 E4", "Em/B": "B1 G3 B3 E4", "Am7": "A1 G3 C4 E4",
    "D/F#": "F#2 A3 D4 F#4", "C/G": "G2 G3 C4 E4", "Bb'": "Bb2 Bb3 D4 F4",
}
# One or two chords per bar. Two chords change on the second pulse.
HARMONY = (
    "Bb5", "Bb5", "Eb/Bb", "Bb",
    "Eb7M", "Bb/D", "Eb7M", "F", "Gm", "Bb/F", "Eb", "Fsus F",
    "Cm7", "Bb/D", "Eb", "Fsus F",
    "Bb", "Dm/A", "Gm7", "Eb C/E", "Bb/F", "Gb", "Ab", "Bb",
    "Gm", "Bb/F", "Eb7M", "Dm7", "Cm7", "F",
    "Gm7", "F7",
    "Bb", "Dm/A", "Gm7", "Eb C/E", "Bb/F", "Gb", "Ab", "Gm7",
    "Eb7M", "Dm7", "Cm7", "D", "Eb", "F", "Gsus", "G",
    "C", "Em/B", "Am7", "F D/F#", "C/G", "Ab", "Bb'", "C",
    "Ab", "Bb'", "C", "C",
)


def chord(bar, beat=0):
    names = HARMONY[bar].split()
    return CHORDS[names[0 if beat < 1.5 else -1]].split()


def changes(bar):
    return (0, 1.5) if " " in HARMONY[bar] else (0,)


def timp(note):
    """The same pitch class on one of the five drums, D2 to C#3."""
    m = midi(note) % 12
    return NAMES[m]+("3" if m < 2 else "2")


# Voice, stereo seat, balance, lead time in seconds, usual bowing or tonguing.
DESKS = {
    "vn": ("violin_section", -.5, .99, .053, "vibrato"),
    "va": ("viola_section", .2, .84, .037, "vibrato"),
    "vc": ("cello_section", .36, 1.04, .04, "vibrato"),
    "cb": ("solo_contrabass", .14, .86, .037, "vibrato"),
    "solo": ("solo_violin", -.15, .75, .044, "vibrato"),
    "hn": ("horn", -.26, .77, .042, "legato"),
    "hn2": ("horn", .12, .52, .044, "legato"),
    "tp": ("trumpet", .27, .55, .018, "legato"),
    "tb": ("trombone", .38, .55, .033, "legato"),
    "tu": ("tuba", -.09, .56, .044, "legato"),
    "fl": ("flute", -.2, .6, .03, None),
    "ob": ("oboe", .06, .62, .02, None),
    "cl": ("clarinet", .22, .6, .03, None),
    "far": ("far_horn", -.3, .8, .04, None),
    "harp": ("harp", -.42, .8, 0, None),
    "bell": ("tubular_bells", .32, .6, 0, "hit"),
    "dr": ("timpani", -.1, 1.4, .005, "hit"),
    "bd": ("concert_bass_drum", .04, 1.02, .006, "hit"),
    "cy": ("orchestral_cymbal", .5, .46, .006, "clash"),
}
BRASS = ("hn", "hn2", "tp", "tb", "tu")
PARTS = {"far_horn": {"layers": [{"voice": "muted_horn"}],
                      "effects": {"reverb_send": 2.4, "lowpass": 4500}}}
TONE_TRIM = {None: 1, "pp": .84, "messa": 1.08, "forte": .98}


class Score:
    def __init__(self):
        self.events = []
        self.rng = random.Random(58)

    def play(self, desk, t, pitch, beats, v, style="usual", level=1, tail=None, attack=None):
        voice, pan, gain, lead, usual = DESKS[desk]
        if style == "usual":
            style = usual
        if desk == "cb" and style == "vibrato" and pitch and midi(pitch) < 30:
            style = "sustain"
        connected = style == "legato"
        start = clock(t)
        seconds = clock(t+beats)-start
        if tail is None:
            if style in ("spiccato", "staccato", "pizzicato"):
                tail = .15 if seconds < .15 else .24
            elif desk in BRASS:
                tail = .23 if seconds < .6 else .38
            else:
                tail = .24 if seconds < .4 else .42 if seconds < 1 else .58
        jitter = 0 if connected else self.rng.uniform(-.006, .006)
        e = {"part" if voice in PARTS else "voice": voice,
             "at": round(max(0, start-lead+jitter), 4), "duration": round(seconds, 4),
             "pan": round(pan+self.rng.uniform(-.024, .024), 3), "release": tail,
             "gain": round(gain*level, 4), "velocity": max(1, min(127, v+self.rng.randint(-2, 2)))}
        if pitch:
            e["pitch"] = pitch
        if style:
            e["articulation"] = style
        if connected:
            e["line"] = desk
        if attack:
            e["attack"] = attack
        self.events.append(e)

    def line(self, desk, bar, text, v, level=1, style="usual"):
        """A written line. Bare notes last an eighth, dots are rests, bars are optional."""
        usual = DESKS[desk][4] if style == "usual" else style
        t = start = bar*BAR
        for p, d, accent in tokens(text):
            if p:
                dynamic = v[min(int((t-start+1e-6)//BAR), len(v)-1)] if isinstance(v, tuple) else v
                gate = d if usual == "legato" else d-.06 if d >= 1 else d*.92
                self.play(desk, t, p, gate, dynamic+accent, style, level)
            t += d
        if (t-start) % BAR:
            raise ValueError(f"The {desk} line from bar {bar} has {t-start} beats")

    def sing(self, t, d, vowel, notes, v, level=1, tones=None):
        """Bass, tenor, alto and soprano from left to right. Dots are silent."""
        if not isinstance(tones, tuple):
            tones = (tones,)*4
        start = clock(t)
        seconds = clock(t+d)-start
        for i, pitch in enumerate(notes.split()):
            if pitch == ".":
                continue
            tone = tones[i]
            self.events.append(dict(
                voice=SECTIONS[i]+("_"+tone if tone else ""), pitch=pitch, articulation=vowel,
                at=round(start-.06+self.rng.uniform(-.011, .011), 4), duration=round(seconds, 4),
                velocity=max(1, min(127, v+self.rng.randint(-3, 3))),
                gain=round((1.1, .94, .84, .8)[i]*level*TONE_TRIM[tone], 4),
                pan=(.15, -.25, .33, -.38)[i],
                attack=.022 if seconds < .4 else .055,
                release=.19 if seconds < .4 else .38 if seconds < .9 else .61))

    def breath(self, t, left=True):
        self.events.append(dict(voice="choir_breath", at=round(clock(t)-.46, 4), gain=.095,
                                pan=-.32 if left else .34))

    def low(self, t, d, pitches, v, scale=1):
        for desk, p in zip(("tu", "tb", "hn2"), pitches.split()):
            if p != ".":
                short = d <= .56
                self.play(desk, t, p, d, v, "staccato" if short else "usual", scale*(.85 if short else 1))

    def strike(self, t, pitch, v, gate=.85):
        self.play("dr", t, pitch, gate, v, "hit", tail=.62 if gate >= .65 else .29)

    def swell(self, end, beats, pitch, v, cymbal=False):
        self.play("dr", end-beats, pitch, beats, v, "crescendo", .77, .93)
        if cymbal:
            self.play("cy", end-beats, None, beats, v-7, "crescendo", .87, 2.1)

    def crash(self, t, v, ring=False):
        self.play("bd", t, None, 1.35 if ring else .74, v, "hit", 1, 1.1)
        if ring:
            self.play("cy", t, None, 2.8, v-7, "clash", 1, 2.85)

    def bell(self, t, pitch, v):
        self.play("bell", t, pitch, 2.5, v, "hit", 1, 1.8)

    def wave(self, bar, v, high=False):
        """Six harp eighths that follow the harmony."""
        for j in range(6):
            b, i1, i2, i3 = chord(bar, j/2)
            p = ((b, i2, i3, up(i1), i3, i2) if high else (b, i1, i2, i3, i2, i1))[j]
            if midi(p) < 33:
                p = up(p)
            self.play("harp", bar*BAR+j/2, p, .6, v+(0, -12, -9, -4, -10, -13)[j], None, 1, .6)


def intro(s):
    # A fifth with no third. The harp hints at the verse, a far horn at the chorus.
    s.play("cb", 0, "Bb1", 11.6, 58, "sustain", 1.1, .9)
    s.play("vc", 0, "Bb2", 8.8, 54, "tremolo", 1, .6)
    s.play("va", 3, "F3", 8.6, 52, "tremolo", .95, .6)
    s.bell(0, "F5", 76)
    s.bell(6, "D5", 68)
    for x, p, v in ((4.5, "D5", 64), (5.25, "Eb5", 52), (5.5, "G5", 60), (6, "F5", 70)):
        s.play("harp", x, p, 1.2, v+8, "harmonic", 1.2, 1.4)
    s.sing(6, 2.8, "u", ". . Eb4 G4", 76, 1.15, "pp")
    s.sing(9, 2.6, "u", ". . D4 F4", 80, 1.15, "pp")
    s.line("far", 2, "./2.5 F4/.5 D5/1.5 C5/.5 Bb4/1", 82, 1.3)
    s.line("vc", 3, "./1.5 Bb2/.5 C3/.5 D3/.5", 60)


def verse_1(s):
    s.line("hn", 4, VERSE, (80, 82, 84, 86, 90, 86, 84, 78), 1.05)
    # The clarinet takes the lilt while the horn rests.
    s.line("cl", 5, "./1.5 F4/.75 G4/.25 Bb4/.5", 66, .8)
    for b in range(4, 12):
        v = 60+(b-4)*2
        for x in changes(b):
            bass = chord(b, x)[0]
            s.play("vc", b*BAR+x, up(bass), 2.9 if x == 0 and len(changes(b)) == 1 else 1.42, v, "vibrato", .85)
        s.play("cb", b*BAR, chord(b)[0], .6, v+6, "pizzicato", .95)
        s.wave(b, 62+(4 if b >= 8 else 0), b >= 8)
    s.line("va", 8, "D4/3 D4/3 Eb4/3 Bb3/1.5 A3/1.5", 58, .8)


def pre_1(s):
    # A rising bass. The violins climb to F and hold it for the upbeat.
    s.line("vn", 12, PRE, (80, 86, 94))
    s.line("va", 12, tr(PRE, -12), (76, 82, 90), .85)
    s.play("vn", 45, "F5", 2.35, 96, "tremolo", .9, .2, .12)
    s.play("va", 45, "C5", 2.35, 92, "tremolo", .8, .2, .12)
    s.play("vn", 47.5, "F4", .46, 100)
    for b, v in ((12, 72), (13, 80)):
        s.play("vc", b*BAR, up(chord(b)[0]), 2.9, v)
        s.play("cb", b*BAR, chord(b)[0], 2.9, v-4)
        s.wave(b, 70, True)
    for x in range(3):
        s.play("vc", 42+x, "Eb3", .9, 88+x*3)
        s.play("cb", 42+x, "Eb2", .9, 84+x*3)
        s.play("harp", 42+x, ("G3", "Bb3", "Eb4")[x], 1, 76)
        s.play("harp", 42+x, ("Eb4", "G4", "Bb4")[x], 1, 70)
    s.play("vc", 45, "F3", 2.9, 98)
    s.play("cb", 45, "F2", 2.9, 94)
    s.line("hn", 12, "G3/3 Bb3/3 Bb3/3 C4/2.5 F3/.5", (70, 76, 84, 92))
    s.line("hn2", 12, "Eb3/3 F3/3 G3/3 A3/3", (66, 72, 80, 88), .9)
    s.line("tb", 14, "Eb3/3 F3/3", (82, 90), .85)
    s.play("tu", 45, "F2", 2.9, 88)
    s.strike(42, "Eb2", 84)
    s.swell(48, 3, "F2", 98, True)


def tutti(s, first, bars, big, v=100):
    """Moving violas, basses, low brass and timpani under a chorus."""
    for b in range(first, first+bars):
        t = b*BAR
        single = len(changes(b)) == 1
        for j in range(6):
            _, i1, i2, i3 = chord(b, j/2)
            s.play("va", t+j/2, (i1, i2, i3, i1, i2, i3)[j], .3,
                   v-8+(6, -12, -7, 2, -12, -7)[j], "spiccato", .86)
        for x in changes(b):
            root, i1, _, i3 = chord(b, x)
            d = 2.9 if single else 1.42
            if big:
                s.play("cb", t+x, root, d, v-4, "vibrato", .95)
            else:
                s.play("vc", t+x, up(root), d, v-4, "vibrato")
                s.play("cb", t+x, root, .7, v-(8 if x else 0), "spiccato")
            if big and single:
                s.low(t, 1.3, f"{root} {i1} {i3}", v+4)
                s.low(t+1.5, 1.25, f"{root} {i1} {i3}", v-2)
            else:
                s.low(t+x, d-.15, f"{root} {i1} {i3}", v, 1 if big else .8)
        if big:
            # A long-short gallop in the cellos.
            for k, x in enumerate((0, 1, 1.5, 2.5)):
                root, i1 = chord(b, x)[:2]
                s.play("vc", t+x, i1 if k % 2 else up(root), .32, v+(4, -10, 0, -8)[k], "spiccato", 1.04)
        hits = ((0, 112), (1, 84), (1.5, 98), (2, 86), (2.5, 92)) if big else ((0, 108), (1.5, 88), (2.5, 82))
        for x, vel in hits:
            s.strike(t+x, timp(chord(b, x)[0]), vel+v-100, 1.1 if x == 0 else .5)


# Bar of the chorus, beat, length, vowel, then bass, tenor, alto and soprano.
CHORUS_CHOIR = (
    (0, 0, 2.75, "wa", "Bb2 F3 D4 Bb4"), (1, 0, 2.75, "o", "A2 F3 D4 A4"),
    (2, 0, 2.75, "a", "G2 F3 D4 Bb4"), (3, 0, 1.35, "o", "Eb3 G3 Eb4 Bb4"),
    (3, 1.5, 1.3, "a", "E3 G3 E4 C5"), (4, 0, 2.75, "wa", "F3 Bb3 F4 D5"),
    (5, 0, 2.75, "o", "Gb2 Db4 Bb4 Db5"), (6, 0, 2.75, "a", "Ab2 Eb4 Ab4 C5"),
)


def chorus_1(s):
    # Violins and a horn an octave below. The choir holds one chord per bar.
    vs = (96, 94, 98, 96, 102, 98, 100, 104)
    s.line("vn", 16, CHORUS+" | F5/3", vs, 1.12)
    s.line("hn", 16, tr(CHORUS, -12)+" | F4/3", vs, 1.1)
    tutti(s, 16, 8, False, 96)
    s.breath(48)
    for b, x, d, vowel, notes in CHORUS_CHOIR:
        s.sing((16+b)*BAR+x, d, vowel, notes, 96, .82)
    s.sing(69, 2.8, "wa", "Bb2 F4 Bb4 D5", 100, .86)
    s.crash(48, 108, True)
    s.crash(60, 98)
    s.swell(69, 1.5, "Bb2", 96)
    s.crash(69, 106, True)
    # The trumpet repeats the leap alone over the held F.
    s.line("tp", 23, "./1 F4/.5 D5/1.5", 88, .8)


def verse_2(s):
    # The same tune an octave higher over a falling bass, two bars shorter.
    s.line("ob", 24, VERSE_2, (84, 82, 86, 88, 92, 90), 1.25)
    s.line("fl", 28, "Bb5/1.5 Bb5/.75 A5/.25 G5/.5 F5/1.5 G5/.5 A5/1", (80, 84), .85)
    s.line("cl", 25, "./1.5 F4/.75 G4/.25 Bb4/.5", 70, 1)
    s.line("cl", 28, "D5/1.5 D5/.75 C5/.25 Bb4/.5 A4/1.5 Bb4/.5 C5/1", (76, 80), 1)
    for b in range(24, 30):
        t = b*BAR
        root, i1, i2, i3 = chord(b)
        for j in range(6):
            s.play("va", t+j/2, (i1, i2, i3, i1, i2, i3)[j], .3, 72+(6, -12, -7, 2, -12, -7)[j], "spiccato", .8)
        s.play("vc", t, up(root), .6, 82, "pizzicato")
        s.play("vc", t+1.5, i1, .6, 72, "pizzicato")
        s.play("cb", t, root, .6, 80, "pizzicato", .95)
        for p in (i1, i2, i3):
            s.play("harp", t, p, 1.3, 66, None, 1, .8)
        s.play("harp", t+1.5, up(i3), 1.2, 60, None, 1, .8)
        if b % 2 == 0:
            s.strike(t, timp(root), 62, .7)
    for b, notes in ((26, "Eb3 Bb3 . ."), (27, "D3 A3 . ."), (28, "C3 Bb3 . .")):
        s.sing(b*BAR, 2.85, "u", notes, 74, 1, "pp")
    s.sing(87, 2.8, "o", "F3 C4 F4 A4", 84, .8)
    s.line("hn", 28, "G3/3 A3/3", (72, 80), .8)


def pre_2(s):
    # Two bars. Three quarter notes against the two pulses, then the seventh.
    s.line("vn", 30, PRE_2+" F4/.5", (98, 104))
    s.line("va", 30, tr(PRE_2, -12)+" ./.5", (94, 100), .85)
    s.line("fl", 30, tr(PRE_2, 12)+" ./.5", (86, 92), .7)
    for x in range(3):
        s.play("vc", 90+x, "G2", .9, 92+x*3)
        s.play("cb", 90+x, "G1", .9, 88+x*3)
    s.play("vc", 93, "F2", 2.9, 102)
    s.play("cb", 93, "F2", 2.9, 98)
    s.line("hn", 30, "Bb3/3 C4/2.5 F3/.5", (88, 96))
    s.line("hn2", 30, "G3/3 A3/3", (84, 92), .9)
    s.line("tb", 30, "D3/3 Eb3/3", (86, 94), .85)
    s.play("tu", 90, "G1", 2.9, 88)
    s.play("tu", 93, "F2", 2.9, 94)
    s.line("tp", 31, "./2.5 F4/.5", 96, .8)
    s.strike(90, "G2", 96)
    s.swell(96, 3, "F2", 102, True)
    s.sing(90, 2.8, "o", "G2 D4 G4 Bb4", 92, .85)
    s.sing(93, 2.3, "a", "F3 C4 A4 Eb5", 100, .9)


def chorus_2(s):
    # Trumpet and flute join. The men punch both pulses and the women swell.
    vs = (104, 102, 106, 104, 110, 106, 108)
    s.line("vn", 32, CHORUS, vs, 1.12)
    s.line("tp", 32, CHORUS, tuple(v-6 for v in vs), .88)
    s.line("hn", 32, tr(CHORUS, -12), vs, 1.1)
    s.line("fl", 32, tr(CHORUS, 12), tuple(v-12 for v in vs), .8)
    tutti(s, 32, 7, True, 104)
    s.breath(96, False)
    for b, x, d, vowel, notes in CHORUS_CHOIR:
        t = (32+b)*BAR+x
        low, high = " ".join(notes.split()[:2])+" . .", ". . "+" ".join(notes.split()[2:])
        if d > 2:
            s.sing(t, 1.2, "wa", low, 110, 1, "forte")
            s.sing(t+1.5, 1.05, "o", low, 102, 1, "forte")
            s.sing(t, d, vowel, high, 104, .95, "messa" if b in (0, 2, 4) else "forte" if b > 4 else None)
        else:
            s.sing(t, d, vowel, notes, 108, 1, ("forte", "forte", None, None))
    s.crash(96, 112, True)
    s.crash(108, 104, True)
    s.bell(96, "Bb5", 92)
    s.bell(108, "F5", 86)
    # The arrival is withheld. G minor, suddenly quiet.
    s.play("vn", 117, "F5", 2.85, 62, "vibrato", .8)
    s.play("vc", 117, "G2", 2.85, 58, "vibrato", .85)
    s.sing(117, 2.8, "u", "G2 D4 Bb4 D5", 72, 1, "pp")
    s.play("harp", 117, "G2", 2, 58, None, 1, 1)
    s.play("harp", 118.5, "D5", 1.4, 56, "harmonic", .9, 1.4)


def bridge(s):
    # The verse lilt turned downward on a solo violin over a quiet choir.
    s.line("solo", 40, BRIDGE, (84, 80, 86, 84, 90, 92, 98, 102))
    for b, bass, v in ((40, "Eb2", 54), (41, "D2", 52), (42, "C2", 52), (43, "D2", 58)):
        s.play("vc", b*BAR, bass, 2.92, v, "vibrato", .9)
        root, i1, i2, i3 = chord(b)
        for j, (p, vel) in enumerate(((up(root), 58), (i1, 50), (i2, 54), (i3, 60))):
            s.play("harp", b*BAR+j/2, p, 1.5, vel, None, .85, 1)
    s.sing(120, 2.85, "u", "Eb3 Bb3 D4 G4", 72, 1, "pp")
    s.sing(123, 2.85, "u", "D3 A3 C4 F4", 70, 1, "pp")
    s.sing(126, 2.85, "u", "C3 G3 Bb3 Eb4", 72, 1, "pp")
    s.sing(129, 2.8, "o", "D3 A3 . .", 76, 1, "pp")
    s.sing(129, 2.8, "a", ". . F#4 A4", 88, 1, "messa")
    # The horn answers with the lilt and the strings return.
    s.sing(132, 2.85, "o", "Eb3 Bb3 G4 Bb4", 86, .9)
    s.sing(135, 2.85, "o", "F3 C4 A4 C5", 92, .95)
    s.line("hn", 44, "Bb3/1.5 Bb3/.75 C4/.25 Eb4/.5 F4/1.5 F4/.75 G4/.25 A4/.5", (72, 80), .9)
    s.line("va", 44, "G4/3 A4/3", (70, 78), .85)
    s.line("vn", 44, "Bb4/3 C5/3", (68, 78), .85)
    s.line("vc", 44, "Eb3/3 F3/3", (68, 76))
    s.line("cb", 44, "Eb2/3 F2/3", (64, 72))
    s.wave(44, 62)
    s.wave(45, 66, True)
    # Two bars on the dominant of C. The fourth resolves under the solo violin.
    for b, p, v in ((46, "C5", 88), (47, "B4", 98)):
        s.play("vn", b*BAR, p, 2.9 if b == 46 else 2.4, v, "tremolo", .9, .25, .12)
        s.play("vc", b*BAR, "G2", 2.9, v+2)
        s.play("cb", b*BAR, "G1", 2.9, v-2)
        s.play("tu", b*BAR, "G1", 2.9, v-4)
    s.play("va", 138, "G4", 5.4, 88, "tremolo", .85, .25, .12)
    s.line("hn", 46, "G4/3 G4/2.5 G3/.5", (88, 98))
    s.line("hn2", 46, "D4/3 D4/3", (84, 94), .9)
    s.line("tb", 46, "D3/3 D3/3", (84, 94), .85)
    s.line("tp", 47, "D5/2.5 G4/.5", 96, .85)
    s.play("vn", 143.5, "G4", .46, 104)
    s.play("dr", 138, "G2", 3, 72, "roll", .68, .58, .29)
    s.swell(144, 3, "G2", 106, True)
    s.play("bd", 141, None, 3, 96, "crescendo", .8, 1.6)
    s.sing(138, 2.85, "a", "G2 D4 G4 C5", 100, 1, ("forte", "forte", None, None))
    s.sing(141, 2.3, "a", "G2 D4 G4 B4", 110, 1, "forte")


def final_chorus(s):
    # A tone higher. Sopranos and tenors sing the tune, altos and basses the chords.
    tune = tr(CHORUS, 2)+" | G5/3"
    vs = (108, 106, 110, 108, 114, 110, 112, 116)
    s.line("vn", 48, tune, vs, 1.12)
    s.line("tp", 48, tune, tuple(v-6 for v in vs), .9)
    s.line("hn", 48, tr(tune, -12), vs, 1.12)
    s.line("fl", 48, tr(tune, 12), tuple(v-12 for v in vs), .8)
    tutti(s, 48, 8, True, 108)
    s.breath(144)
    t = 144
    for p, d, _ in tokens(tune):
        vowel = "wa" if d >= 1.5 and t % BAR == 0 else "a"
        s.sing(t, d*.97, vowel, f". {shift(p, -12)} . {p}", 114, 1, "forte")
        t += d
    for b, x, d, notes in (
        (48, 0, 2.8, "C3 . G4 ."), (49, 0, 2.8, "B2 . B4 ."), (50, 0, 2.8, "A2 . C5 ."),
        (51, 0, 1.38, "F3 . A4 ."), (51, 1.5, 1.33, "F#3 . A4 ."), (52, 0, 2.8, "G3 . C5 ."),
        (53, 0, 2.8, "Ab2 . Ab4 ."), (54, 0, 2.8, "Bb2 . Bb4 ."), (55, 0, 2.85, "C3 . C5 ."),
    ):
        s.sing(b*BAR+x, d, "a", notes, 110, 1, "forte")
    for b, p in ((48, "C5"), (50, "E5"), (52, "G5"), (55, "C6")):
        s.bell(b*BAR, p, 98)
    s.bell(144, "G5", 90)
    s.crash(144, 116, True)
    s.crash(156, 108, True)
    s.swell(165, 1.5, "C3", 100)
    s.crash(165, 114, True)


def outro(s):
    # The last three chords once more, slowing into C.
    s.line("vn", 56, TAG, (112, 116), 1.12)
    s.line("tp", 56, TAG, (104, 108), .9)
    s.line("hn", 56, tr(TAG, -12), (110, 114), 1.1)
    s.line("fl", 56, tr(TAG, 12), (98, 102), .8)
    tutti(s, 56, 2, True, 110)
    s.sing(168, 2.8, "o", "Ab2 Eb4 Ab4 C5", 112, 1, "forte")
    s.sing(171, 2.75, "a", "Bb2 F4 Bb4 D5", 116, 1, "forte")
    s.crash(168, 108)
    s.swell(174, 1.5, "C3", 104, True)
    s.breath(174, False)
    # The final chord lasts two bars.
    t, d = 174, 5.8
    s.sing(t, d, "wa", "C3 G4 C5 G5", 120, 1, "forte")
    for desk, p, v in (("vn", "C6", 116), ("va", "E5", 110), ("vc", "G2", 110), ("vc", "C2", 108),
                       ("cb", "C2", 110), ("hn", "C5", 114), ("hn2", "E4", 110), ("tp", "G5", 108),
                       ("tb", "G3", 110), ("tu", "C2", 112), ("fl", "G6", 100), ("ob", "E6", 96),
                       ("cl", "C5", 96)):
        s.play(desk, t, p, d, v, "vibrato" if desk in ("vn", "va", "vc", "cb") else None, tail=.7)
    s.strike(t, "C3", 120, 1.4)
    s.play("dr", t+.5, "C3", 5.2, 96, "roll", .6, .9, .2)
    s.crash(t, 118, True)
    s.events.append(dict(voice="harp", articulation="glissando", direction="up", pan=-.42,
                         at=round(clock(t)-1.05, 4), gain=.7, velocity=100))
    for x, p, v in ((0, "C5", 104), (1.5, "G5", 96), (3, "C6", 100), (4.5, "G5", 84)):
        s.bell(t+x, p, v)


SECTIONS_IN_ORDER = (intro, verse_1, pre_1, chorus_1, verse_2, pre_2, chorus_2, bridge, final_chorus, outro)


def score():
    s = Score()
    for section in SECTIONS_IN_ORDER:
        section(s)
    length = round(clock(BARS*BAR)+TAIL, 3)
    return dict(kind="sfx", length=length, seed=58, peak_db=-1.5, room=.37, reverb_seconds=3.1,
                notation=notation(), parts=PARTS, events=sorted(s.events, key=lambda e: e["at"]))


def notation():
    """What the engraver needs and the mixer does not: the metre, keys, tempi and section names."""
    tempo = [[bar+1, bpm] for bar, bpm in enumerate(TEMPO) if not bar or bpm != TEMPO[bar-1]]
    return dict(title="Dawn Departure", subtitle="for orchestra and SATB choir", time="6/8",
                key=[[1, "Bb"], [49, "C"]], tempo=tempo, offset=LEAD_IN,
                marks=[[first+1, name.capitalize()] for name, first, _ in FORM])


def lead_lines():
    """The principal line of each section, for the two-voice sketch."""
    return (
        (2, "./2.5 F4/.5 D5/1.5 C5/.5 Bb4/1"), (4, VERSE), (12, PRE+" F5/2.5 F4/.5"),
        (16, CHORUS+" F5/3"), (24, VERSE_2), (30, PRE_2+" F4/.5"), (32, CHORUS+" F5/3"),
        (40, BRIDGE[:-4]+"G4/.5"), (48, tr(CHORUS, 2)+" G5/3"), (56, TAG+" C6/6"),
    )


def sketch():
    """Tune and bass on one piano at the same tempi, to check the writing bare."""
    events = []

    def note(t, d, p, v):
        start = clock(t)
        events.append(dict(voice="piano", pitch=p, at=round(start, 4), velocity=v,
                           duration=round(clock(t+d)-start, 4)))

    for bar, text in lead_lines():
        t = bar*BAR
        for p, d, accent in tokens(text):
            if p:
                note(t, d, p, 84+accent)
            t += d
    for b in range(BARS):
        for x in changes(b):
            note(b*BAR+x, 2.9 if len(changes(b)) == 1 else 1.4, up(chord(b, x)[0]), 62)
    return dict(kind="sfx", length=round(clock(BARS*BAR)+3, 3), peak_db=-3, room=.12,
                events=sorted(events, key=lambda e: e["at"]))


def master(x):
    """A fixed tonal balance for these recordings. No compression or clipping.

    The raw sections sit between 250 Hz and 1 kHz. Lift the top and the lowest
    octave, ease the low middle, and keep the bass centred.
    """
    n = len(x)+RATE
    freq = np.maximum(1, np.fft.rfftfreq(n, 1/RATE))

    def bell(center, width):
        return np.exp(-.5*(np.log2(freq/center)/width)**2)

    db = (2.4*bell(68, .62)-1.5*bell(288, .54)-.97*bell(585, .39)
          +1.8*bell(2100, .85)+2.5*bell(6150, .7))
    gain = 10**(db/20)/np.sqrt(1+(27/freq)**6)
    y = np.fft.rfft(x, n=n, axis=0)*gain[:, None]
    side = (y[:, 0]-y[:, 1])*.5
    spread = .07-1.03/(1+(freq/83)**4)
    y[:, 0] += side*spread
    y[:, 1] -= side*spread
    return np.fft.irfft(y, n=n, axis=0)[:len(x)]


def timeline():
    return [(name, round(clock(first*BAR), 2)) for name, first, _ in FORM]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, project in (("sketch", sketch()), ("dawn-departure", score())):
        (OUT/(name+".json")).write_text(json.dumps(project, indent=2)+"\n", encoding="utf8")
        report = render(project, OUT/(name+".wav"))
        if name != "sketch":
            # The first render writes the credits. Print the balanced mix over it.
            report.update(export(master(mix_project(project)), OUT/(name+".wav"), project["peak_db"]))
        print({k: report[k] for k in ("path", "seconds", "peak_dbfs", "rms_dbfs", "attribution_required")}, flush=True)
    for name, seconds in timeline():
        print(f"{seconds:7.2f}  {name}")
    try:
        print(engrave(score(), OUT/"dawn-departure.pdf"))
    except ValueError as exc:
        # The .ly is written either way. The PDF needs LilyPond.
        print(exc)
