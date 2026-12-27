"""Black Gate — an original, unaccompanied boss cue, 4/4 at 136 BPM."""
import random

from synthdive.choir import SECTIONS


def black_gate():
    rng = random.Random(17)
    events = []
    beat = 60/136

    def sing(at, length, syllable, notes, velocity):
        # A dot leaves that desk breathing, or sustaining its previous note.
        for i, pitch in enumerate(notes.split()):
            if pitch == ".":
                continue
            short = length < .82
            events.append(dict(
                voice=SECTIONS[i], pitch=pitch, articulation=syllable,
                at=round(.03+at*beat+rng.uniform(-.013, .013), 4),
                duration=round(length*beat, 4), velocity=velocity+rng.randint(-2, 2),
                gain=(1.17, .94, .79, .72)[i], pan=(.15, -.25, .33, -.38)[i],
                attack=.016 if short else .055,
                release=.19 if short else .38 if length < 2 else .61))

    # The two halves of the choir interrupt one another over a low D.
    sing(0, 1.32, "wa", "D3 A3 D4 F4", 112)
    sing(1.5, .42, "o", "D3 A3 . .", 88)
    sing(2, .72, "a", "D3 A3 . .", 103)
    sing(2.5, 1.32, "o", ". . C4 G4", 85)
    sing(3.5, .34, "o", "D3 . . .", 76)
    sing(4, 2.7, "wa", ". . D4 A4", 105)
    sing(4, .83, "o", "Bb2 F3 . .", 110)
    sing(5.5, .44, "o", "F3 Bb3 . .", 88)
    sing(6, .79, "a", "G2 Bb3 . .", 103)
    sing(7, .66, "u", "A2 E3 C#4 E4", 88)

    sing(8, 3.63, "a", ". . F4 D5", 109)
    sing(8, 1.18, "wa", "D3 A3 . .", 114)
    sing(9.5, .36, "o", "A2 . . .", 84)
    sing(10, .74, "o", "D3 A3 . .", 103)
    sing(11, .38, "a", "F3 . . .", 81)
    sing(11.5, .37, "o", "D3 . . .", 90)
    sing(12, 1.28, "wa", "Eb3 Bb3 G4 C5", 112)
    sing(13.5, .38, "a", "Eb3 . G4 Bb4", 94)
    sing(14, 1.24, "o", "A2 E3 E4 A4", 109)

    # A breath, then the closed vowel carries a quieter inner line.
    sing(16, 5.28, "u", "D3 . . .", 81)
    sing(16, 2.74, "u", ". . A3 F4", 76)
    sing(17.5, 1.38, "o", ". D4 . .", 75)
    sing(19, 2.26, "o", ". C4 G3 Eb4", 83)
    sing(21.5, .52, "u", "D3 . . .", 77)
    sing(22, .38, "o", "F3 C4 . .", 86)
    sing(22.5, .38, "o", "G3 D4 . .", 89)
    sing(23, .74, "a", "A2 E4 A4 .", 105)

    # Wider voicings on the return, with an exposed upper voice over the low call.
    sing(24, 2.74, "wa", "Bb2 F3 D4 D5", 116)
    sing(25.5, .38, "o", "Bb2 . . .", 81)
    sing(27, .68, "a", "C3 G3 Eb4 C5", 104)
    sing(28, .94, "o", "D3 A3 F4 A4", 107)
    sing(29, .39, "o", "D3 A3 . .", 91)
    sing(29.5, .39, "o", "D3 A3 . .", 84)
    sing(30, 1.68, "a", "G3 D4 Bb4 G5", 108)
    sing(32, 1.28, "o", "Eb3 G3 Bb4 F5", 104)
    sing(33.5, .4, "a", "Eb3 Bb3 G4 Eb5", 95)
    sing(34, 1.36, "wa", "D3 A3 F4 D5", 116)
    sing(36, .62, "o", "A2 E3 C#4 A4", 106)
    sing(37, .35, "o", "A2 E3 . .", 89)
    sing(37.5, .37, "a", "A2 A3 . .", 91)
    sing(38, 1.13, "a", "A2 E4 A4 C#5", 111)
    sing(40, 4.53, "wa", "D3 A3 F4 D5", 119)
    # Let the lower octave support the main bass, never carry a syllable alone.
    for at, length, level in ((0, 1.21, 57), (8, 1.03, 56), (16, 5.09, 42), (40, 4.46, 66)):
        sing(at, length, "a" if at != 16 else "u", "D2 . . .", level)
    for event in events:
        event["at"] = round(event["at"]+.43, 4)
    for at, pan in ((0, -.39), (.045, .31), (6.99, -.18), (10.49, .27), (17.64, -.33), (17.71, .32)):
        events.append(dict(voice="choir_breath", at=at, pan=pan, gain=.11))
    return dict(kind="sfx", length=23, room=.28, reverb_seconds=2.8, seed=17,
                peak_db=-1.6, events=sorted(events, key=lambda event: event["at"]))
