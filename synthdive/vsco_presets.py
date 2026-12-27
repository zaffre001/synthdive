"""Auditions and a looping town theme using only the extra VSCO instruments."""
import random

from .vsco import STYLES

DEMOS = {
    "vsco_strings": ("solo_violin", "violin_section", "viola_section", "cello_section", "solo_contrabass"),
    "vsco_winds": ("piccolo", "muted_horn", "muted_trumpet"),
    "vsco_keys": ("upright_piano", "player_piano", "pipe_organ"),
    "vsco_bells": ("xylophone", "tubular_bells", "finger_cymbals", "bell_tree", "sleigh_bells", "agogo"),
    "vsco_rhythm": ("tenor_drum", "large_drum", "log_drum", "guiro", "maracas", "cabasa"),
    "vsco_effects": ("slapstick", "vibraslap", "flexatone", "ratchet", "anvil", "brake_drum", "gong"),
}


def audition(name, seed):
    rng = random.Random(seed)
    events = []

    def note(t, voice, style, pitch=None, velocity=82, **options):
        e = dict(voice=voice, at=round(t, 4), articulation=style,
                 velocity=velocity+rng.randint(-2, 2), **options)
        if pitch:
            e["pitch"] = pitch
        events.append(e)

    voices = DEMOS[name]
    t = .08
    if name == "vsco_strings":
        for voice, pitch in zip(voices, ("D5", "D5", "D4", "D3", "D2")):
            for style in STYLES[voice]:
                if style in ("pizzicato", "spiccato"):
                    for i in range(2):
                        note(t+i*.32, voice, style, pitch, 87)
                    t += .93
                else:
                    note(t, voice, style, pitch, 85, duration=1.14, release=.48)
                    t += 1.54
            t += .28
    elif name == "vsco_winds":
        for voice, notes in zip(voices, ("C6 D6 E6 G6", "C4 D4 E4 G4", "C4 D4 E4 G4")):
            for style in STYLES[voice]:
                for i, pitch in enumerate(notes.split()):
                    length = .22 if style == "staccato" else (.86 if i == 3 else .39)
                    note(t, voice, style, pitch, 83, duration=length, release=.28)
                    t += length+.095
                t += .5
    elif name == "vsco_keys":
        for voice in voices[:2]:
            for i, pitch in enumerate("C3 G3 C4 E4 G4 C5".split()):
                note(t+i*.35, voice, "hit", pitch, (53, 75, 98)[i%3], duration=1.02, release=.6)
            t += 3.6
        for registration in ("quiet", "full"):
            note(t, "pipe_organ", "pedal_"+registration, "C2", 76, duration=2.75, gain=.68)
            for i, pitch in enumerate(("C4", "E4", "G4", "D5")):
                note(t+.45+i*.38, "pipe_organ", registration, pitch, 77, duration=2.3-i*.38)
            t += 3.96
    else:
        # Give the longer gestures room to unfold. The score can be edited to
        # omit duration/release for the full decay of each original recording.
        lengths = {"shake": 1.52, "scrape": 1.2, "long": 1.9, "roll": 1.62,
                   "stroke": 1.89, "metal": 1.6, "wood": 1.6, "slow": 1.77, "fast": 1.08}
        for voice in voices:
            if voice in ("xylophone", "tubular_bells"):
                spacing = .33 if voice == "xylophone" else 1.12
                for pitch in "C5 E5 G5 C6".split():
                    note(t, voice, "hit", pitch, 84, duration=spacing, release=spacing*1.6)
                    t += spacing
                t += spacing
                continue
            for style in STYLES[voice]:
                length = lengths.get(style, .5)
                if voice == "gong":
                    length = 3.6
                elif voice in ("vibraslap", "finger_cymbals"):
                    length = 1.6
                note(t, voice, style, velocity=86, duration=length, release=min(1.3, length*.7))
                t += length+.36
            t += .29
    return dict(kind="sfx", seed=seed, length=round(t+1.2, 4), events=events)


def clocktower(seed, bpm, bars):
    """Pizzicato clockwork with a solo fiddle and an answering piccolo."""
    rng = random.Random(seed)
    events = []
    phrases = [
        ("D2", "A2", "F3 A3 D4", "A4 D5 F5 E5"),
        ("Bb1", "F2", "F3 Bb3 D4", "D5 C5 A4 F4"),
        ("G1", "D2", "G3 Bb3 D4", "G4 Bb4 D5 G5"),
        ("A1", "E2", "G3 A3 C#4", "E5 C#5 B4 A4"),
        ("D2", "A2", "F3 A3 D4", "F5 A5 G5 E5"),
        ("F1", "C2", "F3 A3 C4", "C5 A4 C5 F5"),
        ("G1", "D2", "G3 Bb3 E4", "E5 D5 Bb4 G4"),
        ("A1", "E2", "G3 A3 C#4", "A4 C#5 E5 A5"),
    ]
    for bar in range(bars):
        root, fifth, chord, tune = phrases[bar%8]

        def play(beat, voice, style, pitch, velocity, gain, pan, duration=None, release=.3):
            e = dict(voice=voice, at=bar*4+beat, articulation=style, gain=gain, pan=pan,
                     velocity=velocity+rng.randint(-3, 3))
            if pitch:
                e["pitch"] = pitch
            if duration is not None:
                e.update(duration=duration, release=release)
            events.append(e)

        for beat, bass in ((0, root), (2, fifth), (3.5, fifth)):
            play(beat, "solo_contrabass", "pizzicato", bass, 94 if not beat else 83, .83, .04)
        low, middle, high = chord.split()
        for beat in (.5, 1.5, 2.5, 3.25):
            play(beat, "cello_section", "spiccato", low, 79, .37, .24)
            play(beat, "viola_section", "spiccato", middle, 78, .42, -.26)
            play(beat, "upright_piano", "hit", high, 78, .38, -.08, .36, .24)
        if bar%4 == 0:
            play(0, "tubular_bells", "hit", "D5", 78, .31, .16, 1.6, 2.3)
        if bar%4 == 3:
            play(2, "violin_section", "tremolo", "E5", 68, .31, -.32, 1.84, .34)
        notes = tune.split()
        for k, (beat, duration) in enumerate(((0, .86), (1, .46), (1.5, .96), (2.75, .85))):
            play(beat, "solo_violin", "vibrato", notes[k], 86 if k%2 else 91, .7, -.13, duration, .21)
            if k in (0, 2):
                play(beat, "xylophone", "hit", notes[k], 72, .31, .28)
        if bar%2:
            for beat, pitch in zip((3, 3.33, 3.66), ("C#6", "E6", "A6") if bar%4 == 3 else ("D6", "C6", "D6")):
                play(beat, "piccolo", "staccato", pitch, 74, .32, .29)
        for i in range(4):
            play(i+.25, "maracas", "hit", None, 72 if i%2 else 64, .19, -.33)
            play(i, "log_drum", "high" if i%2 else "low", None, 79, .34, .17)
        play(0, "large_drum", "mallet", None, 80, .45, 0)
        if bar == bars-1 or bar%4 == 3:
            play(3, "tenor_drum", "high", None, 84, .33, -.17)
            play(3.5, "tenor_drum", "low", None, 85, .4, -.24)
    return dict(kind="bgm", bpm=114 if bpm is None else bpm, length=bars*4,
                events=events, seed=seed, room=.155, reverb_seconds=1.4)
