"""Matched DX7 auditions and a small electric piano ensemble."""
import random

from .dx7 import DEXED, HEXTER, RECORDINGS

PIANOS = HEXTER[:2]
BASSES = ("dx7_bass", HEXTER[2])
DEMOS = ("dx7_epianos", "dx7_basses", *RECORDINGS, *HEXTER, *DEXED)


def audition(name, seed):
    events = []
    voices = {"dx7_epianos": PIANOS, "dx7_basses": BASSES}.get(name, (name,))
    start = .08
    for voice in voices:
        # Match the exact note sequence, timing and velocities across both takes.
        rng = random.Random(seed)

        def note(t, pitch, length, strength, **options):
            event = dict(voice=voice, at=round(start+t, 4), duration=length,
                         velocity=strength+rng.randint(-2, 2), **options)
            if pitch:
                event["pitch"] = pitch
            events.append(event)

        if voice in PIANOS:
            for i, strength in enumerate((62, 91, 115)):
                note(.56*i, "E4", .37, strength)
            for i, pitch in enumerate(("D3", "A3", "F4", "A4", "C5", "E5")):
                note(1.86+.17*i, pitch, 1.39-.14*i, 77+i*4)
            for i, pitch in enumerate(("G2", "D3", "F3", "B3", "E4", "A4")):
                note(3.63+.019*i, pitch, 1.14, 87-i*2)
            start += 6.85
        elif voice in BASSES:
            for at, pitch, length in ((0, "C2", .52), (.67, "G2", .16), (.98, "Bb1", .28),
                                      (1.4, "C2", .18), (1.63, "Eb2", .32), (2.1, "F2", .46),
                                      (2.8, "Ab2", .18), (3.08, "G2", .23), (3.54, "D2", .24),
                                      (3.9, "C2", .62)):
                note(at, pitch, length, 99 if length > .3 else 82)
            start += 5.14
        elif voice == "dx7_fx":
            note(0, None, 6.4, 84, articulation="flange")
            note(7.6, None, 7.4, 87, articulation="echo")
            start += 16.2
        else:
            for i, pitch in enumerate(("G3", "C4", "Eb4", "F4")):
                note(i*.34, pitch, .23, 82)
            for i, pitch in enumerate(("Ab3", "C4", "Eb4", "G4")):
                note(1.74+i*.034, pitch, 3.65, 75-i*2)
            start += 6.2
    return dict(kind="sfx", seed=seed, length=round(start+.26, 4), events=events)


def blue_hour(seed, bpm, bars):
    """A slow groove with the sampled bass, both Hexter pianos and short brass answers."""
    rng = random.Random(seed)
    events = []
    chords = (
        ("C2", "G2", "Eb3 Bb3 D4 G4", "G4 Bb4 D5 C5"),
        ("F2", "C2", "Eb3 A3 C4 G4", "A4 G4 C5 A4"),
        ("Bb1", "F2", "D3 A3 C4 F4", "F4 C5 A4 D5"),
        ("G1", "D2", "F3 B3 Eb4 G4", "B4 Ab4 F4 D4"),
        ("C2", "G2", "Eb3 Bb3 D4 G4", "Eb4 G4 Bb4 D5"),
        ("F2", "C2", "Eb3 A3 C4 G4", "C5 A4 G4 A4"),
        ("Ab1", "Eb2", "G3 Bb3 C4 Eb4", "Bb4 C5 G4 Eb4"),
        ("G1", "D2", "F3 B3 D4 Ab4", "D4 F4 Ab4 B4"),
    )
    for bar in range(bars):
        start = bar*4
        root, fifth, chord, melody = chords[bar%8]

        def play(t, voice, pitch, length, vel, gain, pan=0, **options):
            event = dict(voice=voice, at=round(start+t, 4), duration=length, gain=gain, pan=pan,
                         velocity=vel+rng.randint(-3, 3), **options)
            if pitch:
                event["pitch"] = pitch
            events.append(event)

        for t, pitch, length in ((0, root, .77), (.87, fifth, .21), (1.53, root, .42),
                                 (2.32, fifth, .65), (3.52, root, .32)):
            play(t, "dx7_bass", pitch, length, 104 if t == 0 else 92, 1.08)
        for t, length in ((.04, 1.05), (1.72, .38), (2.64, .83)):
            for i, pitch in enumerate(chord.split()):
                play(t+i*.018, PIANOS[0], pitch, length, 75-i*3, .53, -.5+i*.27)
        for i, pitch in enumerate(melody.split()):
            t = ((.5, 1.23, 2.02, 3.21) if bar%2 == 0 else (.04, .81, 1.55, 2.32))[i]
            play(t, PIANOS[1], pitch, (.48, .37, .61, .69)[i], 97 if i == 2 else 88, .92, .14, release=.57)
        if bar%2:
            for i, pitch in enumerate(chord.split()[1:]):
                play(3.23+i*.012, DEXED[0], pitch, .32, 71, .38, -.16+i*.09, release=.28)
        for t in (0, 1.53, 2.32):
            play(t, "tx81z_drums", None, .32, 98, .92, articulation="kick_1")
        for t in (1, 3):
            play(t, "tx81z_drums", None, .28, 83, .51, -.15, articulation="snare_2_low")
        for i in range(8):
            play(i*.5+.047*(i%2), "tx81z_drums", None, .13, 64 if i%2 else 48, .25, .36,
                 articulation="hat_high" if i%2 else "hat_low", release=.08)
    return dict(kind="bgm", seed=seed, bpm=96 if bpm is None else bpm, length=4*bars, events=events,
                room=.13, reverb_seconds=1.35, soft_clip=.82)
