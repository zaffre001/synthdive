"""청동 파수꾼 v02. Keep the original tempo, entry point and loop duration.

Each line below is a four-beat measure. The string and drum patterns count
sixteenths from zero. Accents cross the backbeat and move between sections.
"""
import argparse
import json
import wave
from pathlib import Path

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from .compose import CHORD, CUES, ROOT, Score, bars, call, line, listening_edit, move, read

# A short breath before the counterattack separates the five notes of the signal.
SIGNAL = call(.5, .75, .25, .5, .75)
HOOK = [
    SIGNAL + " -:.25 A4:.25 Bb4:.25 A4",
    "F4:.75 E4:.25 D4 -:.25 D5:.25 - E5 F5 E5",
    "Eb5:.75 D5:.25 Bb4 -:.25 G4:.25 A4:.75 G4:.25 F4 Eb4",
    "E4 A4 C#5:1 - E5:.25 F5:.25 E5 C#5",
    SIGNAL + " -:.25 D5 F5",
    "A5:.75 G5:.25 F5 D5 - Bb4 D5:.25 E5:.25 F5",
    "G5 E5 - E5:.25 F5:.25 G5:.75 F5:.25 E5 D5",
    "C#5 A4 -:.25 Bb4:.25 A4 -:2",
]
FLURRY = [
    "D5 F5:.25 E5:.25 D5 A4 F4 A4 D5:.75 E5:.25",
    "F5 E5 C#5 -:.25 A4:.25 C#5 E5 G5:.75 E5:.25",
    "F5:.75 E5:.25 D5 C5 A4 C5 D5:.25 E5:.25 F5",
    "G5 F5 D5 -:.25 D5:.25 G5:.75 F5:.25 E5 D5",
    "Bb4 D5 F5:.75 E5:.25 D5 A4 Bb4:.25 C5:.25 D5",
    "Eb5:.75 D5:.25 Bb4 G4 Bb4 D5 Eb5 F5",
    "G5:1 -:.25 F5:.25 E5 D5 Bb4 G4 Bb4",
    "A4 E5 - C#5 -:2",
]
DUEL = [
    "D4 -:.25 D4:.25 - Eb4 D4:1 - A3",
    "Bb3 A3 D4 -:2.5",
    "G3 -:.25 G3:.25 - Bb3 A3:1 - Eb4",
    "D4 A3 C#4 -:2.5",
    "D4:.75 F4:.25 E4 D4 - A3 D4 F4",
    "G4:.75 F4:.25 Eb4 D4 - Bb3 Eb4 G4",
    "E4 Bb3 E4 G4 Bb4 G4 E4 Bb3",
    "A3:1 - A4 -:2",
]
# The broad fourth phrase of v01 becomes a chase over a stationary bass.
CHASE = [
    "D5 D5:.25 E5:.25 F5 - A4 D5 F5 E5",
    "Eb5 Eb5:.25 F5:.25 G5 - Bb4 Eb5 G5 F5",
    "E5 E5:.25 F5:.25 G5 - Bb4 E5 G5 Bb5",
    "A5:.75 G5:.25 E5 C#5 - A4 Bb4 C#5",
    "D5 F5 A5 - F5 A5 D6 C6",
    "Bb5 G5 Eb5 - G5 Eb5 D5 Bb4",
    "G4 Bb4 D5 F5 E5 G5 Bb5 G5",
    "C#5 E5 A5 G5 -:2",
]
RETURN = HOOK[:4] + [
    "F5 E5:.25 F5:.25 A5 G5 - D5 F5 A5",
    "Bb5:.75 A5:.25 G5 F5 D5 F5 Eb5 D5",
    "E5 Bb4 G4 Bb4 E5 G5 F5 E5",
    "C#5:1 A4 - -:2",
]
HARMONY = (
    "Dm Dm Eb A9b Dm Bb Ed A9b "
    "Dm A/C# Dm/C G Bb Eb Ed A7 "
    "Dm Dm Eb A9b Dm Eb Ed A9b "
    "Dm Eb Ed A9b Dm Eb Ed A9b "
    "Dm Dm Eb A9b Dm Bb Ed A9b"
).split()


def calls(s, b, phrase, section, m):
    if section == 2:
        s.sing(b, phrase, "trombone", 101, .75, -.11, gate=.68, lead=.018, release=.1)
        s.sing(b, phrase, "horn", 86, .43, .18, gate=.73, lead=.029, release=.12)
        if m in (1, 3):
            reply = "-:1.5 " + SIGNAL
            s.chime(b, reply, .51, shift=12)
            s.sing(b, reply, "spiccato", 96, .52, -.31, gate=.77, lead=.013, release=.11)
    elif section in (0, 4):
        s.sing(b, phrase, "trumpet", 94, .66, .13, gate=.76, lead=.012, release=.12)
        s.sing(b, phrase, "spiccato", 91, .52, -.24, gate=.7, lead=.016, release=.1)
        if m == 0 or (section == 0 and m == 4):
            s.chime(b, SIGNAL, .52, shift=12)
        s.sing(b, phrase, "strings", 86, .56 if section == 4 else .41, -.24, -12,
               gate=.88, lead=.026, release=.16)
    else:
        s.sing(b, phrase, "strings", 96, .79, -.22, gate=.87, lead=.032, release=.16)
        s.sing(b, phrase, "spiccato", 88, .56, .23, gate=.78, lead=.015, release=.11)
        for off, p, length in line(phrase):
            if off in (0, 2, 2.5) or length > .5:
                s.note("trumpet", b+off, p, .29, 89, .48, .07, late=-.01, release=.12)


# Main accents lock the kick, bass and low bow together. The second
# section thins out under the chromatic descent and the exposed violin line.
PUNCH = [(0, 2, 3, 6, 8, 11, 14), (0, 1, 6, 7, 8, 10, 14),
         (0, 3, 6, 8, 9, 10, 13), (0, 2, 6, 7, 10, 14, 15)]


def pulse(s, b, chord, section, m):
    root, _, *v = CHORD[chord].split()
    if section in (0, 3, 4) and m < 4:
        root = "D2"
    if section == 1:
        # Chromatic fall under the running line, down to the B flat.
        root = ("D2", "C#2", "C2", "B2", "Bb2", "Eb2", "E2", "A2")[m]
    hit = PUNCH[(m + section) % 4]
    duel = section == 2 and m < 4
    if section == 1:
        hit = (0, 3, 6, 10, 12) if m%2 == 0 else (0, 2, 5, 8, 11, 14)
    if duel:
        hit = (0, 3, 6, 8, 14) if m%2 == 0 else (0, 2, 4)
    stop = 8 if m == 7 else 16
    high = move(root, 12)
    bass = root if root in ("C2", "C#2") else move(root, -12)
    drum_pitch = high if root in ("C2", "C#2") else root
    # A single empty eighth between thrusts in bars 25-27.
    gap = section == 3 and m < 3
    for j, pos in enumerate(hit):
        if pos >= stop or (gap and pos in (6, 7)):
            continue
        at = b + pos/4
        strong = j == 0 or pos in (6, 8, 10)
        s.drum(at, "kick", 103 if strong else 87, .83, duration=.45)
        s.note("pick_bass", at, bass, .24, 94 if strong else 79, .81, release=.046)
        s.note("piano", at, root, .24, 98, .53, -.15, release=.13)
        if strong or duel:
            s.note("timpani", at, drum_pitch, .64, 89, .52, -.19, release=.34)
            s.note("strings", at, root, .35, 103, .67, .19, articulation="staccato")
        if j%2 == 0 and not duel:
            s.note("trombone", at, v[0], .32, 90, .46, -.08, late=-.018, release=.11)
            s.note("horn", at, v[2], .32, 85, .42, .24, late=-.022, release=.13)
    # Interlocking short strokes in opposite halves of the stereo field.
    pitches = [high, high, v[1], high, high, v[0], high, high]
    for k in range(stop):
        if gap and k in (6, 7):
            continue
        if k not in hit and (duel or (k in (5, 12) and section != 3)):
            continue
        accent = k in hit
        p = root if accent else pitches[(k + 2*(m%2))%8]
        s.note("spiccato", b+k/4, p, .23, 101 if accent else 82 if k%2 == 0 else 76,
               .64 if accent else .53, -.25 if k%2 == 0 else .23, release=.085, late=-.013)
        if not duel and k in (2, 5, 7, 10, 13, 15):
            s.note("spiccato", b+k/4, v[(k//2)%3], .22, 86, .49, -.37, release=.08)
        if not duel and section != 1 and k%4 != 1:
            s.note("strings", b+k/4, high, .21, 89 if accent else 77, .46, .19,
                   articulation="staccato", release=.09)


def kit(s, b, section, m):
    duel = section == 2 and m < 4
    if m in (0, 4) and not duel:
        s.drum(b, "crash", 89 if not m else 76, .33, .3)
    if duel:
        pattern = (0, 3, 6, 8, 11, 14) if m%2 == 0 else (0, 2, 4, 11, 13, 15)
        for j, k in enumerate(pattern):
            s.drum(b+k/4, "low_tom" if j%3 != 1 else "high_tom", 94-j*4, .67, .21-j*.08)
        s.drum(b+2, "rimshot", 84, .46, -.08)
        return
    for j in range(4 if m == 7 else 8):
        if section == 3 and m < 3 and j == 3:
            continue
        opened = j == 7 and m in (1, 5)
        s.drum(b+j/2, "open_hat" if opened else "closed_hat",
               69 if j%2 else 80, .25, .32)
    for pos in ((1,) if m == 7 else (1, 3)):
        s.drum(b+pos, "snare", 96, .74, -.07)
    if m != 7:
        for k in ((3, 7, 14) if m%2 else (6, 9, 15)):
            if not (section == 3 and m < 3 and k in (6, 7)):
                s.drum(b+k/4, "snare_ghost", 63, .39, -.1)
        if m in (2, 6):
            s.drum(b+3.5, "high_tom", 79, .46, -.18)
            s.drum(b+3.75, "low_tom", 85, .52, .16)
        return
    # Interrupt the pulse at the ends of phrases, leaving room for the next downbeat.
    if section == 1:
        for off in (2, 2.75):
            s.drum(b+off, "low_tom", 99, .7, .13)
            s.note("trombone", b+off, "A2", .43, 95, .71, -.19, release=.1)
    elif section == 2:
        s.drum(b+2, "snare_roll", 94, .48, -.08, duration=1.88)
        s.chime(b+2, "A4 C#5 E5 A5", .42)
    else:
        run = ("A3 Bb3 C#4 E4 G4 A4 Bb4 C#5" if section != 4
               else "G5 E5 C#5 Bb4 A4 G4 E4 C#4")
        for j, pitch in enumerate(run.split()):
            s.note("spiccato", b+2+j/4, pitch, .24, 84+2*j, .62, -.24, release=.1)
            s.note("harp", b+2+j/4, pitch, .68, 78+2*j, .46, .24)
        for j, piece in enumerate(("snare", "snare", "high_tom", "high_tom", "low_tom", "low_tom")):
            s.drum(b+2+j/3, piece, 88-7*(j%2), .56, -.27+j*.1)


def battle_v2():
    s = Score(160, 4, 40, 67, .16, 1.12, -2.3)
    phrases = bars(HOOK + FLURRY + DUEL + CHASE + RETURN, 4)
    for i, (phrase, chord) in enumerate(zip(phrases, HARMONY, strict=True)):
        section, m = divmod(i, 8)
        calls(s, 4*i, phrase, section, m)
        pulse(s, 4*i, chord, section, m)
        kit(s, 4*i, section, m)
    return s.data


def excerpt(path, start, seconds, gain_db=0, fade_out=.1):
    clip = read(path)[start*RATE:(start+seconds)*RATE].astype(float)
    clip *= 10 ** (gain_db/20)
    fade = round(.006*RATE)
    tail = round(fade_out*RATE)
    clip[:fade] *= np.linspace(0, 1, fade)[:, None]
    clip[-tail:] *= np.linspace(1, 0, tail)[:, None]
    return clip


def save_preview(path, samples):
    if np.abs(samples).max() >= 32767:
        raise ValueError(f"Clipping in {path}")
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, 0, "NONE", ""))
        wav.writeframes(np.rint(samples).astype("<i2").tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT,
                        help="Directory containing the original tidebell.compose renders")
    root = parser.parse_args().out
    paths = [root / folder / "output" / (title + ".wav") for folder, title, _ in CUES]
    if not all(path.is_file() for path in paths):
        parser.error("Render the first edition with python3 -m tidebell.compose in this output tree first.")
    old = paths[3]
    new = old.with_stem("04-battle-v02")
    score = battle_v2()
    info = render(score, new)
    new.with_suffix(".json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
    print(new, info["seconds"], "s", info["peak_dbfs"], "dBFS")

    # Fixed trims measured on the two editions, with each excerpt at -17 LUFS.
    ab = np.concatenate([excerpt(path, start, 6, trim) for path, start, trim in (
        (old, 0, -.1), (new, 0, -.8), (old, 36, -1.9), (new, 36, -.2))])
    save_preview(old.with_stem("04-compare"), ab)

    # Test the change of state against the exposed field melody, with the same entry sting.
    cut = np.concatenate([excerpt(paths[1], 16, 8, fade_out=.2),
                          np.zeros((round(1.5*RATE), 2)), excerpt(new, 0, 12, fade_out=.4)])
    sting = read(paths[4])
    cut[8*RATE:8*RATE+len(sting)] += sting
    save_preview(old.with_stem("04-field-to-battle"), cut)
    paths[3] = new
    listening_edit(paths, root / "output/00-tour-v02.wav", (15, 16, 16, 12))
    listening_edit(paths, root / "output/Tidebell-v02.wav", (60, 64, 64, 60))


if __name__ == "__main__":
    main()
