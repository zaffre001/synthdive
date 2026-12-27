"""한 발 먼저 v02 · a bar-synchronous combat partner to 부표를 매는 아침."""
import argparse
from pathlib import Path

import numpy as np

from synthdive.audio import RATE
from .compose import CHORD, ROOT, V_A, V_B, V_RETURN, Score, bars, line, move, read
from .battle_v2 import excerpt, save_preview
from .battle_v3 import score_and_audio

# Village: 3 quarters at 96. Encounter: 4 at 128. Both have two large pulses.
# Keep the town's chords at the same bar offsets. The electric bass plays a
# relative minor or an inversion beneath some of the upper voices.
CHANGES = ("D G D/F# A Bm Em A7 D "
           "D G/B Bm A G Em A7 D "
           "Bm F#m Em F#7 Bm G Gm6 A7 "
           "D G D/F# A G Em A7 D").split()
# sub, fifth or passing note, keys
SHAPES = {
    "D":   "B1 F#2 A3 D4 F#4 C#5",
    "G":   "G1 D2 B3 D4 F#4 A4",
    "D/F#":"F#1 A1 A3 D4 E4 F#4",
    "A":   "A1 E2 B3 C#4 E4 A4",
    "Bm":  "B1 F#2 A3 D4 F#4 B4",
    "Em":  "E2 B1 G3 B3 D4 F#4",
    "A7":  "A1 E2 G3 B3 C#4 E4",
    "G/B": "B1 D2 G3 A3 B3 D4",
    "F#m": "F#1 C#2 A3 C#4 E4 G#4",
    "F#7": "F#1 C#2 A#3 C#4 E4 F#4",
    "Gm6": "G1 D2 Bb3 D4 E4 G4",
    "Dadd9": "D2 A1 A3 D4 E4 F#4",
}

# Preserve the repeated D of the old feint. Its second note now hangs
# over a syncopated kick. A bar of space in the lead lets the chime answer.
A = [
    "D5 D5:1 - A4 C#5 E5:1",
    "- B4:1 A4 F#4:1 - A4",
    "D5 D5:1 - A4 C#5 D5:1",
    "E5:1.5 C#5 - B4 A4:1",
    "- F#4 A4 B4:1.5 - D5",
    "E5:1 D5 - B4 G4:1 F#4",
    "E4 A4:1 C#5 - E5:1 C#5",
    "D5:1.5 -:2.5",
]
B = [
    "F#5:1 - E5 D5:1 A4 B4",
    "D5:1 B4:1 - F#4 G4 A4",
    "B4 D5 - F#5:1 E5 D5:1",
    "C#5:1.5 B4 A4:1 -:1",
    "- B4:1 D5 G5:1 F#5 E5",
    "D5 B4:1 A4 G4:1 B4 D5",
    "E5:1 C#5:1 - B4 C#5 A4",
    "F#4:1 -:3",
]
C = [
    "-:3 F#4 A4", "C#5:1 B4 A4:1 - F#4 A4",
    "B4:1.5 - E4 G4 A4 B4", "C#5:1 A#4:1 -:2",
    "D5:1.5 - F#4 A4 B4:1", "G4 B4 D5:1 - A4 G4 F#4",
    "G4 Bb4:1 A4 E4:1 G4 Bb4", "A4:1 -:1 C#5 E5 -:1",
]
RETURN = A[:4] + [
    "G5:1 - F#5 E5 D5 B4:1", "G4 B4:1 D5 - E5 D5 B4",
    "C#5 A4:1 B4 - C#5 E5:1", "D5:1 F#4 A4 -:2",
]


def setup(s):
    # A dark, wide pick: the high end comes from wood, with a little
    # pitched synth below it. Leave the direct village bell unprocessed.
    s.data["parts"].update({
        "cut": dict(layers=[
            dict(voice="electric_guitar", gain=.95, pan=-.33, drive=.85, release=.069),
            dict(voice="electric_guitar", gain=.74, pan=.32, drive=.75,
                 transpose=7, release=.081),
            dict(voice="bass", gain=.15, attack=.004),
            dict(voice="triangle", gain=.037, pan=.09, octave=1, attack=.013)],
            effects=dict(highpass=70, lowpass=5200, reverb_send=.36, chorus=.21)),
        "wire": dict(layers=[
            dict(voice="electric_guitar", gain=.89, pan=-.10, drive=.47, release=.23),
            dict(voice="harp", gain=.41, pan=.13, release=.29),
            dict(voice="pluck", gain=.069, octave=-1, attack=.008),
            dict(voice="pad", gain=.076, attack=.025)],
            effects=dict(highpass=160, lowpass=4700, delay=.75, delay_mix=.235,
                         delay_feedback=.35, chorus=.31, reverb_send=1.5)),
        "air": dict(layers=[
            dict(voice="pad", gain=.083), dict(voice="pad", gain=.034, octave=1)],
            effects=dict(highpass=185, lowpass=2700, chorus=.52, reverb_send=1.36)),
        "muted": dict(layers=[
            dict(voice="electric_guitar", gain=1.1, release=.059, articulation="palm_mute", drive=.71),
            dict(voice="pluck", gain=.085, attack=.004)],
            effects=dict(lowpass=3100, delay=.75, delay_mix=.19, delay_feedback=.12,
                         reverb_send=.59)),
        "keys": dict(layers=[
            dict(voice="piano", gain=.6, release=.32), dict(voice="bell", gain=.042)],
            effects=dict(highpass=130, lowpass=3900, chorus=.26, reverb_send=1.3)),
    })


def glass(s, i, phrase):
    b = 4*i
    for offset, pitch, length in line(phrase):
        when = b+offset
        s.note("wire", when, pitch, length*.93+.119, 84 if length < 1 else 91, .94, -.08)
        if i in (0, 2, 6, 24, 26, 30) or length >= 1:
            s.note("keys", when, move(pitch, -12), length*.83, 84, .77, .19)
        if 8 <= i < 16 or i >= 28:
            s.note("flute", when, pitch, length*.86, 75, .47, -.14,
                   late=-.025, attack=.03, release=.23)
    # A sharper bowed accent lands with the upper voice.
    if i in (0, 2, 4, 6, 8, 10, 12, 14, 20, 22, 24, 26, 28, 30):
        for off, p, length in line(phrase):
            if off == 0 or length >= 1:
                s.note("strings", b+off, p, .9*length, 88, .49, .14,
                       attack=.017, late=-.031, release=.19)
    if i in (7, 16, 27):
        # Same absolute timing as the village call, including its short third note.
        for beat, pitch, length in line(V_A[0]):
            s.note("tidebell", b+beat*4/3, move(pitch, 12), length*4/3+1.1,
                   73, .48, .19)
    # A distant reply on the same nylon strings heard in the village.
    if i % 4 in (1, 3) or 16 <= i < 24:
        tune = (V_A + V_A + V_B + V_RETURN)[i]
        for at, pitch, length in line(tune):
            if at >= 1.5 or i in (15, 19, 23, 31):
                s.note("acoustic_guitar", b+at*4/3, move(pitch, -12), length+.48,
                       78, .53, -.31, release=.38)


def harmony(s, i, shape):
    b = 4*i
    root, step, *keys = SHAPES[shape].split()
    sparse = 16 <= i < 20
    for j, p in enumerate(keys):
        pan = (-.28, .38, -.42, .31)[j]
        s.note("air", b+.03, p, 3.92 if sparse else 1.91, 73, .69, pan)
        if not sparse:
            s.note("air", b+2.04, p, 1.89, 75, .79, pan)
        if j < 3:
            s.note("keys", b+.014*j, p, 1.23 if i % 2 else .78, 73, .58, pan)
        if j and not sparse:
            s.note("keys", b+2.50+.019*j, p, .55, 69, .50, pan)
    # The first, fourth and sixth eighths of the old 6/8 bar.
    v = CHORD[CHANGES[i]].split()[2:]
    for j, k in enumerate((0, 3, 5)):
        if i % 4 == 3 and k == 5:
            continue
        s.note("acoustic_guitar", b+k*2/3, v[j], .77, 73, .51, -.32, release=.26)
    if sparse:
        return
    shadow = move(root, 12)
    alt = move(step, 12)
    strokes = (0, .75, 1.5, 2, 2.75, 3.5) if i % 2 == 0 else (0, .5, 1.5, 2.5, 3)
    for j, off in enumerate(strokes):
        if i % 8 == 7 and off >= 2:
            continue
        pitch = (shadow, alt, shadow, move(shadow,12), alt, shadow)[j]
        s.note("muted", b+off, pitch, .35 if j%2 else .44, 87 if j%2 else 98, .81, .16)


def pulse(s, i, shape):
    b = 4*i
    root, step, *_ = SHAPES[shape].split()
    # Kicks and sub-bass have separate onsets, freeing up the very front
    # of each impact. Let the tail of one bass note point at the next.
    rhythm = [
        ((0, 1.5, 2.75), (0, 1.5, 2.75, 3.5)),
        ((0, 1.75, 2.5), (0, 1.75, 2.5)),
        ((0, .75, 2.5), (0, .75, 2, 2.5, 3.5)),
        ((0, 1.5, 2.5), (0, 1.5, 2.5, 3.5)),
    ]
    kicks, notes = rhythm[i % 4]
    sparse = 16 <= i < 20
    if sparse:
        kicks = (0, 2.5) if i % 2 else (0,)
        notes = (0, 2.5)
    if i % 8 == 7:
        kicks = notes = (0, 1.5)
    for off in kicks:
        hit = 1 if not off else .84
        s.note("kick", b+off, 50, .93, None, .75*hit)
        s.drum(b+off, "kick", 101, 1.06*hit, duration=.42)
    for j, off in enumerate(notes):
        onset = .093 if off in kicks else .01
        room = (notes[j+1] if j+1 < len(notes) else 3.8) - off - onset
        size = min(room, 1.6 if sparse else 1.1 if not j else .84)
        p = step if off == 3.5 else root
        s.note("bass", b+off+onset, p, size, None, .33, attack=.016)
        s.note("bass", b+off+onset, move(p, 12), size, None, .086, attack=.024)
        s.note("finger_bass", b+off, p, size, 92, .58, release=.078)
    if i == 16:
        return
    for off in ((2,) if sparse else (1, 3)):
        if i % 8 == 7 and off == 3:
            continue
        s.drum(b+off+.018, "rimshot", 83, .45, .08, duration=.26)
        s.note("snare", b+off, 200, .47, None, .187, -.04)
        s.note("noise", b+off+.034, 7100, .38, None, .106, .17)
    # Short swung pair, a gap, a second pair. No continuous sixteenths.
    for off in ((.5, 3.5) if sparse else (.5, .792, 1.5, 2.5, 3.5)):
        if i % 8 == 7 and off >= 2:
            continue
        s.note("hat", b+off, 6400, .21 if off == 1.5 else .13,
               None, .078 if off == .792 else .146, .25)
    if not sparse and i % 2:
        s.drum(b+2.25, "snare_ghost", 62, .32, -.19, duration=.37)
    if i % 4 == 3:
        s.note("noise", b+3.25, 2800, .71, None, .089, -.26, attack=.15)
        s.drum(b+3.5, "pedal_hat", 71, .35, -.13, duration=.47)


def edge(s, i, shape):
    b = 4*i
    root, step, *_ = SHAPES[shape].split()
    low = move(root, 12)
    if 16 <= i < 20:
        for k in (0, 1.5, 3):
            s.drum(b+k, "low_tom", 93 if not k else 82, .69, -.26, duration=1.1)
        s.note("strings", b, move(root, 12), 3.86, 81, .47, .19,
               articulation="tremolo", attack=.16, release=.21)
        return
    rhythm = [(0, .64), (.75, .28), (1.5, .43), (2.75, .41), (3.5, .36)]
    if i % 2:
        rhythm = [(0, .89), (1.5, .46), (2.5, .39), (3, .69)]
    if i % 8 == 7:
        rhythm = [(0, .71), (1.5, .38)]
    for j, (off, dur) in enumerate(rhythm):
        p = low if off < 3 else move(step, 12)
        s.note("cut", b+off, p, dur*.86, 106 if not j else 94, 1.03 if j != 1 else .69, late=-.009)
    if i % 8 == 0:
        s.drum(b, "crash", 79, .27, .34)
    if 8 <= i < 15 or 20 <= i < 31:
        # The reply picks up where the bass has stopped.
        for k in (1, 2.25, 3.25):
            s.note("muted", b+k, low, .23, 87, .81, -.24)
        s.drum(b+3.25, "closed_hat", 74, .32, -.16, duration=.21)
        s.note("strings", b, low, 3.78, 82, .43, .13, articulation="tremolo",
               attack=.32, release=.17)
    for k in (1, 3):
        if i % 8 == 7 and k == 3:
            continue
        s.drum(b+k, "snare", 101, .72, -.09, duration=.38)
    if i % 4 == 3:
        for off, piece in ((2.75, "high_tom"), (3.5, "low_tom")):
            s.drum(b+off, piece, 88, .63, -.23, duration=1.1)
    else:
        s.drum(b+1.5, "loose_hat", 83, .35, .33, duration=.38)
    # Ghost pickups pull the backbeat forward without doubling the lead.
    if i % 2 == 0:
        s.drum(b+.75, "closed_hat", 66, .31, -.1, duration=.21)
        s.drum(b+1.77, "snare_ghost", 70, .44, .09, duration=.22)
        s.drum(b+2, "kick", 88, .71, duration=.34)
    elif i % 4 == 1:
        s.note("snare", b+3.79, 190, .21, None, .066, -.29)
        s.drum(b+3.5, "open_hat", 79, .46, .22, duration=.4)
    if i % 8 == 7:
        s.note("muted", b+2.5, "A3", .32, 103, .95, -.12)
        s.note("muted", b+2.75, "C#4", .29, 91, .72, .09)
        s.note("muted", b+3.5, "F#3", .39, 102, .93, .12)


def skirmish_v2():
    s = Score(128, 4, 32, 89, .22, 1.64, -1.8)
    setup(s)
    for i, (shape, phrase) in enumerate(zip(CHANGES, bars(A+B+C+RETURN, 4), strict=True)):
        if i % 8 == 7 and shape == "D":
            shape = "Dadd9"
        glass(s, i, phrase)
        harmony(s, i, shape)
        pulse(s, i, shape)
        edge(s, i, shape)
    return s.data


# Both loops are 32 bars of exactly 90,000 stereo frames. Transitions
# change gain only. The two read cursors never move relative to one another.
BAR = 90_000


def passage(town, battle):
    if town.shape != battle.shape or len(town) != 32*BAR:
        raise ValueError("Village and combat must both span 32 synchronized bars")
    bars_elapsed = np.arange(16*BAR) / BAR
    mix = np.clip(bars_elapsed-4, 0, 1) - np.clip((bars_elapsed-11)/2, 0, 1)
    angle = (mix**2 * (3-2*mix) * np.pi/2)[:, None]
    out = town[:len(mix)]*np.cos(angle) + battle[:len(mix)]*np.sin(angle)
    out[-RATE//2:] *= np.linspace(1, 0, RATE//2)[:, None]
    return out


def player(output, village, battle):
    import base64
    template = Path(__file__).with_name("crossfade.html").read_text(encoding="utf8")
    for token, path in (("VILLAGE_WAV", village), ("BATTLE_WAV", battle)):
        template = template.replace("{{"+token+"}}", base64.b64encode(path.read_bytes()).decode())
    (output/"Tidebell-live.html").write_text(template, encoding="utf8")


def main():
    from .skirmish import listening_edits
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Base directory of Tidebell renders")
    root = parser.parse_args().out
    out = root / "skirmish/output"
    new = out / "05-skirmish-v02.wav"
    score_and_audio(skirmish_v2(), new)
    village = root / "village/output/01-village.wav"
    if not village.exists():
        print("Render the village with python3 -m tidebell.compose for the transition previews.")
        return
    town, fight = read(village), read(new)
    demo = passage(town, fight)
    save_preview(out/"05-village-roundtrip.wav", demo)
    player(out, village, new)
    old = out/"05-skirmish.wav"
    if old.is_file():
        # Same starting bar for both trials, including the original's direct cut.
        raw = np.concatenate((town[:4*BAR], read(old)[4*BAR:8*BAR])).astype(float)
        raw[4*BAR-288:4*BAR] *= np.linspace(1, 0, 288)[:, None]
        raw[4*BAR:4*BAR+288] *= np.linspace(0, 1, 288)[:, None]
        clips = [raw, demo[:8*BAR].copy()]
        for clip in clips:
            clip[-RATE//5:] *= np.linspace(1, 0, RATE//5)[:, None]
        save_preview(out/"05-village-compare.wav", np.concatenate(clips))
    field = root / "field/output/02-field.wav"
    boss = root / "battle/output/04-battle-v03.wav"
    if field.exists():
        save_preview(out/"05-field-to-skirmish-v02.wav", np.concatenate([
            excerpt(field, 16, 8, fade_out=.18), excerpt(new, 0, 15, fade_out=.21),
            excerpt(field, 24, 8, fade_out=.42)]))
    if boss.exists():
        save_preview(out/"05-skirmish-and-boss-v02.wav", np.concatenate([
            excerpt(new, 0, 12, .1), excerpt(boss, 0, 12, -.2)]))
    if all(path.is_file() for path in (field, boss, root/"battle/output/04-entry-v03.wav",
                                        root/"output/coda.wav", root/"dungeon/output/03-dungeon.wav")):
        listening_edits(root, new, boss, suffix="-v02")


if __name__ == "__main__":
    main()
