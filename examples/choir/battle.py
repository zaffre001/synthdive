"""The Black Gate • 56 bars for SATB, strings, brass and timpani.

Count bars and beats from zero. Gates use beats here. The engine measures
attack and release times in seconds, including in quarter-note scores.
"""
import random

from synthdive.choir import SECTIONS, TONE_VOICES
from .score import black_gate

BPM = 136
BEAT = 60/BPM
BARS = 56
PICKUP = .18
# Voice, stereo seat, balance, lead time in beats.
DESKS = {
    "vn": ("violin_section", -.53, .99, .12),
    "va": ("viola_section", .22, .84, .085),
    "vc": ("cello_section", .36, 1.04, .09),
    "cb": ("solo_contrabass", .14, .86, .085),
    "solo": ("solo_violin", -.17, .71, .10),
    "hn": ("horn", -.26, .77, .095),
    "hn2": ("horn", .14, .52, .10),
    "tp": ("trumpet", .27, .55, .04),
    "tb": ("trombone", .38, .55, .075),
    "tu": ("tuba", -.09, .56, .10),
    "dr": ("timpani", -.105, 1.40, .012),
    "bd": ("concert_bass_drum", .04, 1.02, .015),
    "cy": ("orchestral_cymbal", .51, .46, .015),
}
BRASS = ("hn", "hn2", "tp", "tb", "tu")
GROUPS = {
    "choir": (*SECTIONS, *TONE_VOICES, "choir_breath"),
    "strings": tuple(DESKS[k][0] for k in ("vn", "va", "vc", "cb", "solo")),
    "brass": ("horn", "trumpet", "trombone", "tuba"),
    "timpani": ("timpani",),
    "percussion": ("concert_bass_drum", "orchestral_cymbal"),
}


def octave(note, n=1):
    return note[:-1]+str(int(note[-1])+n)


class Orchestra:
    def __init__(self):
        self.events = []
        self.rng = random.Random(173)

    def play(self, desk, t, pitch, beats, v, style=None, level=1, tail=None, attack=None):
        voice, pan, gain, lead = DESKS[desk]
        if desk == "cb" and pitch in ("E1", "F1") and style == "vibrato":
            style = "sustain"
        connected = style == "legato"
        jitter = 0 if connected else self.rng.uniform(-.014, .014)
        if style == "staccato":
            lead = .036
        if tail is None:
            if style in ("spiccato", "staccato"):
                tail = .15 if beats < .29 else .24
            elif desk in BRASS:
                tail = .23 if beats < 1.3 else .38
            else:
                tail = .24 if beats < .8 else .42 if beats < 2 else .58
        e = dict(voice=voice, at=round(t-lead+jitter, 5), duration=round(beats, 5),
                 pan=round(pan+self.rng.uniform(-.024, .024), 3), release=tail,
                 gain=round(gain*level, 4), velocity=max(1, min(127, v+self.rng.randint(-2, 2))))
        if pitch:
            e["pitch"] = pitch
        if style:
            e["articulation"] = style
        if connected:
            e["line"] = desk
        if attack:
            e["attack"] = attack
        self.events.append(e)

    def line(self, desk, bar, bars, v, level=1, style=None):
        """One line of melody. Bare notes last an eighth, dots are rests."""
        for index, phrase in enumerate(bars):
            t = (bar+index)*4
            for token in phrase.split():
                p, _, beats = token.partition("/")
                d = float(beats or .5)
                if p != ".":
                    accent = 7 if p.endswith("!") else -7 if p.endswith("~") else 0
                    dynamic = v[index] if isinstance(v, tuple) else v
                    art = style or ("legato" if desk in BRASS else "vibrato")
                    gate = d if art == "legato" else d-.055 if d >= 1 else d*.92
                    self.play(desk, t, p.rstrip("!~"), gate, dynamic+accent, art, level)
                t += d
            if t != (bar+index+1)*4:
                raise ValueError(f"Bar {bar+index} on {desk} has {t-(bar+index)*4} beats")

    def sing(self, t, d, vowel, notes, v, level=1):
        for i, pitch in enumerate(notes.split()):
            if pitch == ".":
                continue
            self.events.append(dict(
                voice=SECTIONS[i], pitch=pitch, articulation=vowel,
                at=round(t-.135+self.rng.uniform(-.025, .025), 5),
                duration=d, velocity=v+self.rng.randint(-3, 3),
                gain=round((1.1, .94, .84, .8)[i]*level, 4), pan=(.15, -.25, .33, -.38)[i],
                attack=.022 if d < .85 else .055, release=.19 if d < .85 else .38 if d < 2 else .61))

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

    def low(self, t, d, pitches, v, scale=1):
        for desk, p in zip(("tu", "tb", "hn2"), pitches.split()):
            if p != ".":
                short = d <= .56
                self.play(desk, t, p, d, v, "staccato" if short else None,
                          scale*(.85 if short else 1))


# Roots of the basses, and three upper notes for the moving inner strings.
# Each entry occupies two beats unless a subdivision is given below.
CHORDS = {
    "d": "D2 A2 D3 F3", "c/d": "D2 G2 C3 E3", "cm/d": "D2 G2 C3 Eb3",
    "b": "Bb1 F2 Bb2 D3", "g": "G1 D2 G2 Bb2", "a": "A1 E2 A2 C#3",
    "cm": "C2 G2 C3 Eb3", "eb": "Eb2 Bb2 Eb3 G3", "f": "F1 C2 F2 A2",
    "c": "C2 G2 C3 E3", "f/c": "C2 A2 C3 F3", "g/b": "Bb1 G2 Bb2 D3",
    "d/a": "A1 F2 A2 D3", "sus": "A1 E2 A2 D3", "d7": "D2 A2 D3 F#3",
    "g/f": "F1 D2 G2 Bb2", "b/d": "D2 F2 Bb2 D3", "d/fs": "F#1 D2 A2 D3",
    "b/f": "F1 F2 Bb2 D3", "c/e": "E1 G2 C3 E3", "f/a": "A1 F2 C3 F3",
    "d/f": "F1 F2 A2 D3", "d/c": "C2 F2 A2 D3", "a/b": "Bb1 E2 A2 C#3",
}
PROGRESSION = (
    "d c/d", "b g", "d", "eb a", "d cm/d", "cm/d f", "b cm", "d g", "eb d", "sus a", "d", "d/c a",
    "d", "b", "f/c", "c", "g/b", "d/a", "eb", "sus a",
    "d", "cm/d", "d", "eb a", "g", "b/f", "sus a", "d7",
    "g", "g/f", "eb", "b/d", "cm", "g/b", "eb cm", "sus d7",
    "g", "d/fs", "b/f", "c/e", "eb", "b/d", "g", "sus a",
    "d c/d", "b g", "d", "eb a", "b", "f/a", "g", "d/f", "eb d", "g", "sus a/b", "a",
)


def chord(bar, beat):
    parts = PROGRESSION[bar].split()
    name = parts[0 if beat < 2 else -1]
    if bar in (1, 45) and beat >= 3:
        name = "a"
    if bar == 6 and beat < 3:
        name = "b"
    if bar == 5 and beat >= 2.5:
        name = "g" if beat < 3 else "a"
    if bar in (0, 44) and beat < 2.5:
        name = "d"
    return CHORDS[name].split()


def choir(o):
    # Retain the phrases (including breaths), dynamics and vowel choices of V2.
    # Let the consonant glide lead the beat slightly in the orchestral mix.
    for e in black_gate()["events"]:
        t = (e["at"]-.46)/BEAT-.12
        src = dict(e, at=round(t, 5))
        if "duration" in src:
            src["duration"] = round(src["duration"]/BEAT, 5)
        o.events.append(src)
        if -.25 < t < 15.8:
            o.events.append(dict(src, at=round(t+44*4, 5)))
    sing = o.sing
    sing(11*4+2, 1.4, "o", "A2 E3 E4 C#5", 91)
    # Open the space for the horn. The choir answers it in long notes first.
    sing(16*4, 3.7, "u", "Bb2 G3 D4 .", 86)
    sing(17*4, 3.68, "o", "A2 F3 A3 D5", 93)
    sing(18*4, 3.55, "a", "Eb3 Bb3 G4 Eb5", 104)
    sing(19*4, 1.67, "wa", "A2 E3 D4 E5", 100)
    sing(19*4+2, 1.25, "o", "A2 A3 C#4 E5", 94)

    # The low voices attack in 3+3+2. The upper two interrupt the third call.
    for b, dyad, upper, final in (
        (20, "D3 A3", "F4 A4", "D3 A3 D4 ."),
        (21, "Eb3 Bb3", "G4 C5", "C3 G3 Eb4 ."),
        (22, "D3 A3", "F4 D5", "F3 A3 D4 ."),
    ):
        sing(b*4, .79, "wa", dyad+" . .", 115)
        sing(b*4+1.5, .53, "o", dyad+" . .", 100)
        sing(b*4+3, .63, "a", final, 108)
        sing(b*4+(.5 if b != 22 else 0), 2.1 if b != 22 else 3.55,
             "o" if b == 21 else "a", ". . "+upper, 97 if b < 22 else 110)
    for b, p, d, syllable, vel in [
        (23, "Eb3 G3 Bb3 Eb5", 1.34, "wa", 115), (23.5, "A2 A3 E4 C#5", 1.55, "a", 107),
        (24, "G2 Bb3 D4 G4", 2.5, "o", 99), (24.75, "D3 G3 . Bb4", .68, "a", 91),
        (25, "F3 Bb3 F4 D5", 2.64, "wa", 112), (25.75, ". . D4 C5", .73, "o", 92),
        (26, "A2 E3 D4 A4", 1.45, "o", 104), (26.5, "A2 E3 C#4 E5", 1.54, "wa", 110),
        (27, "D3 A3 F#4 D5", 1.6, "a", 115), (27.5, "D3 C4 F#4 .", .72, "o", 91),
    ]:
        sing(b*4, d, syllable, p, vel)

    # A half-time lament, with the low voices returning before the brass.
    sing(112, 6.6, "u", ". . D4 G4", 83)
    sing(120, 3.57, "o", ". . G4 Bb4", 91)
    sing(124, 3.3, "u", ". . F4 A4", 78)
    sing(128, 3.69, "o", "C3 G3 Eb4 G4", 90)
    sing(132, 3.7, "u", "Bb2 D4 D4 G4", 84)
    sing(136, 1.81, "a", "Eb3 Bb3 G4 Bb4", 99)
    sing(138, 1.71, "o", "C3 G3 Eb4 C5", 103)
    sing(140, 1.64, "a", "A2 E3 D4 A4", 102)
    sing(142, 1.36, "wa", "D3 A3 F#4 C5", 109)
    for b, p in ((36, "G2 D3"), (37, "D3 A3"), (38, "F3 Bb3"), (39, "E3 G3")):
        sing(4*b, .63, "wa", p+" . .", 113)
        sing(4*b+2.5, .52, "o", p+" . .", 94)
    for b, p in ((40, "Eb3 Bb3 G4 Bb4"), (41, "D3 Bb3 F4 D5"),
                 (42, "G2 G3 Bb4 D5"), (43, "A2 E3 A4 E5")):
        sing(4*b, 3.54 if b != 43 else 2.65, "a" if b % 2 else "wa", p, 102+(b-40)*4)
    for b, p, vowel in ((48, "Bb2 F3 D4 D5", "wa"), (49, "A2 F3 F4 C5", "o"),
                        (50, "G2 Bb3 G4 D5", "a"), (51, "F3 A3 A4 F5", "wa")):
        sing(b*4, 3.49, vowel, ". . "+" ".join(p.split()[2:]), 111)
        lower = " ".join(p.split()[:2])+" . ."
        for j, d, voc, v in ((0, 1.24, vowel, 116), (1.5, .47, "o", 94), (2.5, .76, "a", 104)):
            sing(b*4+j, d, voc, lower, v)
    for t, p, d, voc in ((208, "Eb3 G3 Bb4 Eb5", 1.36, "wa"), (210, "D3 A3 F4 D5", 1.58, "a"),
                         (212, "G2 Bb3 G4 D5", 1.35, "o"), (213.5, "D3 G3 G4 Bb4", .44, "a"),
                         (214, "G2 Bb3 Bb4 G5", 1.65, "wa"), (216, "A2 E3 A4 E5", 1.63, "o"),
                         (218, "Bb2 E3 G4 C#5", 1.63, "a"), (220, "A2 E3 A4 E5", 1.5, "wa"),
                         (222, "A2 E3 E4 C#5", .72, "a")):
        sing(t, d, voc, p, 117 if voc == "wa" else 109)
    for b in (16, 20, 28, 32, 40, 44, 48, 52):
        o.events.append(dict(voice="choir_breath", at=b*4-1.04, gain=.095, pan=-.32 if b % 8 else .34))


def strings(o):
    # Separate bowings. The lower desk anticipates changes, the inner desk
    # keeps moving across the bar line while the basses lean on the accents.
    dynamics = (
        103, 97, 108, 100, 73, 84, 105, 104, 108, 104, 108, 93,
        98, 96, 98, 98, 101, 97, 104, 105,
        110, 101, 108, 107, 96, 103, 109, 112,
        66, 68, 73, 69, 77, 86, 92, 101,
        100, 99, 103, 100, 106, 103, 109, 112,
        113, 106, 111, 109, 111, 104, 109, 112, 113, 110, 111, 111,
    )
    # Time and chord degree. These are the accented notes of each bowing,
    # with shorter up-bows on the offbeat.
    patterns = (
        ((0,0),(.5,0),(.75,0),(1,1),(1.5,2),(2,0),(2.5,0),(2.75,0),(3,1),(3.5,2)),
        ((0,0),(.5,1),(1,2),(1.25,1),(1.5,0),(2,0),(2.5,1),(3,0),(3.5,1),(3.75,1)),
        ((0,0),(.5,0),(1,1),(1.5,0),(1.75,0),(2,2),(2.5,1),(3,0),(3.5,1)),
        ((0,0),(.5,1),(1,0),(1.5,2),(2,0),(2.25,0),(2.5,1),(3,2),(3.5,1)),
    )
    for b, v in enumerate(dynamics):
        t = b*4
        if b in (4, 5) or 28 <= b < 36:
            span = 1.95 if len(PROGRESSION[b].split()) == 2 else 3.88
            for x in ((0, 2) if span < 2 else (0,)):
                r, f, m, h = chord(b, x)
                if b not in (28, 29):
                    o.play("cb", t+x, r, span, v-6, "tremolo" if b in (5, 35) else "vibrato", .91)
                o.play("vc", t+x, octave(r), span, v, "vibrato", 1.08)
                o.play("va", t+x, octave(f), span, v-3, "tremolo" if b >= 34 else "vibrato", .76)
            continue
        cut = {3: 3.52, 19: 3.6, 27: 2.84, 43: 3.25, 55: 3.18}.get(b, 4)
        anchors = (0, 1.5, 3) if b in (20, 21, 22, 36, 37, 38, 39) else (0, 2)
        for x in anchors:
            if x >= cut:
                continue
            r = chord(b, x)[0]
            if b in (1, 45) and x == 2:
                o.play("cb", t+3, "A1", .72, v, "spiccato")
            if x == 0 and b in (10, 12, 14, 16, 18, 24, 25, 48, 49, 50, 51):
                o.play("cb", t, r, 3.59, v-7, "vibrato", .94)
                break
            o.play("cb", t+x, r, .85 if x == 0 else .64, v-(7 if x else 0), "spiccato")
        for x, i in patterns[b % 4]:
            if x >= cut:
                continue
            bass, f, m, h = chord(b, x)
            low = octave(bass) if int(bass[-1]) < 2 else bass
            p = (low, f, m)[i]
            if b in (12, 13, 14, 15, 16, 17, 24, 25) and (x % .5 or x == 1):
                continue
            accent = 3 if x == 0 else 0 if x in (1.5, 2, 3) else -17 if x % .5 else -10
            d = .31 if x in (0, 2) else .185 if x % .5 else .24
            o.play("vc", t+x, p, d, v+accent, "spiccato", 1.04)
        if 20 <= b < 24 or 36 <= b < 44 or b in (46, 47, 50, 51, 53, 54, 55):
            # Sixteenth-note relays pass from viola to second violins.
            for j in range(16):
                x = j*.25
                if x >= cut:
                    break
                _, f, m, h = chord(b, x)
                p = (octave(f, 2), octave(h), octave(m), octave(f))[j % 4]
                desk = "vn" if j % 4 < 2 else "va"
                if desk == "vn" and int(p[-1]) == 3 and p[0] in "CDEF":
                    p = octave(p)
                strength = (0, -13, -6, -16)[j % 4]
                o.play(desk, t+x, p, .177, v+strength, "spiccato", .69 if desk == "vn" else .84)
        elif b in (3, 8, 9, 11, 19, 26, 27):
            for x in (0, 2):
                o.play("va", t+x, octave(chord(b, x)[2]), min(cut-x, 1.93), v-6, "tremolo", .8)
        else:
            for j in range(8):
                _, f, m, h = chord(b, j/2)
                p = (octave(m), octave(f), octave(h), octave(m))[j % 4]
                o.play("va", t+j/2, p, .29, v-(4, 18, 9, 3)[j % 4], "spiccato", .86)

    # Counter-melodies. The returning phrase reaches high D above the soprano.
    o.line("vn", 0, (
        "A4/1.5 D5 F5/1 E5/1", "F5/1.5 E5 D5/1 C#5/1",
        "A4/1 D5/1 A5!/1.5 G5", "G5/1.5 F5 E5/1 . .",
        "./1.5 D5/1 C5 Bb4/1", "G4/1.5 . A4 Bb4 C#5 E5",
        "F5!/2 D5/1 Eb5/1", "F5/1 E5 F5 G5/1 Bb5/1",
        "Bb5/1.5 G5 A5/1 F5/1", "E5/1 D5/1 C#5/1 E5/1",
        "F5!/2.5 E5 D5/1", "A4/1 D5/1 C#5/1 E5/1",
    ), (87, 92, 96, 95, 69, 81, 95, 96, 99, 91, 101, 94))
    o.line("vn", 12, (
        "F5/3 A5 G5", "F5/2 D5/1 F5/1", "A5/2.5 G5 F5/1", "E5/2 G5/1 E5/1",
        "D5/2 F5/1 G5/1", "A5/2.5 G5 F5 E5", "G5!/2 F5/1 Eb5/1", "D5/1.5 E5 C#5/1 . .",
    ), (88, 85, 91, 88, 90, 92, 99, 95), .92)
    o.line("vn", 24, (
        "Bb4/1 D5 G5 Bb5/1 A5/1", "F5/1 D5/1 F5/1 Bb5/1",
        "A5/1 E5/1 C#5 E5 G5 A5", "F#5!/1.5 A5 C6/1 ./1",
    ), (91, 97, 100, 104))
    lament = (
        "D5/1.5 Eb5 D5/1 Bb4/1", "A4/1.5 Bb4 G4/1 A4/1",
        "Bb4!/2 D5/1.5 C5", "Bb4/1 A4/1 F4/1.5 .",
        "G4/1 C5/1 Eb5/1.5 D5", "D5/1 Bb4 D5 G5/1.5 F5",
        "Eb5/1.5 Bb4 C5/1 Eb5/1", "E5/1.5 D5 F#5/1.5 A5",
    )
    o.line("solo", 28, lament, (90, 86, 91, 87, 93, 95, 99, 105), 1.05)
    o.line("vn", 30, lament[2:], (71, 68, 80, 82, 91, 95), .79)
    o.line("vc", 28, (
        "D3/2 G3/1 Bb3/1", "D4/1.5 C4 Bb3/1 A3/1",
        "G3/1.5 Bb3 D4/1 Eb4/1", "F4/2 D4/1.5 .",
    ), (84, 88, 88, 82), 1.12)
    o.line("vn", 40, (
        "Bb4/1 Eb5/1 G5/1.5 F5", "D5/1.5 F5 Bb5/1 A5/1",
        "G5/1 D5/1 Bb4 D5 G5 Bb5", "A5/1 E5/1 C#5/1 ./1",
    ), (95, 93, 104, 101))
    o.line("vn", 44, (
        "D5!/1.5 F5 A5/1 G5/1", "A5/1.5 F5 G5/1 E5/1",
        "F5/1 D5/1 D6!/1.5 C6", "Bb5/1.5 G5 A5/1 E5/1",
        "F5/1.5 D5 Bb5/1.5 A5", "A5/1 F5/1 C6/1.5 Bb5",
        "Bb5/2 A5/1 G5/1", "A5/1.5 F5 D6!/2",
        "Bb5/1.5 G5 A5/1.5 F5", "G5/1 F5 G5 Bb5/1 D6/1",
        "A5/1.5 G5 E5/1 C#5/1", "E5/1 D5/1 C#5/1 ./1",
    ), (105, 99, 108, 100, 103, 102, 105, 107, 106, 107, 101, 98))
    # Tremolo lifts each transition, then cuts out for the incoming downbeat.
    for b, d, p, v in ((3, 1.6, "Bb4", 83), (5, 1.7, "E5", 77),
                       (11, 1.73, "A4", 85), (19, 1.8, "A4", 95),
                       (27, 1.05, "D5", 79), (35, 1.85, "D5", 92),
                       (43, 1.3, "E5", 96), (55, 1.14, "A4", 93)):
        o.play("vn", b*4+2, p, d, v, "tremolo", .86, .25, .15)


def brass(o):
    # Open fifths in the low brass frame the vowels. The first horn answers
    # the basses on the weak beats and later takes over the tune.
    for bar in (0, 44):
        t = bar*4
        for x, d, p, v in (
            (0, 1.12, "D2 A2 D3", 111), (1.5, .35, "D2 D3 .", 93),
            (2, .36, "D2 A2 .", 100), (4, 1.17, "Bb1 F3 D4", 105),
            (6, .47, "G1 D3 G3", 100), (7, .52, "A1 E3 C#4", 108),
            (8, 1.86, "D2 A2 D3", 113), (10, .4, "D2 D3 .", 98),
            (11.5, .27, ". A2 D3", 90), (12, 1.28, "Eb2 Bb2 Eb3", 112),
            (14, 1.22, "A1 E3 A3", 112),
        ):
            o.low(t+x, d, p, v, 1.06 if bar else .95)
    o.line("hn", 0, (
        "D4!/1.5 A4 F4/1 E4 D4", "F4/2 G4/1 E4/1",
        "D4!/2.5 F4 A4/1", "G4/1.5 Eb4 E4/1.5 .",
    ), (101, 95, 101, 102), .94)
    o.line("hn", 5, (
        "./2 F3 G3 A3/1", "D4/1.5 F4 Bb4/1 G4/1", "A4/1.5 F4 G4/1 D4/1",
        "Eb4/1.5 G4 F4/1 D4/1", "E4/1.5 F4 E4/1 C#4/1", "D4!/3 . .", "./2 E4/1 G4/1",
    ), (83, 99, 98, 103, 104, 108, 91))
    for t, d, p, v in (
        (24, 2.52, "Bb1 F3 Bb3", 106), (27, .45, "C2 G3 C4", 94),
        (28, .75, "D2 D3 A3", 106), (30, 1.51, "G1 D3 Bb3", 104),
        (32, 1.39, "Eb2 Bb2 G3", 110), (34, 1.36, "D2 A2 F3", 104),
        (36, .5, "A1 E3 A3", 103), (37.5, .35, "A1 A2 .", 89),
        (38, 1.2, "A1 E3 G3", 108), (40, 2.91, "D2 D3 A3", 113),
        (44, 1.4, "C2 A2 F3", 89), (46, 1.3, "A1 E3 C#4", 97),
    ):
        o.low(t, d, p, v)
    o.line("tp", 8, ("G4/1.5 Bb4 A4/1 F4/1", "E4/1.5 A4 C#5/1 E5/1",
                     "D5!/2.5 ./1.5"), (90, 95, 104), .74)
    theme = (
        "D4!/1.5 A4 F4/1 E4 D4", "F4/1.5 E4 D4/1 C4 D4",
        "A4!/2 C5/1 A4/1", "G4/1.5 F4 E4/1.5 .",
        "Bb3/1 D4 G4 Bb4/1.5 A4", "A4/1.5 G4 F4/1 E4 D4",
        "G4!/1.5 F4 Eb4/1 Bb3/1", "D4/1 E4/1 C#4/1.5 .",
    )
    o.line("hn", 12, theme, (111, 106, 112, 104, 110, 107, 112, 108), 1.18)
    o.line("hn2", 12, (
        "A3/2 D4/1 A3/1", "Bb3/2 F3/1 A3/1", "C4/2 F4/1 C4/1", "C4/2 C4/1 . .",
        "G3/1 Bb3/1 D4/2", "F4/2 D4/1 A3/1", "Eb4/2 Bb3/1 G3/1", "A3/2 E3/1.5 .",
    ), (94, 92, 96, 92, 101, 99, 102, 103), .93)
    o.line("tb", 12, (
        "D3/2 . . A2/1", "Bb2/2.5 A2 Bb2/1", "C3/2 . . F3/1", "E3/2 G3/1 . .",
        "G3/2 D3/1 G3/1", "A3/2 F3/1 D3/1", "G3/1.5 Bb3 G3/1 Eb3/1", "E3/1 D3/1 C#3/1 . .",
    ), (91, 88, 90, 90, 95, 91, 102, 100), .86)
    o.line("tp", 16, theme[4:], (90, 86, 96, 93), .77)
    # Antiphonal brass over the short choir.
    for b, pitches in ((20, "D2 A2 F3"), (21, "D2 Bb2 Eb3"), (22, "D2 A2 D3")):
        for n, d, v in ((0, .74, 111), (1.5, .42, 100), (3, .52, 107)):
            o.low(b*4+n, d, pitches, v)
    o.line("hn", 20, (
        "./1 D4 F4 A4/1 . .", "G4/1.5 F4 Eb4/1 C4/1", "D4/1.5 E4 F4/1 A4/1",
        "Bb4/1.5 G4 A4/1 . .", "G4/1.5 F4 D4/1 Bb3/1", "D4/1 F4/1 Bb4/1 A4/1",
        "E4/1 D4/1 C#4 E4 A4/1", "F#4/1.5 A4 C5/1 . .",
    ), (94, 99, 102, 103, 98, 104, 109, 107))
    for b, d, p in ((23, 1.21, "Eb2 Bb2 G3"), (23.5, 1.35, "A1 E3 C#4"),
                    (24, 2.32, "G1 D3 Bb3"), (25, 2.64, "F2 Bb2 F3"),
                    (26, .5, "A1 D3 A3"), (26.375, .39, "A1 E3 A3"),
                    (26.5, 1.45, "A1 C#3 E3"), (27, 1.68, "D2 D3 A3"),
                    (27.5, .54, "D2 C3 F#3")):
        o.low(b*4, d, p, 109)
    o.line("tp", 26, ("A4/1 A4/1 G4/1 E4/1", "A4!/1.5 C5 D5/1 . ."), (96, 101), .91)

    # An offstage horn enters the lament, four bars after the strings.
    o.line("hn", 32, (
        "G3/2 C4/1.5 Bb3", "D4/2 G3/1 Bb3/1", "Eb4/1.5 D4 C4/1 G3/1",
        "A3/1 D4/1 F#4/1 A4/1",
    ), (78, 83, 90, 101), .92)
    o.low(138, 1.53, ". G3 Eb4", 85)
    o.low(142, 1.65, "D2 A2 C4", 99)
    # Descending bass against an ascending sequence of calls.
    for b, p in ((36, "G1 D3 G3"), (37, "F#1 D3 A3"), (38, "F1 Bb2 D4"), (39, "E1 C3 G3")):
        for x, d, v in ((0, 1.2, 106), (2.5, .37, 96), (3, .5, 102)):
            o.low(b*4+x, d, p, v)
    o.line("hn", 36, (
        "G3!/1.5 D4 Bb3/1 A3 G3", "A3/1 D4/1 F#4/1 D4/1",
        "Bb3!/1.5 F4 D4/1 C4 Bb3", "C4/1 E4/1 G4/1 E4/1",
        "Eb4/1.5 Bb4 G4/1 F4 Eb4", "F4/1 Bb4/1 D5/1 Bb4/1",
        "G4/1 D4/1 G4/1 Bb4/1", "A4/1 E4/1 C#4/1 ./1",
    ), (102, 96, 105, 100, 107, 105, 111, 109), 1.09)
    o.line("tp", 36, (
        "./2 D5/1 Bb4/1", "A4/1.5 F#4 A4/1 . .", "./2 F5/1 D5/1", "C5/1.5 G4 C5/1 . .",
        "Bb4/1.5 Eb5 D5/1 Bb4/1", "F5/2 D5/1 Bb4/1", "D5/1.5 A4 Bb4/1 D5/1",
        "E5!/1 C#5/1 A4/1 . .",
    ), (91, 90, 94, 95, 96, 96, 102, 104))
    for b, p in ((40, "Eb2 Bb2 G3"), (41, "D2 F3 Bb3"), (42, "G1 D3 G3"), (43, "A1 E3 A3")):
        o.low(b*4, 1.66, p, 108)
        o.low(b*4+2, .92, p, 103)

    o.line("hn", 44, (theme[0], "F4/1.5 E4 G4/1 E4/1",
                      "D4/1.5 F4 A4/1 C5/1", "Bb4/1.5 G4 E4/1 C#4/1",
                      "D4!/1.5 Bb4 F4/1 E4 D4", "C4/1 F4/1 A4/1.5 G4",
                      "G4/1.5 D4 Bb4/1 A4 G4", "A4/1.5 F4 D5/1 A4/1",
                      "G4/1.5 Eb4 F4/1 D4/1", "G4/1.5 A4 Bb4/1 D5/1",
                      "A4/1.5 G4 E4/1 C#4/1", "E4/1 D4/1 C#4/1 . ."),
           (111, 108, 112, 109, 114, 107, 110, 111, 109, 111, 108, 105), 1.07)
    o.line("tp", 44, (
        "A4/1.5 D5 F5/1 E5/1", "D5/2 Bb4/1 C#5/1", "D5/2 F5/1 E5/1", "Eb5/1.5 Bb4 C#5/1 E5/1",
        "D5!/1.5 F5 Bb4/1 D5/1", "C5/2 A4/1 F4/1", "Bb4/2 D5/1 G5/1", "F5/1.5 E5 D5/2",
        "G5/1.5 Eb5 F5/1 D5/1", "Bb4/1 D5/1 G5/1 D5/1", "E5/1.5 D5 C#5/1 Bb4/1",
        "A4/1 E5/1 C#5/1 ./1",
    ), (96, 94, 98, 93, 101, 95, 99, 102, 102, 104, 100, 101), .93)
    for b, p in ((48, "Bb1 F3 Bb3"), (49, "A1 C3 F3"), (50, "G1 D3 Bb3"), (51, "F1 D3 A3"),
                 (52, "Eb2 Bb2 Eb3"), (53, "G1 D3 Bb3"), (54, "A1 E3 D4"), (55, "A1 E3 A3")):
        o.low(b*4, 1.23, p, 112)
        if b == 52:
            p = "D2 A2 F3"
        if b == 54:
            p = "Bb1 G3 E4"
        o.low(b*4+2, .91, p, 104)
        if b not in (52, 54, 55):
            o.low(b*4+3.5, .32, p, 94)


def percussion(o):
    # Stroke durations are gates, not the distance to the following strike.
    # Leave the middle eight bars nearly bare. The drum rolls back in under
    # the solo violin before the next attack.
    for b in (0, 44):
        for x, p, v, d in (
            (0,"D2",119,1.6), (1.5,"D2",91,.39), (2,"D2",110,.86), (3,"A2",88,.39),
            (3.5,"A2",102,.39), (4,"Bb2",112,1.5), (6,"G2",104,.85), (7,"A2",108,.64),
            (7.5,"A2",93,.33), (8,"D2",118,1.61), (10,"D2",106,.94), (11.5,"D2",90,.3),
            (12,"Eb2",113,1.2), (13.5,"Eb2",96,.4), (14,"A2",111,1.1),
        ):
            o.strike(b*4+x, p, v, d)
        o.crash(b*4, 113, True)
        o.crash(b*4+8, 105)
    for b, strokes in (
        (5, ((2,"F2"),(2.5,"G2"),(3,"A2"))),
        (6, ((0,"Bb2"),(1.5,"F2"),(3,"C3"))),
        (7, ((0,"D2"),(1.5,"D2"),(2,"G2"),(3.5,"D2"))),
        (8, ((0,"Eb2"),(1.5,"Eb2"),(2,"D2"),(3,"D2"))),
        (9, ((0,"A2"),(1,"A2"),(1.5,"A2"))),
        (10, ((0,"D2"),(2,"D2"))), (11, ((0,"C3"),(2,"A2"),(3,"A2"),(3.5,"A2"))),
        (12, ((0,"D2"),(2.5,"A2"))), (13, ((0,"Bb2"),(3,"F2"))),
        (14, ((0,"F2"),(2.5,"C3"))), (15, ((0,"C3"),(2,"G2"),(3.5,"G2"))),
        (16, ((0,"G2"),(1.5,"D2"),(3,"G2"))), (17, ((0,"A2"),(1.5,"A2"),(2,"D2"))),
        (18, ((0,"Eb2"),(2,"Bb2"),(3,"Eb2"))), (19, ((0,"A2"),(1,"A2"))),
        (23, ((0,"Eb2"),(1.5,"Eb2"),(2,"A2"),(3.5,"A2"))),
        (24, ((0,"G2"),(2,"D2"),(3.5,"D2"))), (25, ((0,"F2"),(2,"Bb2"),(3,"F2"))),
        (26, ((0,"A2"),(1.5,"A2"))), (27, ((0,"D2"),(2,"D2"))),
        (34, ((0,"Eb2"),(2,"C3"))), (35, ((0,"A2"),)),
        (40, ((0,"Eb2"),(1.5,"Bb2"),(2,"Eb2"),(3.5,"Eb2"))),
        (41, ((0,"D2"),(1,"F2"),(2.5,"Bb2"),(3,"F2"))),
        (42, ((0,"G2"),(1.5,"G2"),(2,"D2"),(3,"G2"),(3.5,"G2"))),
        (43, ((0,"A2"),(1,"A2"))),
        (52, ((0,"Eb2"),(1.5,"Eb2"),(2,"D2"),(3.5,"D2"))),
        (53, ((0,"G2"),(1,"D2"),(2,"G2"),(3,"G2"),(3.5,"G2"))),
        (54, ((0,"A2"),(1,"A2"),(1.5,"A2"),(2,"Bb2"),(3,"Bb2"))),
        (55, ((0,"A2"),(1,"A2"),(2,"A2"))),
    ):
        v = 91 if b in (5, 34, 35) else 100 if 12 <= b <= 17 else 115 if b >= 40 else 110
        for x, p in strokes:
            o.strike(b*4+x, p, v-(0 if x == 0 else 7 if x == 2 else 15), 1.18 if x == 0 else .5)
    for b, root, fifth in ((20, "D2", "A2"), (21, "D2", "Bb2"), (22, "D2", "A2"),
                            (36, "G2", "D2"), (37, "F#2", "D2"), (38, "F2", "Bb2"), (39, "E2", "C3"),
                            (48, "Bb2", "F2"), (49, "A2", "C3"), (50, "G2", "D2"), (51, "F2", "A2")):
        for x, p, v in ((0, root, 114), (1.5, root, 101), (2.5, fifth, 91), (3, root, 106)):
            o.strike(b*4+x, p, v, 1.12 if x == 0 else .58)
    for b, beats, p, v, cym in (
        (6, 1.62, "A2", 87, False), (10, 2, "A2", 99, True),
        (20, 2.82, "A2", 101, True), (27, 1.96, "A2", 98, False),
        (36, 2.72, "D2", 102, True), (44, 2.63, "A2", 108, True),
        (48, 1.52, "A2", 90, False), (56, 1.34, "A2", 95, False),
    ):
        o.swell(b*4-.03, beats, p, v, cym)
    for b, p, v in ((10, "D2", 74), (33, "Bb2", 52), (51, "F2", 75)):
        o.play("dr", 4*b+1, p, 2.6, v, "roll", .68, .58, .29)
    # Bring out the attack of low D with a softer stroke on the small drum.
    for b in (0, 2, 10, 20, 22, 27, 44, 46, 52.5):
        o.play("dr", b*4+.037, "D3", .47, 97, "hit", .46, .37)
    for b in (6, 8, 10, 16, 20, 23, 27, 36, 38, 40, 48, 50, 52, 53.5, 55):
        o.crash(b*4, 109 if b in (10, 20, 27, 36, 48, 52) else 99, b in (6, 10, 20, 36, 48, 52))


def ending(o):
    """One-shot only. Answer the final A with the original sustained chord."""
    t = BARS*4
    o.sing(t, 5.17, "wa", "D3 A3 F4 D5", 119)
    o.sing(t, 4.78, "a", "D2 . . .", 69)
    o.low(t, 4.9, "D2 A2 D3", 115)
    o.play("hn", t, "D4", 4.86, 112, tail=.66)
    o.play("tp", t, "A4", 3.58, 100, tail=.58)
    for k, p, v in (("cb","D2",110), ("vc","A2",104), ("va","F4",103), ("vn","D5",107)):
        o.play(k, t, p, 5, v, "vibrato", tail=.68)
    o.strike(t, "D2", 121, 3.8)
    o.crash(t, 114, True)


def score(concert=False):
    o = Orchestra()
    choir(o)
    strings(o)
    brass(o)
    percussion(o)
    if concert:
        o.swell(0, 2.54, "D2", 92, True)
        ending(o)
    params = dict(seed=173, peak_db=-1.5, room=.365, reverb_seconds=3.05)
    if concert:
        params.update(kind="sfx", length=106.5)
    else:
        params.update(kind="bgm", bpm=BPM, length=BARS*4)
    for e in o.events:
        if concert:
            e["at"] = round((e["at"]+2.75)*BEAT, 6)
            if "duration" in e:
                e["duration"] = round(e["duration"]*BEAT, 6)
        else:
            e["at"] = round((e["at"]+PICKUP) % (BARS*4), 5)
    return dict(**params, events=sorted(o.events, key=lambda e: e["at"]))
