"""Rebuild the four earlier, paired arrangements for the listening comparison."""
import random

from synthdive.band_forms import _kit
from synthdive.forms import bar_writer, measures
from synthdive.parts import shifted

TEMPO = {"britpop": 114, "britrock": 132, "jpop": 138, "jrock": 164}


def plan(name):
    japan = name.startswith("j")
    return [("verse", 8), ("pre", 8 if japan else 4), ("chorus", 8),
            ("middle", 4 if japan else 8), ("return", 8), ("turn", 4)]


def original(name):
    events = []
    rng = random.Random(0)
    for start, section, i, size in measures(plan(name)):
        _pop(bar_writer(events, rng, start), name, section, i, size)
    return dict(kind="bgm", seed=0, bpm=TEMPO[name], length=160, events=events,
                room=.14, reverb_seconds=1.45, soft_clip=.84)


# Bass line and compact guitar shapes, including common open strings.
SHAPES = {
    "G": "G1 G2 D3 G3 B3 D4", "Fadd9": "F1 F2 C3 A3 C4 G4",
    "C": "C2 C3 G3 C4 E4", "Cadd9": "C2 C3 E3 G3 D4 G4", "Cm": "C2 C3 G3 C4 Eb4 G4",
    "D": "D2 D3 A3 D4 F#4", "D/F#": "F#1 D3 A3 D4 F#4", "D7": "D2 D3 A3 C4 F#4",
    "Em": "E1 E2 B2 E3 G3 B3", "Am": "A1 A2 E3 A3 C4 E4", "Bm": "B1 B2 F#3 B3 D4",
    "A": "A1 A2 E3 A3 C#4 E4", "A/C#": "C#2 A2 E3 A3 C#4 E4",
    "A7": "A1 A2 E3 G3 C#4 E4", "F#m": "F#1 F#2 C#3 A3 C#4",
    "F#7": "F#1 F#2 C#3 E3 A#3 C#4",
}
# Harmony and lead by phrase. The refrain returns with a new second sentence.
BRIT = {
    "verse": ("G D/F# Em Cadd9 G D/F# Am D", (
        "B4 A4 G4", "F#4 A4", "G4 B4 A4 G4", "E4 D4", "B4 A4 G4", "A4 D5",
        "C5 B4 A4 G4", "F#4 A4")),
    "pre": ("Am Bm C Cm", ("A4 E5 D5 C5", "B4 F#5 E5 D5", "E5 D5 C5", "Eb5 D5 C5")),
    "chorus": ("G Fadd9 Cadd9 G Em Cadd9 Am D7", (
        "B4 D5 E5 D5", "C5 A4 G4", "E5 D5 C5", "B4 G4", "B4 D5 E5 G5", "E5 D5 C5",
        "B4 A4 G4 E4", "F#4 A4")),
    "middle": ("Em Bm C G Am Em C Cm", (
        "G4 B4", "F#4 D4", "E4 G4 C5", "B4 A4 G4", "A4 C5", "B4 G4",
        "E4 G4 C5", "Eb5 C5")),
    "return": ("G Fadd9 Cadd9 G Fadd9 C Cm G", (
        "B4 D5 E5 D5", "C5 A4 G4", "E5 D5 C5", "B4 G4", "A4 C5 E5 F5", "G5 E5 D5",
        "Eb5 D5 C5", "B4 G4")),
    "turn": ("G Fadd9 Cadd9 D7", ("D5 B4", "C5 A4", "G4 E4", "D4 F#4")),
}
JAPAN = {
    "verse": ("D A/C# Bm F#m G D/F# Em A7", (
        "F#4 A4 B4 A4", "E4 C#4 E4", "D4 F#4 A4 B4", "A4 F#4", "G4 A4 B4 D5",
        "C#5 D5 A4", "B4 A4 G4", "E4 C#4")),
    "pre": ("Bm A G D Em F#m G A7", (
        "F#4 B4", "E4 A4", "D4 G4 A4", "F#4 D4", "G4 B4 D5 B4", "A4 C#5 E5 C#5",
        "B4 D5 E5 F#5", "G5 E5 C#5")),
    "chorus": ("G A F#m Bm Em F#m G A7", (
        "D5 B4 A4 B4 F#5", "E5 D5 C#5", "A4 C#5 E5 F#5", "D5 B4", "B4 G4 A4 B4 E5",
        "C#5 A4", "B4 D5 E5 G5", "F#5 E5 C#5")),
    "middle": ("Bm A G A7", ("D5 B4", "C#5 A4", "G4 A4 B4", "D5 C#5")),
    "return": ("G A F#7 Bm Em A7 D D", (
        "D5 B4 A4 B4 F#5", "E5 D5 C#5", "A#4 C#5 E5 F#5", "D5 B4", "G4 B4 D5 E5 G5",
        "A5 G5 E5 C#5", "E5 D5 A4", "F#4 D4")),
    "turn": ("G A Bm A7", ("D5 B4", "C#5 A4", "D5 B4", "E4 C#4")),
}


def _pop(play, name, section, i, size):
    japan = name.startswith("j")
    rock = name.endswith("rock")
    if section == "clip":
        section = "chorus"
    if section == "pickup":
        section = "turn"
    progression, lines = (JAPAN if japan else BRIT)[section]
    j = i%len(lines)
    if section == "pre" and size == 4:
        j += len(lines)-4
    bass, *shape = SHAPES[progression.split()[j]].split()
    refrain = section in ("chorus", "return")
    quiet = section in ("middle", "turn")
    build = section == "pre" and i >= size-2
    # Each offbeat chord carries through the next beat. The refrain's first
    # note, strum, bass, kick and cymbal all arrive on the same downbeat.
    if quiet:
        strokes = ((0, 2.7),)
    elif build:
        strokes = ((.5, .7), (1.5, .7), (2.5, .7), (3.5, .4))
    else:
        strokes = ((0, 1.32), (1.5, .37), (2, .62), (2.75, .51), (3.5, .38))
    for k, (t, duration) in enumerate(strokes):
        if rock and not quiet:
            play("electric_guitar", t, shape[0], duration, 94 if refrain else 80, .71, -.56,
                 articulation="power_chord", drive=.46, release=.08)
        if not rock or refrain or quiet:
            up = k%2 == 1
            for m, pitch in enumerate(shape[-3:][::-1] if up else shape):
                play("acoustic_guitar", t+m*.014, pitch, duration, 78 if up else 87,
                     .48 if rock else .65, .51, release=.14)
    if not rock or quiet:
        for k, pitch in enumerate(shape[-3:]):
            if japan:
                play("strings", 0, pitch, 3.64, 72 if refrain else 62, .43, -.4+k*.12)
            else:
                play("electric_guitar", .5+k*.5, pitch, 1.38, 77, .45, -.49,
                     articulation="picking", drive=.08, release=.21)
    if not quiet:
        bass_hits = (0, .75, 1.5, 2, 2.75, 3.5) if japan or rock else (0, 1.5, 2, 3.5)
        # A high bass root can put an octave pickup above the recorded range.
        pickup = {"C#2": "E2", "D2": "A2"}.get(bass, shifted(bass, 12))
        for k, t in enumerate(bass_hits):
            pitch = pickup if k == len(bass_hits)-1 else bass
            play("pick_bass" if rock else "finger_bass", t, pitch, .4 if rock or t else .72 if japan else 1.05,
                 96 if not k else 84, 1.03, release=.093)
        for t in ((0, 1.5, 2.75) if rock or refrain else (0, 2.5)):
            _kit(play, "kick", t, 93, 1.32)
        for t in (1, 3):
            _kit(play, "snare", t, 94 if rock else 85, .81, .66)
        for k in range(8):
            _kit(play, "open_hat" if refrain and k%2 else "closed_hat", k/2, 58 if k%2 else 70,
                 .32, .37, -.22)
        if refrain and not i:
            _kit(play, "crash", 0, 89, .47, 2.55, .28)
    if section in ("pre", "middle") and i == size-1:
        for k, piece in enumerate(("snare", "high_tom", "low_tom")):
            _kit(play, piece, 3.25+.25*k, 85+k*5, .71)
    line = lines[j].split()
    rhythm = {2: ((0, 2.4), (2.5, 1.16)),
              3: ((0, .71), (.75, 1.19), (2, 1.73)),
              4: ((0, 1.41), (1.5, .44), (2, .68), (2.75, 1.07)),
              5: ((0, .68), (.75, .48), (1.25, .24), (1.5, .89), (2.5, 1.42))}[len(line)]
    if build:
        rhythm = ((.5, .66), (1.5, .66), (2.5, .68), (3.5, .41))[:len(line)]
    elif section == "verse" and len(line) == 3:
        rhythm = ((.5, .87), (1.5, .45), (2.25, 1.27))
    guitar = rock or not japan
    for k, (pitch, (t, gate)) in enumerate(zip(line, rhythm, strict=True)):
        if guitar and not quiet:
            play("electric_guitar", t, pitch, gate, 95 if not k else 88, .94, .05,
                 articulation="picking", drive=.29 if rock else .13, release=.19)
        if not guitar or quiet or section == "return":
            play("piano", t, pitch, gate, 91 if not k else 85, .76 if guitar and not quiet else 1.24, -.12)
