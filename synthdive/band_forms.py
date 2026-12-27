"""Swing, shuffle and guitar-band songs for the built-in players."""
import random

from .forms import bar_writer, measures

TEMPO = {"jazz": 132, "blues": 96, "britpop": 90, "britrock": 128, "jpop": 120, "jrock": 180}


def _kit(play, piece, t, v, gain, length=.42, pan=0):
    play("drums", t, None, length, v, gain, pan, piece=piece)


# Four bass steps, upper voices and melody. F/C -> F/B -> E/B in the
# piano connects Dm9, G13 and Cmaj9. The walking bass approaches from below.
HEAD = (
    ("D2 F2 A2 F#2", "F3 C4 E4", "A4 C5 B4 A4"),
    ("G2 B2 D3 B1", "F3 B3 E4", "F4 Ab4 G4"),
    ("C2 E2 G2 B1", "E3 B3 D4", "E4 G4 B4 D5"),
    ("C2 G2 E2 G#1", "E3 B3 D4", "C5 B4 G4"),
    ("A1 C2 E2 G#1", "G3 C4 E4", "E4 G4 F4 E4"),
    ("A1 C#2 E2 C#2", "G3 C#4 F4", "G4 F4 E4"),
    ("D2 A2 C3 F#2", "F3 C4 E4", "D4 F4 A4 C5"),
    ("G2 F2 D2 C#2", "F3 B3 D4", "B4 A4 G4"),
)
BRIDGE = (
    ("G1 Bb1 D2 B1", "F3 Bb3 D4", "D5 F5 Eb5 D5"),
    ("C2 E2 G2 E2", "E3 Bb3 D4", "C5 Bb4 G4"),
    ("F2 A2 C3 E2", "E3 A3 C4", "A4 C5 E5 G5"),
    ("F2 C3 A2 D#2", "E3 A3 C4", "F5 E5 C5"),
    ("E2 G2 B2 G#1", "D3 G3 B3", "B4 A4 G4 E4"),
    ("A1 E2 G2 C#2", "C#3 G3 Bb3", "C#5 Bb4 A4"),
    ("D2 F2 A2 F#2", "C3 F3 A3", "F4 A4 C5 E5"),
    ("G2 B2 A2 C#2", "B2 F3 Ab3", "D5 B4 Ab4"),
)
# Quick change to D7. The call returns over IV, the last line answers it.
BLUES = (
    ("A1 C#2 E2 F#2", "G3 C#4 E4", "A3 C4 C#4 E4"),
    ("D2 F#2 A2 Ab2", "F#3 C4 E4", "G4 E4 D4"),
    ("A1 E2 F#2 G2", "G3 C#4 E4", "C4 C#4 A3"),
    ("A1 C#2 E2 Eb2", "G3 C#4 E4", "E4 G4"),
    ("D2 F#2 A2 C3", "F#3 C4 E4", "A3 C4 D4 E4"),
    ("D2 A2 F#2 Eb2", "F#3 C4 E4", "G4 E4 D4"),
    ("A1 E2 F#2 G2", "G3 C#4 E4", "C4 C#4 A3"),
    ("A1 C#2 E2 F2", "G3 C#4 E4", "C4 E4"),
    ("E2 G#2 B2 Eb2", "G#3 D4 E4", "B4 A4 G4 G#4"),
    ("D2 F#2 A2 G#1", "F#3 C4 E4", "A4 F#4 D4"),
    ("A1 C#2 E2 Eb2", "G3 C#4 E4", "C4 C#4 A3"),
    ("E2 D2 B1 G#1", "G#3 D4 E4", "G4 G#4"),
)
SOLO = ("E4 G4 A4 C5", "B4 A4 F#4", "E4 Eb4 D4 C4", "C#4 E4 G4",
        "A4 C5 A4 G4", "F#4 D4 C4", "E4 G4 A4 C5", "C#5 A4 G4",
        "G#4 B4 D5 E5", "D5 A4 F#4", "E4 Eb4 D4 C4", "B3 D4 G#4")


def _swing(play, blues, section, i, size):
    solo = section in ("variation", "solo")
    bridge = section in ("bridge", "pickup")
    if blues:
        j = 12-size+i if section == "pickup" else i
        bass, chord, line = BLUES[j]
    else:
        j = i%8
        bass, chord, line = (BRIDGE if bridge else HEAD)[j]
    if blues and solo:
        line = SOLO[j]
    if not blues and solo:
        line = ("A4 C5 E5 F5", "E5 D5 B4", "G4 B4 C5 E5", "D5 B4 G4",
                "E4 C5 B4 A4", "C#5 E5 G5", "F5 E5 D5 C5", "B4 A4 Ab4")[j]
        if j == 7:
            bass = "G2 F2 E2 F#2"
    if not blues and section == "return" and j >= 4:
        bass, chord, line = (
            HEAD[0], HEAD[1], ("C2 E2 G2 G#2", "E3 B3 D4", "C5 B4 G4 E4"),
            ("A2 E2 C#2 C#2", "G3 C#4 F4", "E4 C#4 A3"))[j-4]
    stop_time = blues and solo and i < 4
    for k, pitch in enumerate(bass.split()):
        if (bridge and i < size-2 and k%2) or (stop_time and k):
            continue
        play("finger_bass" if blues else "solo_contrabass", k, pitch, .84 if not bridge else .96,
             96 if not k else 86, 1.1, .03, **({} if blues else {"articulation": "pizzicato"}))
    # Offbeat comping leaves the sax or guitar room to breathe.
    if stop_time:
        comp = (0,)
    elif bridge:
        comp = (0, 2+2/3)
    elif blues:
        comp = (2/3, 2, 3+2/3)
    else:
        comp = (2/3, 2+2/3) if j%2 else (0, 1+2/3)
    for t in comp:
        for k, pitch in enumerate(chord.split()):
            play("piano", t+k*.013, pitch, .26 if t > 3 else .6, 77, .68, -.32+k*.12)
    v = "electric_guitar" if blues else "tenor_sax"
    if solo or (blues and j%4 == 3):
        v = "piano" if blues else "vibraphone"
    if bridge and not blues:
        v = "muted_trumpet"
    rhythm = {2: ((2, .51), (2+2/3, .82)),
              3: ((0, 1.45), (1+2/3, .29), (2, .89)),
              4: ((2/3, .31), (1, .62), (1+2/3, .32), (2, 1.21))}[len(line.split())]
    if section == "return" and j%4 == 0:
        rhythm = ((0, 1.45), (1+2/3, .31), (2, .56), (2+2/3, .86))
    for pitch, (t, gate) in zip(line.split(), rhythm, strict=True):
        opts = dict(articulation="picking", drive=.21) if v == "electric_guitar" else {}
        play(v, t, pitch, gate, 86 if t%1 == 0 else 78, .94, .14, release=.21, **opts)
        if section == "return" and j%2 == 0:
            play("piano" if blues else "vibraphone", t, pitch, gate, 72, .48, -.33)
    if stop_time:
        _kit(play, "kick", 0, 90, 1.1)
        _kit(play, "snare", 0, 82, .61)
        return
    if section == "return" and not i:
        _kit(play, "crash", 0, 80, .38, 2.4)
    for beat in range(4):
        if not bridge or beat%2 == 0:
            _kit(play, "closed_hat" if blues else "ride", beat, 71, .36, .82, .29)
        if beat%2:
            _kit(play, "snare" if blues else "cross_stick", beat, 78, .53)
        if blues or beat%2:
            _kit(play, "closed_hat" if blues else "ride", beat+2/3, 54, .29, .41, .29)
    for t in (0, 2):
        _kit(play, "kick", t, 80 if blues else 69, 1.1 if blues else .84)
    if i == size-1:
        _kit(play, "low_tom", 3+2/3, 84, .68)


def band(name, seed, bpm, plan):
    if name not in ("jazz", "blues"):
        from .band_session import arrange
        return arrange(name, seed, TEMPO[name] if bpm is None else bpm, plan)
    events = []
    rng = random.Random(seed)
    for start, section, i, size in measures(plan):
        _swing(bar_writer(events, rng, start), name == "blues", section, i, size)
    return dict(kind="bgm", seed=seed, bpm=TEMPO[name] if bpm is None else bpm,
                length=4*sum(size for _, size in plan), events=events, room=.14, reverb_seconds=1.45, soft_clip=.84)
