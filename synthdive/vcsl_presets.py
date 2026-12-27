"""Editable VCSL auditions and an eight-bar TX81Z game loop."""
import random

from .vcsl import PITCHED, STYLES, TX81Z

DEMOS = {
    "tx81z": TX81Z,
    **{voice: (voice,) for voice in TX81Z},
    "vcsl_reeds": ("tenor_sax", "saxello", "harmonica_c", "harmonica_f", "chromatic_harmonica"),
    "vcsl_flutes": ("soprano_recorder", "alto_recorder", "tenor_recorder", "bass_recorder",
                    "small_ocarina", "ocarina"),
    "vcsl_keys": ("english_harpsichord", "flemish_harpsichord", "french_harpsichord",
                  "italian_harpsichord", "yamaha_upright", "renaissance_organ"),
    "vcsl_strings": ("folk_harp", "strumstick", "psaltery", "dan_tranh", "dan_tranh_gliss"),
    "vcsl_mbiras": ("kalimba", "kalimba_tanzania", "mbira_mavembe", "mbira_nyamaropa", "nyunga_nyunga"),
    "vcsl_mallets": ("balafon", "vibraphone", "hand_chimes", "tubular_glockenspiel", "wine_glass",
                     "nepalese_bells"),
    "vcsl_drums": ("frame_drum", "darbuka", "rope_snare", "woodblock", "handclap"),
    "vcsl_effects": ("didgeridoo", "ocean_drum", "ball_whistle", "train_whistle", "siren_whistle"),
}


def audition(name, seed):
    rng = random.Random(seed)
    events = []
    t = .08

    def note(beat, pitch, velocity, duration, **options):
        e = dict(voice=voice, at=round(t+beat, 4), articulation=style, duration=duration,
                 velocity=velocity+rng.randint(-2, 2), **options)
        if pitch:
            e["pitch"] = pitch
        events.append(e)

    if name == "tx81z" or name in TX81Z:
        # Repeat the same dynamics, timing and voicing for direct A/B comparison.
        for voice in DEMOS[name]:
            rng.seed(seed)
            style = "hit"
            for i, strength in enumerate((49, 78, 109)):
                note(i*.39, "E4", strength, .24)
            for i, pitch in enumerate(("A3", "E4", "B4", "C5", "G4", "E4")):
                note(1.42+i*.205, pitch, (93, 78, 87, 101, 90, 80)[i], .34)
            for i, pitch in enumerate(("D3", "A3", "C4", "F4", "E5")):
                note(2.86+i*.031, pitch, 85-i*2, 1.04)
            t += 5.06
        return dict(kind="sfx", seed=seed, length=round(t, 4), events=events)

    notes = {"soprano_recorder": "C5 E5 G5", "alto_recorder": "G4 A4 C5",
             "small_ocarina": "C6 D6 F6", "ocarina": "A4 C5 E5", "harmonica_f": "A4 C5 F5",
             "psaltery": "C5 D5 G5", "dan_tranh": "B3 D#4 F#4", "balafon": "E4 G4 A4",
             "tubular_glockenspiel": "A6 D7 E7", "wine_glass": "D#5 F#5 D6"}
    for voice in DEMOS[name]:
        for style in STYLES[voice]:
            if voice in PITCHED:
                pitches = notes.get(voice, "C4 E4 G4").split()
                if name in ("vcsl_mbiras", "vcsl_keys"):
                    pitches = "C4 E4 G4 D5 C5".split()
                short = style in ("staccato", "spiccato")
                held = style in ("bowed", "bow", "vibrato", "hand_vibrato", "tremolo", "fast", "slow")
                spacing = .23 if short else .58 if held else .32
                for i, pitch in enumerate(pitches):
                    final = i == len(pitches)-1
                    length = .18 if short else (1.15 if final else spacing*.95) if held else (.7 if final else .31)
                    note(i*spacing, pitch, (71, 85, 99, 82, 94)[i], length, release=.65)
                t += (len(pitches)-1)*spacing+length+.69
            elif name == "vcsl_drums":
                for i, velocity in enumerate((58, 95, 102)):
                    note(i*.215, None, velocity, .19, release=.25)
                t += .98
            else:
                length = {"dan_tranh_gliss": 3.45, "ocean_drum": 5., "siren_whistle": 3.4,
                          "nepalese_bells": 1.65}.get(voice, 1.55)
                note(0, None, 88, length, release=.8)
                t += length+.62
        t += .25
    return dict(kind="sfx", seed=seed, length=round(t+.6, 4), events=events)


def nightbus(seed, bpm, bars):
    """FM keys, a clipped clav bass line and a tenor sax response."""
    rng = random.Random(seed)
    events = []
    progression = (
        ("D2", "A2", "F3 C4 E4", "A4 C5 E5 D5 A4"),
        ("G2", "D3", "F3 B3 E4", "G4 B4 A4 D5 B4"),
        ("C2", "G2", "E3 B3 D4", "G4 E4 G4 D5 B4"),
        ("A2", "E3", "G3 C#4 F4", "A4 C#5 E5 F5 E5"),
        ("D2", "A2", "F3 C4 E4", "F4 A4 C5 E5 D5"),
        ("G2", "D3", "F3 B3 D4", "B4 G4 D5 B4 A4"),
        ("E2", "B2", "G3 B3 D4", "G4 B4 D5 G5 E5"),
        ("A2", "E3", "G3 C#4 F4", "E5 C#5 A4 G4 E4"),
    )
    for bar in range(bars):
        root, fifth, chord, lead = progression[bar%8]

        def play(beat, voice, pitch, duration, velocity, gain, pan=0, **options):
            event = dict(voice=voice, at=round(4*bar+beat, 5), duration=duration, gain=gain, pan=pan,
                         velocity=velocity+rng.randint(-3, 3), **options)
            if pitch:
                event["pitch"] = pitch
            events.append(event)

        for beat, degree, length in ((0, root, .68), (.86, fifth, .2), (1.5, root, .35),
                                     (2.25, fifth, .46), (3.5, root, .29)):
            play(beat, "tx81z_clavisynth", degree, length, 100 if beat == 0 else 86, 1.05)
        for beat, length in ((.5, .66), (1.76, .32), (2.83, .61)):
            for i, pitch in enumerate(chord.split()):
                play(beat+.013*i, "tx81z_fm_piano", pitch, length, 76-i*3, .59, -.37+i*.28, release=.49)
        for i, pitch in enumerate(lead.split()):
            beat = ((.32, .75, 1.5, 2.25, 3.26) if bar%2 == 0 else (0, .77, 1.25, 2, 3.5))[i]
            length = ((.33, .55, .63, .92, .45) if bar%2 == 0 else (.68, .32, .59, 1.18, .39))[i]
            if bar%8 in (4, 5):
                play(beat, "tenor_sax", pitch, length, 81, .73, -.13, release=.22,
                     articulation="vibrato" if length > .75 else "sustain")
            else:
                play(beat, "tx81z_piano_1", pitch, length, 98 if i == 3 else 89, .94, .09)
            if i in (1, 3):
                play(beat+.025, "vibraphone", pitch, .53, 69, .41, .43, release=.54)
        for beat in (0, 1.5, 2.25):
            play(beat, "frame_drum", None, .31, 100, .94, release=.16)
        for beat in (1, 3):
            play(beat, "handclap", None, .22, 83, .43, -.13, articulation="group", release=.15)
        for beat in range(4):
            play(beat+.54, "woodblock", None, .17, 63 if beat%2 else 51, .24, .38, release=.09)
        if bar%4 == 3:
            for i in range(3):
                play(3.25+i*.25, "frame_drum", None, .19, 68+9*i, .58, -.22, articulation="small_mute")
    return dict(kind="bgm", seed=seed, bpm=102 if bpm is None else bpm, length=bars*4,
                events=events, room=.12, reverb_seconds=1.14, soft_clip=.82)
