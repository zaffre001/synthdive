"""Written answers, contrasting phrases and cadences for the instrumental presets.

Each row pairs one bass/harmony per bar with a top line. The instrumentalists
choose the rhythm and register. The original performances supply the questions.
"""

# Bass and inner voices, kept close enough to connect between chord changes.
VOICINGS = {
    "C": "C2 G3 C4 E4", "Cmaj": "C2 G3 B3 E4", "C7": "C2 G3 Bb3 E4",
    "Cm": "C2 G3 Bb3 Eb4", "C/E": "E2 G3 C4 E4", "C#dim": "C#2 G3 Bb3 E4",
    "Dm": "D2 A3 D4 F4", "Dm7": "D2 F3 A3 C4", "D7": "D2 F#3 A3 C4",
    "D": "D2 F#3 A3 D4", "D/F#": "F#1 A3 D4 F#4", "D/A": "A1 F#3 A3 D4",
    "Eb": "Eb2 G3 Bb3 Eb4", "Ebmaj": "Eb2 G3 Bb3 D4", "Edim": "E2 G3 Bb3 D4",
    "Em": "E2 G3 B3 E4", "Em7": "E2 G3 B3 D4", "E7": "E2 G#3 B3 D4",
    "Em/B": "B1 G3 B3 E4", "Em/G": "G1 G3 B3 E4",
    "F": "F2 A3 C4 F4", "Fmaj": "F2 A3 C4 E4", "F7": "F2 A3 C4 Eb4",
    "F/A": "A1 F3 A3 C4", "F#dim": "F#1 A3 C4 E4", "F#7": "F#1 A#3 C#4 E4",
    "G": "G1 G3 B3 D4", "G7": "G1 F3 B3 D4", "G/B": "B1 G3 B3 D4",
    "Gm": "G1 G3 Bb3 D4", "Gm7": "G1 F3 Bb3 D4", "Gm/Bb": "Bb1 G3 Bb3 D4",
    "Ab": "Ab1 Ab3 C4 Eb4", "Am": "A1 A3 C4 E4", "Am7": "A1 G3 C4 E4",
    "Am/C": "C2 A3 C4 E4", "A7": "A1 G3 C#4 E4", "A7/C#": "C#2 G3 A3 E4",
    "Bb": "Bb1 F3 Bb3 D4", "Bbmaj": "Bb1 F3 A3 D4", "Bb/D": "D2 F3 Bb3 D4",
    "Bm": "B1 F#3 B3 D4", "Bm7": "B1 A3 D4 F#4", "B7": "B1 A3 D#4 F#4",
}


def phrase(chords, melody):
    return tuple(zip(chords.split(), (line.split() for line in melody), strict=True))


# At the end of each bridge the tonic is prepared over IV or ii, tied
# across V7 and released onto its third. A shorter answer closes on I.
D_BRIDGE = phrase("F Am Bb F/A Gm Dm7 Edim A7", (
    "A4 C5", "B4 A4 E4", "F4 Bb4 C5 D5", "C5 A4", "Bb4 A4 G4", "F4 E4 D4",
    "E4 G4 D5", "C#5 E5"))
D_END = phrase("Bb Gm A7 Dm", ("D5 F5 G5 F5", "Bb4 A4 G4", "E4 G4 C#5", "D5 A4 D4"))
D_ANSWER = phrase("Gm Dm7 Bb A7", ("Bb4 A4 G4 D5", "C5 A4 F4", "D4 F4 A4 Bb4", "B4 A4 G4 C#5"))
LYRIC = phrase("Dm C/E F Gm Bb F/A Gm A7", (
    "A4 D5 E5 F5 A5", "G5 E5 C5", "A4 C5 D5 E5 F5", "Eb5 D5 Bb4",
    "D5 F5 A5 G5", "F5 C5 A4", "Bb4 A4 G4", "E4 C#5"))
SYNTH = phrase("Bb F C Dm Gm Bb Edim A7", (
    "F4 D5 C5 Bb4", "A4 C5 F5", "E5 D5 C5 G4", "A4 D5", "D5 Bb4 A4 G4",
    "F4 A4 Bb4 D5", "E5 D5 Bb4 G4", "A4 B4 C#5 E5"))
DUET = phrase("Bb C Dm Am Gm F Edim A7", (
    "D4 F4 A4 Bb4", "G4 E4 C4", "A3 D4 E4 F4", "E4 C4", "D4 G4 A4 Bb4",
    "A4 G4 F4", "E4 G4 Bb4 G4", "A4 E4 C#4"))

C_BRIDGE = phrase("Am Em F C/E Dm Am7 Dm7 G7", (
    "C5 B4 A4", "G4 B4", "A4 C5 E5", "D5 C5 G4", "A4 F4 D4",
    "E4 G4 A4", "F4 A4 C5", "B4 D5"))
C_END = phrase("F Dm G7 C", ("A4 C5 E5 F5", "D5 A4 F4", "G4 A4 B4", "C5 G4 E4"))
C_ANSWER = phrase("Dm7 Em7 F G7", ("F4 A4 C5", "B4 G4 E4", "A4 C5 F5 E5", "D5 C5 B4"))
BELLS = phrase("Am7 Em F C/E Dm G7 Em7 A7", (
    "A4 C5 E5 G5", "E5 B4 G4", "A4 C5 E5 D5", "C5 G4", "D4 F4 A4", "B4 A4 G4",
    "B4 D5 G5", "E5 C#5 A4"))

G_ANSWER = phrase("Am7 Bm7 C D7", ("C5 B4 A4 E5", "D5 B4 F#4", "G4 E5 D5 C5", "B4 A4 F#4"))
G_BRIDGE = phrase("Em Bm C G/B Am7 Em7 C D7", (
    "B4 G4", "F#4 A4 B4", "E5 D5 C5", "B4 D5", "C5 B4 A4", "B4 E5 D5",
    "E5 D5 G4", "F#4 A4"))
G_END = phrase("C Am D7 G", ("E5 G5 A5 G5", "E5 C5 A4", "D5 C5 F#4", "G4 B4 G4"))
MALLETS = phrase("C G/B Am D7 Em7 Bm C D7", (
    "E5 C5 G4 B4", "D5 B4 G4", "A4 C5 E5 A5", "G5 F#5 D5", "B4 E5 G5",
    "F#5 D5 B4", "C5 B4 G4", "A4 B4 A4 F#4"))

LATIN = phrase("Fmaj Bbmaj Em7 A7 Dm7 G7 Cmaj A7", (
    "A4 C5 E5 G5", "F5 D5 A4", "G4 B4 D5 E5", "C#5 A4", "F4 A4 D5",
    "B4 D5 G5", "E5 D5 C5", "Bb4 A4 G4 C#5"))
MARKET = phrase("Dm7 G7 Cmaj A7", ("F4 A4 C5 D5", "B4 A4 G4", "E4 G4 B4 C5", "E5 D5 C#5"))
NIGHT = phrase("Em7 A7 Dm7 G7 Am7 D7 G7 A7", (
    "G4 B4 D5 F#5 E5", "C#5 B4 A4 E4", "F4 A4 C5 E5 D5", "B4 F4",
    "E4 A4 C5 B4", "A4 C5 F#5 E5", "D5 B4 A4 G4", "G4 Bb4 C#5 E5"))
BLUE = phrase("Ebmaj F7 Dm7 G7 Cm F7 Bbmaj G7", (
    "G4 Bb4 F5 Eb5", "D5 C5 A4", "F4 A4 D5 C5", "B4 Ab4 G4", "Eb4 G4 Bb4 D5",
    "C5 A4 F4", "D4 F4 A4 C5 D5", "B4 Ab4 F4"))
BLUE_BRIDGE = phrase("Ab Eb Gm7 C7 F7 Ab Ab G7", (
    "C5 Eb5", "D5 Bb4 G4", "F4 G4 Bb4 D5", "C5 G4", "A4 C5 Eb5", "Eb5 C5 Ab4",
    "Ab4 Eb5 C5", "B4 D5"))
BLUE_END = phrase("Eb Ab G7 Cm", ("Bb4 G4 Bb4 Eb5", "C5 Bb4 Ab4", "F4 Ab4 B4", "C5 G4 Eb4"))

E_ANSWER = phrase("Am7 Em/G C B7", ("E4 A4 C5 B4", "G4 E4 B3", "C4 E4 G4 B4", "A4 F#4 D#4"))
E_BRIDGE = phrase("G D/F# Em7 Bm Am7 Em/G Am B7", (
    "B4 D5", "C5 B4 A4", "G4 B4 E5", "D5 B4", "A4 C5 B4 A4", "G4 F#4 E4",
    "C4 A3 E4", "D#4 F#4"))
E_END = phrase("C Am B7 Em", ("G4 C5 D5 E5", "C5 A4 E4", "F#4 A4 D#4", "E4 B3 E4"))
FIELD = phrase("G D/F# Em C Am Em/G C D7", (
    "B4 D5 E5 G5", "F#5 D5 A4", "B4 E5 G5 A5", "G5 E5", "E5 D5 C5 B4 A4",
    "B4 G4 E4", "G4 C5 E5", "D5 A4 F#4"))
ROCK = phrase("C G D Em C Am D B7", (
    "G4 C5 D5 E5", "D5 B4 G4", "A4 D5 F#5 E5", "E5 B4", "G4 C5 E5 G5",
    "A5 E5 C5", "D5 A4 F#4", "F#4 A4 D#5"))
DRIVE = phrase("Cmaj D Bm7 Em7 Am7 G F#dim B7", (
    "G4 E4 G4 B4", "A4 F#4 D4", "F#4 A4 B4", "G4 F#4 E4", "E4 G4 A4 C5",
    "B4 G4 D4", "E4 C4 A3", "B3 C4 D#4"))

FUNK = phrase("Dm7 G7 Cmaj E7 Fmaj G7 Am7 A7", (
    "F4 A4 C5 A4", "B4 G4 F4", "E4 G4 B4 D5", "B4 G#4 E4", "A4 C5 E5", "D5 B4 G4",
    "E4 A4 G4", "C#5 B4 A4"))
FUNK_BRIDGE = phrase("Dm7 G7 Cmaj Fmaj Bm7 Am Dm E7", (
    "A4 F4", "D4 F4 G4", "E4 G4 B4", "A4 E4", "F#4 D4 B3", "C4 E4 A4",
    "F4 D4 A4", "G#4 B4"))
FUNK_ANSWER = phrase("Fmaj Cmaj Dm E7", ("A4 E4 C4", "D4 E4 G4", "A4 F4 D4", "E4 F4 G#4"))
FUNK_END = phrase("Fmaj Dm E7 Am", ("A4 C5 E5 F5", "D5 A4 F4", "B4 D5 G#4", "A4 E4 A3"))

# Answer (None when the source has eight distinct bars), contrasting line,
# bridge back to the home key, and new final sentence.
SONGS = {
    "drift": (D_ANSWER, SYNTH, D_BRIDGE, D_END),
    "pursuit": (D_ANSWER, SYNTH, D_BRIDGE, D_END),
    "nocturne": (None, LYRIC, D_BRIDGE, D_END),
    "grove": (None, LYRIC, D_BRIDGE, D_END),
    "piano_study": (D_ANSWER, LYRIC, D_BRIDGE, D_END),
    "waterlily": (C_ANSWER, BELLS, C_BRIDGE, C_END),
    "raindrops": (G_ANSWER, MALLETS, G_BRIDGE, G_END),
    "boardwalk": (G_ANSWER, MALLETS, G_BRIDGE, G_END),
    "plaza": (MARKET, LATIN, D_BRIDGE, D_END),
    "lanterns": (C_ANSWER, BELLS, C_BRIDGE, C_END),
    "trail": (None, FIELD, E_BRIDGE, E_END),
    "legato": (D_ANSWER, DUET, D_BRIDGE, D_END),
    "electric": (D_ANSWER, DUET, D_BRIDGE, D_END),
    "afterglow": (E_ANSWER, FIELD, E_BRIDGE, E_END),
    "overdrive": (E_ANSWER, ROCK, E_BRIDGE, E_END),
    "pocket": (FUNK_ANSWER, FUNK, FUNK_BRIDGE, FUNK_END),
    "backbeat": (FUNK_ANSWER, FUNK, FUNK_BRIDGE, FUNK_END),
    "nightbus": (None, NIGHT, D_BRIDGE, D_END),
    "fm_drive": (E_ANSWER, DRIVE, E_BRIDGE, E_END),
    "blue_hour": (None, BLUE, BLUE_BRIDGE, BLUE_END),
    "pick_riff": (None, ROCK, E_BRIDGE, E_END),
    "pick_band": (None, ROCK, E_BRIDGE, E_END),
    "pick_solo": (None, ROCK, E_BRIDGE, E_END),
}
