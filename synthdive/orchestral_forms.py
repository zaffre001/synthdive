"""Four D-minor scores. A solo middle interrupts the pulse before the reprise."""
import random

from .forms import bar_writer, measures
from .parts import shifted

TEMPO = {"bastion": 116, "chamber": 92, "windswept": 104, "clocktower": 114}
# Bass, fifth, inner voices, upper anchor.
HARMONY = {
    "Dm": "D2 A2 F3 A3 D4", "F": "F2 C3 F3 A3 C4", "Bb": "Bb2 F3 D3 F3 Bb3",
    "Gm": "G2 D3 G3 Bb3 D4", "A": "A2 E3 G3 A3 C#4", "C": "C2 G2 E3 G3 C4",
    "Am": "A2 E3 A3 C4 E4", "G": "G2 D3 G3 B3 D4", "Edim": "E2 Bb2 G3 Bb3 E4",
}

# Opening question. The other ensembles keep the contour of their short presets.
# A sequence of durations places the phrase on the beat, negative values rest.
HEADS = {
    "bastion": (
        ("Dm", "A3 D4 E4 F4 A4", (1, .75, .25, .5, 1.5)),
        ("F", "G4 F4 C4", (.5, 1.75, 1.25, -.5)),
        ("Gm", "A4 G4 F4 D4", (.5, 1.25, .75, 2.5)),
        ("A", "C#4 A3 E4", (-1, 1.5, .5, .75, -.25)),
    ),
    "chamber": (
        ("Dm", "D4 E4 F4 E4", (1.5, .5, 1.25, .75)),
        ("Bb", "D4 C4 D4 E4", (1.5, .5, 1.25, .75)),
        ("Gm", "F4 G4 Bb4 D5", (1, .5, 1, 2.5)),
        ("A", "C#5 B4 A4", (-1, 1, .5, 1.25, -.25)),
    ),
    "windswept": (
        ("Dm", "A4 B4 C5 B4 A4", (1, .5, 1, .5, .75, -.25)),
        ("G", "G4 A4 B4 A4 G4", (1, .5, 1, .5, .75, -.25)),
        ("Bb", "F4 G4 A4 Bb4 D5", (1, .5, .5, .5, 2.5)),
        ("A", "C#5 D5 E5", (-1, 1, .5, 1, -.5)),
    ),
    "clocktower": (
        ("Dm", "A4 D5 F5 E5", (1, .5, 1.25, .85, -.4)),
        ("Bb", "D5 C5 A4 F4", (1, .5, 1.25, .85, -.4)),
        ("Gm", "G4 Bb4 G5 D5", (1, .5, 1, 2.5)),
        ("A", "C#5 B4 A4", (-1, .5, .5, 1.5, -.5)),
    ),
}
ANSWER = (
    ("Bb", "F4 Bb4 C5 D5", (1, .75, .25, 2)),
    ("F", "C5 A4 F4", (1.5, .5, 1.5, -.5)),
    ("Edim", "G4 F4 E4 G4", (-.5, 1, .5, .75, 1.25)),
    ("A", "Bb4 A4 E4", (.5, 1.5, 1.5, -.5)),
)
# Shorten the opening leap, shift its accents, then climb out of the sequence.
DEVELOPMENT = (
    ("Dm", "A4 D5 A4 D5", (-.5, .5, .75, .5, 1.5, -.25)),
    ("C", "G4 C5 G4 C5", (-.5, .5, .75, .5, 1.5, -.25)),
    ("Bb", "F4 Bb4 C5 D5 F5", (-.5, .5, .75, .25, .75, 1.25)),
    ("Am", "E5 D5 C5", (1.5, .5, 1.5, -.5)),
    ("Gm", "D5 G5 F5 D5", (-.5, .5, .75, .5, 1.75)),
    ("Dm", "A4 D5 F5 E5", (-.5, .5, .75, .5, 1.75)),
    ("Bb", "D5 C5 Bb4 A4", (.75, .75, 1, 1.5)),
    ("C", "G4 E4 G4", (1.5, .5, 1, -1)),
)
MIDDLE = (
    ("F", "A4 C5", (3, 1)), ("Am", "B4 A4 E4", (.75, 1.75, 1.25, -.25)),
    ("Bb", "D4 F4 A4", (1.5, .5, 2)), ("C", "G4", (3, -1)),
    ("Gm", "Bb4 A4 G4", (1.5, .5, 2)), ("Dm", "F4 A4", (2.5, 1.5)),
    ("Edim", "Bb4 G4 D5", (1.5, 1, 2.5)), ("A", "C#5 E5", (-1, 1.5, 1, -.5)),
)
CODA = (
    ("Bb", "F4 Bb4 C5 D5 F5", (1, .75, .25, .5, 1.5)),
    ("Gm", "A5 G5 D5", (.5, 2, 1.5)),
    ("A", "E5 D5 C#5 E5", (.75, .75, 1, 1.5)),
    ("Dm", "D5 A4", (2.75, -.75, .5)),
)


def _line(play, name, section, i, pitches, rhythm):
    quiet = section == "middle"
    loud = section == "reprise"
    if name == "bastion":
        voice = {"theme": "horn", "development": "strings", "middle": "oboe",
                 "reprise": "trumpet"}[section]
    elif name == "clocktower":
        voice = "upright_piano" if quiet else "solo_violin"
    elif name == "windswept":
        voice = "clarinet" if quiet else "trumpet" if loud else ("flute", "clarinet")[i//2 % 2]
    else:
        voice = "strings"
    options = {}
    if name in ("chamber", "windswept"):
        options = dict(articulation="legato", line="theme")
    if name == "clocktower" and not quiet:
        options = dict(articulation="vibrato")
    t = 0
    notes = iter(pitches.split())
    for gate in rhythm:
        if gate > 0:
            pitch = next(notes)
            # At the return, lift only the low opening. Let the high answer
            # grow into its own peak and release to the tonic.
            if loud and i < 4 and name in ("bastion", "chamber"):
                pitch = shifted(pitch, 12)
            v = (78 if quiet else 93 if loud else 86) + (4 if t == 0 else 0)
            play(voice, t, pitch, gate, v, .92 if not loud else .8, -.12, release=.2, **options)
            if name == "bastion" and loud:
                play("strings", t, pitch, gate, v, .64, -.31, release=.28)
                play("horn", t, shifted(pitch, -12), gate, v, .71, .18, release=.2)
            elif name == "clocktower" and loud and t in (0, 1.5, 2.5):
                play("xylophone", t, shifted(pitch, 12), .25, 74, .36, .32)
            elif name == "windswept" and loud:
                play("flute", t, pitch, gate, 84, .68, .22)
            elif name == "chamber" and loud:
                play("strings", t, shifted(pitch, -12), gate, 82, .69, .26)
        t += abs(gate)


def _accompany(play, name, section, i, size, chord):
    bass, fifth, low, mid, top = HARMONY[chord].split()
    quiet = section == "middle"
    last = i == size-1
    loud = section == "reprise"
    # Displace three accents against four even beats near the end of the
    # middle. Both lines return to beat one together.
    cross = quiet and i >= size-2
    pulse = (0, 4/3, 8/3) if cross else (0, .5, 1.5, 2.25, 2.75, 3.5)
    if name == "clocktower":
        play("solo_contrabass", 0, bass, 3.6 if quiet else .6, 85, .81, .06,
             articulation="sustain" if quiet else "pizzicato")
        for pitch, voice, side in ((low, "cello_section", .24), (mid, "viola_section", -.26)):
            if quiet:
                play(voice, 0, pitch, 3.7, 70, .41, side, articulation="vibrato")
            else:
                for t in (.5, 1.5, 2.5, 3.25):
                    play(voice, t, pitch, .28, 78, .43, side, articulation="spiccato")
        if not quiet or cross:
            for beat in range(4):
                play("log_drum", beat, None, .32, 73, .34, .23, articulation="low" if not beat%2 else "high")
            for t in pulse if cross else (.25, 1.25, 2.25, 3.25):
                play("maracas", t, None, .25, 71, .23, -.31)
        if i == 0 and not quiet:
            play("tubular_bells", 0, shifted(top, 12), 1.6, 77, .34, .16, release=2.3)
        if i%2 and not quiet and not last:
            for j, pitch in enumerate((top, low, top)):
                play("piccolo", 3+j/3, shifted(pitch, 36 if j == 1 else 24), .23, 74, .32, .29,
                     articulation="staccato")
        return
    winds = name == "windswept"
    play("trombone" if winds else "strings", 0, bass, 3.65, 72 if quiet else 83, .7, .18)
    play("horn" if winds else "strings", 0, mid, 3.72, 65 if quiet else 73, .46, -.32)
    if not quiet or cross:
        for j, t in enumerate(pulse):
            if loud and last and t >= 2:
                break
            pitch = (fifth, low, mid, low, fifth, top)[j]
            if winds:
                play("bassoon", t, pitch, .33, 84, .77, .27, articulation="staccato")
            else:
                play("spiccato", t, pitch, .3, 87 if j%2 == 0 else 75, .7, .31, release=.14)
    if quiet:
        for j in range(4 if cross else 3):
            pitch = (low, mid, top, mid)[j]
            play({"windswept": "oboe", "chamber": "pizzicato"}.get(name, "harp"),
                 j if cross else (0, 1.5, 2.5)[j], shifted(pitch, 12) if winds else pitch,
                 .7, 71 if not cross else 81, .59, -.23)
    if name == "chamber" and not quiet:
        play("strings", .5, top, 3.28, 69, .36, -.39, articulation="tremolo")
    if name != "bastion":
        return
    if not quiet:
        play("concert_bass_drum", 0, None, 1.05, 99 if loud else 90, .7, release=.93)
        play("timpani", 0, "C3" if bass == "C2" else bass, .9, 97, .81, -.2, release=.46)
        if loud or section == "development":
            play("concert_bass_drum", 1.5, None, .45, 88, .6, articulation="muted")
            play("timpani", 2.75, fifth, .39, 87, .72, -.12, articulation="damped")
        if not i:
            play("orchestral_cymbal", 0, None, 1.6, 85, .54, .2, release=1.5)
    if last and (quiet or section == "theme"):
        play("timpani", 1, bass, 3, 103, .77, -.15, articulation="crescendo")
        play("orchestral_cymbal", 2, None, 2, 87, .68, .21, articulation="crescendo", release=1.35)


def orchestral(name, seed, bpm, plan):
    rng = random.Random(seed)
    events = []
    for start, section, i, size in measures(plan):
        play = bar_writer(events, rng, start)
        if section == "pickup":
            play("upright_piano" if name == "clocktower" else "bassoon" if name == "windswept" else "pizzicato",
                 0, "A2", 1.5, 78, .8)
            continue
        if section == "middle":
            phrase = MIDDLE[-size:]
        elif section == "development":
            phrase = DEVELOPMENT[-size:]
        else:
            phrase = HEADS[name] + (CODA if section == "reprise" else ANSWER)
        chord, line, rhythm = phrase[i]
        _line(play, name, section, i, line, rhythm)
        _accompany(play, name, section, i, size, chord)
    return dict(kind="bgm", seed=seed, bpm=TEMPO[name] if bpm is None else bpm,
                length=4*sum(size for _, size in plan), events=events, room=.19, reverb_seconds=2.1)
