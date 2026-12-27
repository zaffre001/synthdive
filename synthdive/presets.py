"""Editable starting points. Each preset expands to ordinary score events."""
import random

from .foley import hit
from .forms import ARRANGEMENTS, BAND, full_length, sections
from . import choir, dx7_presets, fm_presets, sfx_styles, vcsl_presets, vocal_presets, vsco_presets
from .pick_band import pick_band, pick_solo
from .sketch import sketch

from .band import legato, trail, overdrive, pocket, backbeat, chamber, windswept, pick_riff

BRIGHT_DEMOS = ("timbales", "cowbell", "claves", "glockenspiel", "wind_chimes")
HAND_DRUM_DEMOS = ("conga", "quinto_techniques", "bongo", "cajon")
HAND_DEMOS = ("tambourine", "orchestral_triangle", "shaker")
PERCUSSION_DEMOS = ("timpani_techniques", "concert_bass_drum", "orchestral_cymbal")
MARIMBA_DEMOS = ("marimba_single_stroke", "marimba_double_stroke", "marimba_roll", "marimba_dead_stroke")
HARP_DEMOS = ("harp_glissando", "harp_arpeggio", "harp_harmonic", "harp_mute")
PICK_DEMOS = ("picking", "guitar_ghost", "power_chord")
PIANO_DEMOS = ("piano_sustain_pedal", "piano_key_release", "piano_pedal_noise", "piano_glissando")
WIND_DEMOS = ("wind_legato", "wind_staccato", "wind_vibrato", "wind_flutter_tonguing")
STRING_DEMOS = ("string_legato", "string_staccato", "string_tremolo", "string_vibrato")
DRUM_DEMOS = ("snare_ghost", "rimshot", "flam", "snare_roll", "hi_hat")
SFX = ("pickup", "laser", "impact", "jump", "confirm", "long_slide", "bass_slide", "pinch", "bass_pinch", "click", "toggle", "latch", "gust", "surf",
       "bend", "palm_mute", "tremolo_picking", "slap", "pop", "ghost_note", *DRUM_DEMOS, *STRING_DEMOS, *WIND_DEMOS, *PIANO_DEMOS, *HARP_DEMOS, *MARIMBA_DEMOS, *PERCUSSION_DEMOS, *HAND_DEMOS, *HAND_DRUM_DEMOS, *BRIGHT_DEMOS, *vsco_presets.DEMOS,
       *vcsl_presets.DEMOS, *fm_presets.DEMOS, *dx7_presets.DEMOS, *PICK_DEMOS, *vocal_presets.DEMOS, *choir.DEMOS)
BGM = ("drift", "pursuit", "nocturne", "grove", "trail", "legato", "electric", "afterglow",
       "overdrive", "pocket", "backbeat", "chamber", "windswept", "piano_study", "waterlily",
       "raindrops", "bastion", "boardwalk", "plaza", "lanterns", "clocktower", "nightbus",
       "fm_drive", "blue_hour", "pick_riff", "pick_band", "pick_solo", *vocal_presets.LOOPS, "sketch", *BAND)


def preset(name, seed=0, bpm=None, bars=None, *, style=None):
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Expected unsigned 32-bit seed")
    if style is not None:
        if bpm is not None:
            raise ValueError("bpm only applies to bgm")
        return sfx_styles.styled_sfx(name, style, seed)
    if name in sfx_styles.ACTIONS and name not in SFX:
        raise ValueError(f"{name} requires an SFX style: {', '.join(sfx_styles.STYLES)}")
    rng = random.Random(seed)
    events = []

    def add(voice, at, duration, pitch, gain, pan=0, **kwargs):
        events.append(dict(voice=voice, at=at, duration=duration, pitch=pitch,
                           gain=gain, pan=pan, **kwargs))

    def foley(clip, at, duration, **kwargs):
        events.append(dict(voice="foley", clip=clip, at=at, duration=duration, **kwargs))

    if name in SFX:
        if bpm is not None:
            raise ValueError("bpm only applies to bgm")
        if name in vocal_presets.DEMOS:
            return vocal_presets.audition(name, seed)
        if name in choir.DEMOS:
            return choir.audition(name, seed)
        if name in dx7_presets.DEMOS:
            return dx7_presets.audition(name, seed)
        if name in fm_presets.DEMOS:
            return fm_presets.audition(name, seed)
        if name in vcsl_presets.DEMOS:
            return vcsl_presets.audition(name, seed)
        if name in vsco_presets.DEMOS:
            return vsco_presets.audition(name, seed)
        if name in BRIGHT_DEMOS:
            return bright_demo(name, seed)
        if name in HAND_DRUM_DEMOS:
            return hand_drum_demo(name, seed)
        if name in HAND_DEMOS:
            return hand_demo(name, seed)
        if name in PERCUSSION_DEMOS:
            return percussion_demo(name, seed)
        if name in MARIMBA_DEMOS:
            return marimba_demo(name.removeprefix("marimba_"), seed)
        if name in HARP_DEMOS:
            return harp_demo(name.removeprefix("harp_"), seed)
        if name in PICK_DEMOS:
            return pick_demo(name, seed)
        if name in PIANO_DEMOS:
            return piano_demo(name.removeprefix("piano_"), seed)
        if name in WIND_DEMOS:
            return wind_demo(name.removeprefix("wind_"), seed)
        if name in STRING_DEMOS:
            return string_demo(name.removeprefix("string_"), seed)
        if name in DRUM_DEMOS:
            return drum_demo(name, seed)
        if name in ("slap", "pop", "ghost_note"):
            return bass_demo(name, seed)
        if name in ("bend", "palm_mute", "tremolo_picking"):
            return electric_demo(name, seed)
        if name in ("long_slide", "bass_slide", "pinch", "bass_pinch"):
            return ringing(name, seed)
        ratio = rng.uniform(.96, 1.04)
        if name == "pickup":
            for i, f in enumerate((659, 988, 1318)):
                add("bell", i*.074, .46, f*ratio, .8, (i-1)*.25)
        elif name == "laser":
            add("triangle", 0, .225, 1560*ratio, .8, end_pitch=72)
            add("noise", 0, .034, 5500, .35)
            add("sine", .052, .25, 880*ratio, .24, .45, end_pitch=42)
        elif name == "impact":
            add("kick", 0, .55, 50, 1)
            add("noise", 0, .083, 3800, .9)
            for side in (-.7, .7):
                add("noise", .01, .64, 240, .62, side, attack=.015)
        elif name == "jump":
            add("triangle", 0, .21, 220*ratio, .7, end_pitch=870)
            add("pluck", .15, .22, 880*ratio, .45)
        elif name == "click":
            # Button click: a mouse tick, a switch body and a soft wooden thump.
            foley("mouse", 0, .03, start=hit("mouse"), rate=ratio, highpass=1200, decay=.006)
            foley("switch_on", .001, .07, rate=1.25*ratio, highpass=300, decay=.014, gain=.7)
            foley("wood_tap", .002, .09, rate=.8*ratio, lowpass=900, decay=.022, gain=.4)
        elif name == "toggle":
            # Press and release, built from the two halves of a pen click.
            foley("pen", 0, .07, start=hit("pen"), rate=ratio, highpass=500, decay=.016)
            foley("switch_off", 0, .08, rate=.7*ratio, lowpass=1400, decay=.02, gain=.9, pan=-.2)
            foley("pen", .11, .07, start=hit("pen", 1), rate=1.12*ratio, highpass=700,
                  decay=.012, gain=.75, pan=.2)
            add("sine", .11, .05, 1900*ratio, .05, end_pitch=1500)
        elif name == "latch":
            foley("door_creak", 0, .3, start=.5, rate=1.3*ratio, highpass=400, gain=.3,
                  attack=.05, release=.08)
            foley("door_latch", .3, .5, rate=ratio, release=.1)
            foley("drawer", .3, .4, rate=.6*ratio, lowpass=500, gain=.5, release=.1)
        elif name == "gust":
            # Wind from noise: a resonant low-pass rides one slow swell, over real leaves.
            roll = dict(swell=.27*ratio, swell_depth=.9, attack=.5, release=.4)
            foley("pink_noise", 0, 3.6, start=rng.uniform(0, 3), lowpass=420, highpass=110,
                  resonance=.55, swell_cutoff=2.2, **roll)
            foley("white_noise", 0, 3.6, start=rng.uniform(0, 3), highpass=2600, gain=.1,
                  pan=.3, **roll)
            foley("leaves", 0, 3.6, gain=.35, pan=-.3, lowpass=5000, **roll)
        elif name == "surf":
            # Seashore in two noise layers: the body of the wave and its foam.
            roll = dict(swell=ratio/6, attack=.8, release=.6)
            foley("pink_noise", 0, 5.4, start=rng.uniform(0, 2), lowpass=700, swell_cutoff=2.6,
                  swell_depth=.85, **roll)
            foley("white_noise", .5, 4.9, start=rng.uniform(0, 2), highpass=1800, lowpass=9000,
                  lowpass_end=3000, gain=.3, swell_depth=1, **roll)
            foley("stream", 0, 5.4, gain=.1, lowpass=2500, attack=1, release=.6)
        else:
            add("pluck", 0, .13, 660*ratio, .8)
            add("bell", .065, .26, 990*ratio, .6)
        return dict(kind="sfx", seed=seed, events=events,
                    length=round(max(e["at"]+e["duration"]+e.get("release", 0) for e in events), 6))
    if name == "sketch":
        bars = 8 if bars is None else bars
        if type(bars) is not int or not 1 <= bars <= 32:
            raise ValueError("Expected 1 to 32 bars for sketch")
        return sketch(seed, bpm, bars)
    if name not in BGM:
        raise ValueError("Expected a known preset")
    from .tones import guitar_defaults
    score = _bgm(name, seed, bpm, bars)
    guitar_defaults(name, score)
    return score


def _bgm(name, seed, bpm, bars):
    """Arrange the performance before assigning the preset's guitar buses."""
    default = full_length(name)
    if bars is None:
        bars = default
        # Fit whole phrases into the renderer's two minutes at slower tempos.
        if type(bpm) in (int, float) and 30 <= bpm <= 300:
            bars = min(bars, int(bpm // 8) * 4)
    if type(bars) is not int or not 1 <= bars <= default:
        raise ValueError(f"Expected 1 to {default} bars")
    plan = sections(name, bars)
    if name in vocal_presets.LOOPS:
        return vocal_presets.dance(name, seed, bpm, bars, plan)
    if name in BAND:
        from .band_forms import band
        return band(name, seed, bpm, plan or [("clip", bars)])
    if plan and name in ARRANGEMENTS:
        from .arrangements import arrange
        return arrange(name, _clip(name, seed, bpm, 8), plan)
    if plan:
        from .orchestral_forms import orchestral
        return orchestral(name, seed, bpm, plan)
    return _clip(name, seed, bpm, bars)


def _clip(name, seed, bpm, bars):
    """The original short performances, also used as the heads of the long scores."""
    if name == "blue_hour":
        return dx7_presets.blue_hour(seed, bpm, bars)
    if name == "fm_drive":
        return fm_presets.fm_drive(seed, bpm, bars)
    if name == "nightbus":
        return vcsl_presets.nightbus(seed, bpm, bars)
    if name == "clocktower":
        return vsco_presets.clocktower(seed, bpm, bars)
    if name == "lanterns":
        return lanterns(seed, bpm, bars)
    if name == "plaza":
        return plaza(seed, bpm, bars)
    if name == "boardwalk":
        return boardwalk(seed, bpm, bars)
    if name == "bastion":
        return bastion(seed, bpm, bars)
    if name == "raindrops":
        return raindrops(seed, bpm, bars)
    if name == "waterlily":
        return waterlily(seed, bpm, bars)
    if name == "pick_riff":
        return pick_riff(seed, bpm, bars)
    if name == "pick_band":
        return pick_band(seed, bpm, bars)
    if name == "pick_solo":
        return pick_solo(seed, bpm, bars)
    if name == "piano_study":
        return piano_study(seed, bpm, bars)
    if name == "windswept":
        return windswept(seed, bpm, bars)
    if name == "chamber":
        return chamber(seed, bpm, bars)
    if name == "backbeat":
        return backbeat(seed, bpm, bars)
    if name == "pocket":
        return pocket(seed, bpm, bars)
    if name == "overdrive":
        return overdrive(seed, bpm, bars)
    if name == "afterglow":
        return afterglow(seed, bpm, bars)
    if name == "electric":
        score = legato(seed, bpm, bars)
        for event in score["events"]:
            if event["voice"] == "acoustic_guitar":
                event.update(voice="electric_guitar", drive=.43)
        return score
    if name == "legato":
        return legato(seed, bpm, bars)
    if name == "trail":
        return trail(seed, bpm, bars)
    if name in ("nocturne", "grove"):
        return acoustic_score(name, seed, bpm, bars)
    rng = random.Random(seed)
    events = []

    def add(voice, at, duration, pitch, gain, pan=0, **kwargs):
        events.append(dict(voice=voice, at=at, duration=duration, pitch=pitch,
                           gain=gain, pan=pan, **kwargs))

    fast = name == "pursuit"
    chords = [
        ("D2", ["F3", "A3", "C4", "E4"]),
        ("Bb1", ["F3", "A3", "D4", "F4"]),
        ("G1", ["G3", "Bb3", "D4", "A4"]),
        ("A1", ["G3", "A3", "C#4", "E4"]),
    ]
    for bar in range(bars):
        beat = 4*bar
        root, notes = chords[bar % 4]
        for i, note in enumerate(notes):
            add("pad", beat, min(5, 4*bars), note, .24, -.6+i*.4, attack=.12)
        for step in ([0, .75, 1.5, 2, 2.75, 3.5] if fast else [0, 2.5]):
            add("bass", beat+step, .54 if fast else 1.9, root, .66)
        for step in ([0, 1, 2, 3] if fast else [0, 2.5]):
            add("kick", beat+step, .72, 50, .98 if fast else .56)
        for step in ([1, 3] if fast else [2]):
            add("snare", beat+step, .39, 180, .44 if fast else .22)
        for i in range(8):
            if fast or i%2:
                add("hat", beat+i/2, .21, 6000, rng.uniform(.12, .27), .32)
        motif = [0, 2, 1, 3, 2, 1, 3, rng.randrange(4)]
        for i, degree in enumerate(motif):
            if not fast and i in (1, 4, 6):
                continue
            note = notes[degree]
            high = note[:-1] + str(int(note[-1])+1)
            pan = -.28 if i%2 else .28
            add("pluck" if fast else "bell", beat+i/2, .94 if fast else 1.8,
                high, .34 if fast else .23, pan)
            add("pluck", (beat+i/2+.75) % (bars*4), 1, high, .09, -pan)
    return dict(kind="bgm", bpm=(132 if fast else 88) if bpm is None else bpm,
                length=bars*4, events=events, seed=seed)


def acoustic_score(name, seed, bpm, bars):
    """Original eight-bar phrase, scored for solo piano or a chamber trio."""
    trio = name == "grove"
    tempo = bpm if bpm is not None else (102 if trio else 76)
    rng = random.Random(seed)
    events = []
    # Left hand broken voicings and a separate, syncopated upper line.
    changes = [
        ("D2 A2 F3 C4", "A4 D5 E5 F5"),
        ("Bb1 F2 D3 A3", "E5 C5 A4"),
        ("F2 C3 A3 E4", "G4 A4 C5 E5"),
        ("C2 G2 D3 E3", "D5 G4 E4"),
        ("G2 D3 Bb3 F4", "F4 A4 Bb4 D5"),
        ("D2 A2 F3 C4", "C5 A4 F4"),
        ("Bb1 F2 D3 A3", "E4 F4 A4 C5"),
        ("A1 E2 G3 C#4", "B4 G4 E4"),
    ]

    def note(voice, at, pitch, length, velocity, gain, pan):
        events.append(dict(voice=voice, at=round(at+rng.uniform(.002, .019), 4),
                           pitch=pitch, duration=length, velocity=velocity+rng.randint(-4, 4),
                           gain=gain, pan=pan))

    for i in range(bars):
        start = 4*i
        lower, upper = changes[i % len(changes)]
        bass, fifth, third, color = lower.split()
        note("piano", start, bass, 3.55, 67, .76, -.15)
        for j, pitch in enumerate((fifth, third, color, third, fifth)):
            hand = "harp" if trio else "piano"
            note(hand, start+(.5, 1, 1.5, 2.5, 3.5)[j], pitch,
                 (2.7, 2.15, 1.55, .95, .48)[j], (56, 60, 66, 54, 48)[j],
                 .73, -.32 if trio else -.06)
        if trio:
            note("piano", start+2, color, 1.55, 63, .57, .09)
        rhythm = [(0, 1.3), (1.5, .42), (2, .91), (3, .85)] if i%2 == 0 else [
            (.04, .68), (.78, 1.42), (2.5, 1.32)]
        for j, (pitch, (at, length)) in enumerate(zip(upper.split(), rhythm)):
            note("marimba" if trio else "piano", start+at, pitch, length,
                 (84, 72, 80, 91)[j], .97, .22 if trio else .12)
    return dict(kind="bgm", length=4*bars, seed=seed, bpm=tempo, room=.19, events=events)


def ringing(name, seed):
    """One attack with room for the string and the hall to decay."""
    rng = random.Random(seed)
    bass = name.startswith("bass_")
    event = dict(voice="finger_bass" if bass else "electric_guitar", at=.01,
                 velocity=rng.randint(89, 102), duration=1.65, release=5.4)
    if name.endswith("pinch"):
        event.update(articulation="pinch_harmonic", pitch=(392 if bass else 988)*rng.uniform(.997, 1.003))
    else:
        event.update(string=4 if bass else 1, fret=10 if bass else 5,
                     vibrato_cents=7 if bass else 28,
                     moves=[dict(at=.26, technique="slide", fret=5 if bass else 7,
                                 strength=1.1, slide_ms=rng.randint(185, 245))])
        if not bass:
            event["drive"] = .47
    return dict(kind="sfx", length=10, room=.36 if bass else .47, reverb_seconds=7.2,
                seed=seed, events=[event])


def afterglow(seed, bpm, bars):
    """Sparse instrumental loop. Let the last harmonic ring across the downbeat."""
    rng = random.Random(seed)
    events = []
    harmony = [("E2", "B3 D4 G4"), ("C2", "G3 B3 E4"),
               ("G1", "D3 A3 B3"), ("D2", "A3 D4 F#4")]
    for i in range(bars):
        t = i*4
        bass, notes = harmony[i % 4]
        events.append(dict(voice="finger_bass", pitch=bass, at=t, duration=3.35,
                           release=.65, velocity=rng.randint(75, 83), gain=1.15))
        for j, note in enumerate(notes.split()):
            events.append(dict(voice="piano", pitch=note, at=t+.5*j, duration=3-.5*j,
                               velocity=rng.randint(55, 67), gain=.85, pan=-.42+.17*j))
        if i % 2 == 0:
            events.append(dict(voice="electric_guitar", string=2, fret=3, at=t+.75,
                               duration=2.5, release=3.8, gain=.58, drive=.28, pan=.25, vibrato_cents=18,
                               moves=[dict(at=.44, technique="slide", fret=8 if i%4 == 0 else 5,
                                           slide_ms=230)]))
        if i % 2 or i == bars-1:
            events.append(dict(voice="electric_guitar", articulation="pinch_harmonic",
                               pitch="B5" if i%4 < 2 else "A5", at=t+2.75, duration=1.2,
                               velocity=78, release=4.2, gain=.23, pan=-.24))
    return dict(kind="bgm", bpm=82 if bpm is None else bpm, length=4*bars, seed=seed,
                room=.24, reverb_seconds=5.6, events=events)


def pick_demo(name, seed):
    rng = random.Random(seed)
    events = []

    def hit(at, length, velocity, style, **options):
        events.append(dict(voice="electric_guitar", articulation=style, at=at,
                           velocity=velocity+rng.randint(-2, 2), duration=length,
                           release=.095, drive=.57 if name == "power_chord" else .14, **options))

    if name == "picking":
        for i, v in enumerate((30, 52, 79, 110, 89, 73, 87, 76)):
            hit(.02+.25*i, .19, v, name, string=6, fret=0)
        for i, (pitch, v) in enumerate(zip("G2 A2 B2 D3 E3".split(), (97, 73, 103, 80, 111))):
            hit(2.02+.25*i, .98 if i == 4 else .21, v, name, pitch=pitch)
        length = 4.6
    elif name == "guitar_ghost":
        for i, v in enumerate((74, 47, 60, 89, 54, 81, 98, 67, 103, 49, 76, 100)):
            position = dict(string=6 if i < 3 else 5, fret=3) if i < 6 else {}
            hit(.02+.165*i, .115, v, "ghost_note", **position)
        length = 2.4
    else:
        hit(.02, .68, 112, name, pitch="E2")
        hit(.82, .12, 71, "ghost_note")
        hit(.97, .32, 91, name, pitch="G2", direction="up", include_octave=False)
        hit(1.42, .52, 106, name, pitch="A2", strum_ms=18)
        hit(2.02, .12, 68, "ghost_note")
        hit(2.32, 1.84, 115, name, string=6, fret=0, strum_ms=24)
        length = 4.8
    return dict(kind="sfx", seed=seed, length=length, room=.085, events=events)


def electric_demo(name, seed):
    rng = random.Random(seed)
    events = []

    def note(at, duration, pitch, velocity, **options):
        events.append(dict(voice="electric_guitar", articulation=name, at=at,
                           duration=duration, pitch=pitch, drive=.47,
                           velocity=velocity+rng.randint(-4, 4), **options))

    if name == "bend":
        note(.015, 1.38, "D4", 98, bend_semitones=2, release=.65)
        note(1.69, 1.32, "E4", 85, bend_semitones=-2, release=1.5)
        length, room = 5, .21
    elif name == "palm_mute":
        for step in (0, 1, 2, 3, 5, 6, 8, 9, 10, 11, 13, 15):
            note(.01+step*.145, .121, {10: "G2", 11: "G2", 13: "A2"}.get(step, "E2"),
                 106 if step in (0, 3, 6, 8, 13) else 85, release=.022)
        length, room = 3, .075
    else:
        note(.015, 2.48, "E4", 95)
        note(2.495, .58, "G4", 87)
        note(3.075, 1.12, "F#4", 90)
        length, room = 5.3, .14
    return dict(kind="sfx", seed=seed, length=length, room=room, events=events)


def bass_demo(name, seed):
    rng = random.Random(seed)
    events = []
    if name == "ghost_note":
        for i, v in enumerate((59, 61, 82, 73, 102, 80, 98, 104, 78, 100, 108, 99)):
            events.append(dict(voice="finger_bass", articulation=name, at=.01+.166*i,
                               pitch="A1" if i < 6 else "D2", velocity=v+rng.randint(-2, 2),
                               duration=.12, release=.023))
    else:
        pitches = ("E1", "E1", "A1", "Bb1", "C2", "C2") if name == "slap" else (
                   "G2", "Bb2", "C3", "C3", "D3", "C3")
        for pitch, step, length in zip(pitches, (0, 2, 3, 5, 7, 8), (.25, .11, .24, .22, .1, .53)):
            events.append(dict(voice="finger_bass", articulation=name, pitch=pitch,
                               at=.01+.19*step, velocity=rng.randint(88, 106), duration=length, release=.065))
    return dict(kind="sfx", seed=seed, length=2.65, room=.055, events=events)


def drum_demo(name, seed):
    """Short A/B demonstrations of recorded kit gestures."""
    rng = random.Random(seed)
    events = []

    def hit(piece, at, velocity, **opts):
        events.append(dict(voice="drums", piece=piece, at=at+.01,
                           velocity=velocity+rng.randint(-3, 3), **opts))

    if name == "snare_ghost":
        for step, v in [(0, 55), (1, 47), (3, 68), (4, 84), (7, 51), (8, 69),
                        (10, 55), (11, 68), (12, 90)]:
            hit("snare" if v > 80 else "snare_ghost", .137*step, v)
        length = 2.6
    elif name == "rimshot":
        for i, piece in enumerate(("rimshot", "closed_rimshot", "open_rimshot")):
            hit(piece, i*.69, 96)
        length = 2.7
    elif name == "flam":
        for i, gap in enumerate((25, 41, 52, 62)):
            hit("flam", .65*i, 78+6*i, flam_ms=gap)
        length = 2.9
    elif name == "snare_roll":
        hit("snare_roll", 0, 68, duration=1.35)
        hit("roll_build", 1.56, 84)
        hit("open_rimshot", 4.66, 106)
        length = 6
    else:
        for i, piece in enumerate(("closed_hat", "closed_hat", "loose_hat", "closed_hat",
                                   "open_hat", "pedal_hat", "open_close_hat", "closed_hat")):
            hit(piece, (0, .24, .48, .83, 1.07, 1.75, 2.17, 2.82)[i], 85 if i%2 == 0 else 72)
        length = 3.6
    return dict(kind="sfx", seed=seed, room=.065, length=length, events=events)


def string_demo(style, seed):
    rng = random.Random(seed)
    events = []

    def note(pitch, at, duration, velocity, pan=0):
        events.append(dict(voice="strings", articulation=style, pitch=pitch, at=at+.01,
                           duration=duration, velocity=velocity+rng.randint(-2, 2), pan=pan))

    if style == "legato":
        t = 0
        for pitch, duration, v in [("A3", .65, 73), ("Bb3", .4, 80), ("C4", .75, 84),
                                   ("D4", .4, 87), ("E4", .38, 82), ("D4", .5, 78),
                                   ("C4", 1.05, 71)]:
            note(pitch, t, duration, v)
            t += duration
        length = 5.4
    elif style == "staccato":
        for i, pitch in enumerate("D3 D3 D3 A3 F3 F3 E3 A2 D3".split()):
            note(pitch, .31*i, .205, (93, 66, 70, 85, 96, 85, 73, 72, 101)[i])
        length = 3.45
    elif style == "tremolo":
        note("D3", 0, 3.25, 80, .32)
        note("A3", .73, 2.52, 70, -.35)
        note("E5", 1.65, 1.6, 81, -.15)
        length = 4.5
    else:
        note("A2", 0, 1.82, 82)
        note("A4", 2.1, 2.65, 76)
        length = 6
    return dict(kind="sfx", seed=seed, room=.09, length=length, events=events)


def wind_demo(style, seed):
    rng = random.Random(seed)
    events = []

    def note(voice, pitch, at, length, v):
        events.append(dict(voice=voice, pitch=pitch, articulation=style, at=.01+at,
                           duration=length, velocity=v+rng.randint(-2, 2)))

    if style == "legato":
        for voice, start, pitches in [("flute", 0, "E5 F5 G5 F5 E5 D5"),
                                       ("clarinet", 2.78, "D4 Eb4 F4 G4 F4 Eb4")]:
            for step, pitch in enumerate(pitches.split()):
                note(voice, pitch, start+.34*step, .34 if step < 5 else .65, (77, 79, 85, 82, 76, 72)[step])
        length = 6
    elif style == "staccato":
        for i, (voice, pitch) in enumerate([("bassoon", "C3"), ("oboe", "F4"),
                                             ("horn", "D4"), ("trumpet", "A4")]):
            for j, v in enumerate((90, 84, 64, 95)):
                note(voice, pitch, i*1.24+j*.245, .17, v)
        length = 5.5
    elif style == "vibrato":
        note("flute", "A4", 0, 2.12, 81)
        note("trumpet", "F4", 2.45, 2.05, 77)
        note("trombone", "Bb3", 4.85, 2.18, 88)
        length = 8
    else:
        note("flute", "D5", 0, 1.4, 78)
        note("horn", "F4", 1.84, 1.92, 86)
        note("tuba", "E2", 4.18, 1.38, 87)
        length = 6.45
    return dict(kind="sfx", seed=seed, room=.085, length=length, events=events)


def piano_demo(style, seed):
    rng = random.Random(seed)
    events = []

    def action(at, velocity, **opts):
        events.append(dict(voice="piano", articulation=style, at=at,
                           velocity=velocity+rng.randint(-3, 3), **opts))

    if style == "sustain_pedal":
        # Identical voicing, velocities and finger lengths, first dry then pedalled.
        for i, pitch in enumerate(("D3", "A3", "E4", "F4", "C5")):
            v = rng.randint(71, 82)
            for start in (.12, 2.32):
                events.append(dict(voice="piano", at=start+.145*i, pitch=pitch,
                                   velocity=v, duration=.22, key_release=.55))
        action(2.22, 80, duration=2.65)
        length = 6
    elif style == "key_release":
        for i, pitch in enumerate(("C2", "A2", "G3", "F4", "D5", "C6", "A6")):
            action(.01+.47*i, 78+i, pitch=pitch)
        length = 3.62
    elif style == "pedal_noise":
        for i, t in enumerate((.01, .83, 1.48, 2.37, 3.03, 3.64)):
            action(t, 81, action="down" if i%2 == 0 else "up")
        length = 5.1
    else:
        for i, t in enumerate((.01, 2.08, 4.15, 7.48)):
            action(t, 85, direction="up" if i%2 == 0 else "down")
        length = 11.55
    return dict(kind="sfx", events=events, seed=seed, length=length)


def piano_study(seed, bpm, bars):
    """Pedal changes follow each shift in harmony, leaving a short breathing space."""
    rng = random.Random(seed)
    events = []
    shapes = [
        ("D2 A2 F3 A3 E4", "A4 C5 E5 D5"),
        ("Bb1 F2 D3 A3 C4", "F5 E5 D5 A4"),
        ("F2 C3 F3 G3 A3", "C5 A4 G4 E4"),
        ("C2 G2 E3 G3 D4", "G4 D5 C5 G4"),
    ]
    for bar in range(bars):
        start = 4*bar
        chord, lead = shapes[bar%4]
        events.append(dict(voice="piano", articulation="sustain_pedal", at=start,
                           duration=3.79, pedal_noise=.64, velocity=rng.randint(67, 76)))
        for i, pitch in enumerate(chord.split()):
            events.append(dict(voice="piano", at=start+.06+i*.32, pitch=pitch, duration=.39,
                               velocity=rng.randint(54, 65), key_release=.6, pan=-.25+i*.045))
        for i, pitch in enumerate(lead.split()):
            events.append(dict(voice="piano", at=start+(.52, 1.56, 2.32, 3.02)[i], pitch=pitch,
                               duration=(.8, .64, .48, .67)[i], velocity=rng.randint(73, 86),
                               pan=.16, key_release=.62))
        if bar%4 == 3:
            events.append(dict(voice="piano", articulation="glissando", direction="down",
                               at=start+3.38, duration=.8, velocity=68, gain=.22, pan=.3))
    return dict(kind="bgm", seed=seed, length=4*bars, bpm=84 if bpm is None else bpm,
                events=events, room=.14, reverb_seconds=2.35)


def harp_demo(style, seed):
    rng = random.Random(seed)
    events = []

    def gesture(at, **kwargs):
        events.append(dict(voice="harp", articulation=style, at=at,
                           velocity=rng.randint(76, 91), **kwargs))

    if style == "glissando":
        gesture(.06, direction="up_down")
        gesture(3.9, direction="up", pan=-.2, duration=1.24)
        gesture(5.25, direction="down", pan=.2)
        gesture(8.38, direction="up", pan=-.18, gain=.78)
        gesture(10.53, direction="down", pan=.18, gain=.8)
        length = 14.2
    elif style == "arpeggio":
        gesture(.06, gain=.63, duration=2.4)
        gesture(2.15, pitches=["C3", "G3", "E4", "G4", "D5"], spread=.52, duration=1.8)
        gesture(4.06, pitches=["F3", "C4", "A4", "C5"], spread=.66, duration=2, direction="down")
        length = 7.4
    elif style == "harmonic":
        for i, pitch in enumerate(("C4", "G4", "E5", "D5", "A4")):
            gesture(.06+i*.87, pitch=pitch, duration=1.18, release=1.3, pan=.09*(i-2))
        length = 6.8
    else:
        for i, pitch in enumerate(("D3", "A3", "G3", "B3", "F3", "A3", "C4")):
            gesture(.06+i*.48, pitch=pitch, pan=(-1)**i*.12)
        length = 4.9
    return dict(kind="sfx", seed=seed, length=length, events=events, room=.08 if style == "mute" else .15)


def waterlily(seed, bpm, bars):
    """An original harp loop. A final rising sweep leads back into the first roll."""
    rng = random.Random(seed)
    events = []
    shapes = (("C3 G3 D4 E4", "G4 D5 E5", "G3 E3 G3"), ("A2 E3 G3 C4", "C5 A4 E4", "E3 A3 G3"),
              ("F2 C3 A3 E4", "A4 G4 C5", "A3 F3 E3"), ("G2 D3 A3 C4", "D5 B4 G4", "D3 G3 B3"))
    for bar in range(bars):
        start = 4*bar
        chord, melody, muted = (s.split() for s in shapes[bar%4])
        events.append(dict(voice="harp", articulation="arpeggio", at=start, pitches=chord,
                           duration=3.22, spread=.68, release=1.05, pan=-.18, velocity=rng.randint(73, 82)))
        for i, pitch in enumerate(melody):
            events.append(dict(voice="harp", articulation="harmonic", at=start+(.72, 1.54, 2.73)[i],
                               pitch=pitch, duration=(.64, 1.04, .85)[i], release=.94, pan=.19,
                               velocity=rng.randint(66, 78), gain=.76))
        for i, at in enumerate((1.98, 2.44, 3.48)):
            events.append(dict(voice="harp", articulation="mute", at=start+at, pitch=muted[i],
                               pan=-.08, velocity=rng.randint(68, 79), gain=.56))
        if bar%4 == 3:
            events.append(dict(voice="harp", articulation="glissando", at=start+2.86,
                               direction="up", duration=1.54, velocity=73, gain=.32))
    return dict(kind="bgm", seed=seed, length=4*bars, bpm=86 if bpm is None else bpm,
                events=events, room=.24, reverb_seconds=2.8)


def marimba_demo(style, seed):
    rng = random.Random(seed)
    events = []

    def strike(at, pitch, level, pan, **options):
        events.append(dict(voice="marimba", articulation=style, at=at, pitch=pitch,
                           velocity=level+rng.randint(-3, 3), pan=pan, **options))

    if style == "roll":
        strike(.06, "C4", 75, -.13, duration=1.65, release=.55)
        strike(2.18, "G4", 90, .12, duration=1.36, release=.57)
        strike(4.03, "C5", 104, .18, duration=2.22, release=.7)
        length = 7.9
    elif style == "double_stroke":
        for i, pitch in enumerate(("G3", "C4", "E4", "G4", "C5")):
            strike(.06+.8*i, pitch, (83, 93, 104, 89, 100)[i], .095*(i-2))
        length = 5.6
    else:
        # Same pitches and dynamics for an easy open-versus-stopped comparison.
        for i, pitch in enumerate(("C3", "G3", "C4", "E4", "G4", "C5", "C5")):
            strike(.06+i*.52, pitch, (80, 69, 91, 104, 92, 53, 102)[i], .075*(i-3))
        length = 4.5 if style == "dead_stroke" else 5.45
    return dict(kind="sfx", seed=seed, length=length, events=events, room=.075)


def raindrops(seed, bpm, bars):
    """A syncopated two-register marimba loop with a roll across each bar line."""
    rng = random.Random(seed)
    events = []
    shapes = (("G3 D4", "B4 A4 D5 G4"), ("E3 B3", "G4 B4 E5 D5"),
              ("C3 G3", "E5 D5 G4 B4"), ("D3 A3", "A4 F#4 E4 A4"))
    for bar in range(bars):
        base = bar*4
        bass, lead = (s.split() for s in shapes[bar%4])

        def hit(style, beat, pitch, level, pan, **options):
            events.append(dict(voice="marimba", articulation=style, at=base+beat,
                               velocity=level+rng.randint(-4, 4), pitch=pitch, pan=pan, **options))

        hit("single_stroke", 0, bass[0], 91, -.23, duration=1.12)
        hit("dead_stroke", .75, bass[1], 80, -.12)
        hit("single_stroke", 1.5, bass[1], 73, -.17, duration=.58)
        hit("dead_stroke", 2.25, bass[0], 85, -.28)
        hit("dead_stroke", 3.25, bass[1], 65, -.09)
        hit("single_stroke", .25, lead[0], 93, .14)
        hit("double_stroke", 1, lead[1], 89, .07)
        hit("single_stroke", 1.88, lead[2], 100, .24)
        hit("roll", 2.75, lead[3], 71, .18, duration=1.29, release=.39, gain=.72)
    return dict(kind="bgm", bpm=108 if bpm is None else bpm, seed=seed, length=4*bars,
                room=.18, reverb_seconds=1.76, events=events)


def percussion_demo(name, seed):
    rng = random.Random(seed)
    events = []
    voice = "timpani" if name == "timpani_techniques" else name

    def hit(at, style, level, **options):
        events.append(dict(voice=voice, at=at, articulation=style, velocity=level+rng.randint(-3, 3), **options))

    if voice == "timpani":
        hit(.05, "hit", 92, pitch="G2", duration=.72, release=.54)
        hit(1.26, "damped", 92, pitch="G2")
        hit(1.8, "damped", 84, pitch="G2")
        hit(2.42, "glissando", 88, pitch="C3")
        hit(3.92, "roll", 75, duration=1.42, pitch="D3")
        hit(6.25, "crescendo", 106, duration=2.65, pitch="A2")
        length = 12
    elif voice == "concert_bass_drum":
        hit(.05, "hit", 94, duration=1.13, release=1.4)
        hit(2.04, "muted", 96)
        hit(2.58, "muted", 80)
        hit(3.28, "side_hit", 73)
        hit(4.15, "rub", 85, duration=1.85, release=.78)
        hit(6.85, "roll", 83, duration=1.15, release=1.35)
        hit(8.98, "fast_roll", 94, duration=1.25, release=1.4)
        hit(11.32, "crescendo", 105, duration=2.38)
        length = 18.5
    else:
        hit(.05, "clash", 92, duration=1.34, release=1.15)
        hit(2.15, "short_clash", 92)
        hit(3.1, "stick", 82, duration=.6, release=.76)
        hit(4.32, "bell", 90, duration=.65, release=1.1)
        hit(5.75, "suspended", 90, duration=.87, release=1.12)
        hit(7.64, "scrape", 86, duration=.85, release=1.15)
        hit(9.38, "bowed", 90, duration=1.9, release=1.1)
        hit(12.21, "roll", 94, duration=1.32, release=1.2)
        hit(14.58, "crescendo", 100, duration=2.18)
        length = 22
    return dict(kind="sfx", seed=seed, length=length, events=events)


def bastion(seed, bpm, bars):
    """A four-bar gate defence cue. The last swell lands on the loop downbeat."""
    rng = random.Random(seed)
    events = []
    bass, cymbal = "concert_bass_drum", "orchestral_cymbal"
    figures = [("D2", "A2", "D3 F3 A3 D4"), ("F2", "C3", "F3 C4 A3 G3"),
               ("G2", "D3", "G3 Bb3 D4 F4"), ("A2", "E3", "A3 E4 C#4 E4")]
    for bar in range(bars):
        root, upper, notes = figures[bar%4]
        line = notes.split()

        def play(beat, voice, level, gain, **options):
            events.append(dict(voice=voice, at=4*bar+beat, velocity=level+rng.randint(-3, 3),
                               gain=gain, **options))

        play(0, bass, 102, .77, duration=1.15, release=1.35)
        play(0, "timpani", 101, .91, articulation="hit", pitch=root, pan=-.19, duration=.8, release=.55)
        play(.75, "timpani", 82, .86, articulation="damped", pitch=upper, pan=-.06)
        play(1.5, bass, 93, .7, articulation="muted")
        for i, beat in enumerate((0, .5, 1.5, 2.25, 2.75, 3.5)):
            play(beat, "spiccato", 89 if i%2 == 0 else 76, .5, pitch=line[(0, 1, 2, 1, 0, 3)[i]],
                 duration=.29, release=.15, pan=.25)
        if bar%4 == 0:
            play(0, cymbal, 91, .68, pan=.18)
        if bar%4 == 3 or bar == bars-1:
            play(1, "timpani", 110, .87, articulation="crescendo", pitch=root, duration=3, pan=-.15)
            play(2, cymbal, 90, .75, articulation="crescendo", duration=2, pan=.21, release=2.4)
        else:
            play(2, "timpani", 87, .85, articulation="roll", pitch=upper, duration=1.35, pan=-.12)
            play(3.5, cymbal, 83, .64, articulation="short_clash", pan=.16)
        if bar%4 == 1:
            play(2, bass, 86, .58, articulation="fast_roll", duration=1.95, release=1.1)
        if bar%4 == 2:
            play(1.75, bass, 100, .62, articulation="crescendo", duration=2.25, release=1.6)
    return dict(kind="bgm", bpm=116 if bpm is None else bpm, seed=seed, length=4*bars,
                events=events, room=.21, reverb_seconds=2.15)


def hand_demo(voice, seed):
    """Dry, isolated strokes, followed by the longer performed gestures."""
    rng = random.Random(seed)
    events = []

    def play(at, style, level, **options):
        events.append(dict(voice=voice, at=at, articulation=style, velocity=level+rng.randint(-2, 2),
                           **options))

    if voice == "tambourine":
        play(.08, "hit", 73)
        play(.65, "hit", 97)
        play(1.34, "shake", 88)
        for i in range(4):
            play(2.08+i*.28, ("down", "up")[i%2], 89 if i%2 == 0 else 77)
        play(3.49, "slow_roll", 84, duration=1.18)
        play(5.05, "roll", 79, duration=1.24)
        play(6.83, "fast_roll", 87, duration=1.34)
        play(8.83, "crescendo", 92, duration=1.75, release=2.18)
        length = 13
    elif voice == "orchestral_triangle":
        play(.08, "open", 87)
        play(2.54, "damped", 87)
        play(3.36, "muted", 87)
        play(3.76, "muted", 78)
        play(4.35, "roll", 92, duration=1.77)
        play(7.71, "damped", 74)
        play(8.46, "open", 79)
        length = 14
    else:
        for i in range(8):
            play(.05+i*.19, "shake", (94, 68, 73, 82)[i%4])
        for i, style in enumerate(("down", "up", "double_down", "double_up")):
            play(1.94+i*.32, style, 86)
        play(3.43, "large_down", 86)
        play(3.91, "large_up", 86)
        play(4.66, "hit", 88)
        play(5.22, "slap", 86)
        play(6.05, "roll", 96, duration=1.37)
        play(8.15, "crescendo", 96, duration=1.39, release=2.2)
        length = 12
    return dict(kind="sfx", seed=seed, length=length, events=events)


def boardwalk(seed, bpm, bars):
    """A light town loop with offbeat tambourine and alternating shaker strokes."""
    rng = random.Random(seed)
    events = []
    figures = [("G2", "D3", "B4 D5 G5 E5 D5"), ("E2", "B2", "B4 G4 E4 G4 A4"),
               ("C2", "G2", "E4 G4 D5 C5 G4"), ("D2", "A2", "F#4 A4 B4 A4 D5")]
    for bar in range(bars):
        def play(at, voice, velocity, gain, pan, **kw):
            events.append(dict(at=bar*4+at, voice=voice, velocity=velocity+rng.randint(-3, 3),
                               gain=gain, pan=pan, **kw))

        root, fifth, lead = figures[bar%4]
        for i in range(8):
            play(i*.5, "shaker", (91, 70, 75, 80)[i%4], .58, .32)
        for beat in (1, 3):
            play(beat, "tambourine", 88, .57, -.24, articulation="hit")
        if bar%2:
            play(1.75, "tambourine", 73, .4, -.24, articulation="up")
            play(2.25, "tambourine", 78, .46, -.24, articulation="down")
        if bar%4 == 3 or bar == bars-1:
            play(3.12, "tambourine", 78, .47, -.2, articulation="fast_roll", duration=.88)
            play(2.5, "orchestral_triangle", 74, .49, .1, articulation="roll", duration=1.5)
        else:
            play(.5, "orchestral_triangle", 78, .44, .12, articulation="open")
            play(2, "orchestral_triangle", 76, .42, .12, articulation="muted")
        for beat, pitch in [(0, root), (1.5, fifth), (2.75, root)]:
            play(beat, "pizzicato", 88, .81, -.07, pitch=pitch, duration=.57, release=.34)
        for i, (beat, pitch) in enumerate(zip((0, .75, 1.5, 2.5, 3.25), lead.split())):
            play(beat, "marimba", 88 if i in (0, 2) else 74, .77, -.08, pitch=pitch,
                 articulation="single_stroke", duration=.5, release=.39)
    return dict(kind="bgm", seed=seed, bpm=112 if bpm is None else bpm,
                length=4*bars, events=events, room=.126, reverb_seconds=1.22)


def hand_drum_demo(name, seed):
    """Dry comparisons. The three attributed quinto techniques have their own score."""
    rng = random.Random(seed)
    events = []
    voice = "conga" if name == "quinto_techniques" else name

    def hit(at, style, velocity=87, pan=0, **options):
        events.append(dict(voice=voice, at=round(at, 4), articulation=style, pan=pan,
                           velocity=velocity+rng.randint(-2, 2), **options))

    if name == "conga":
        for i, prefix in enumerate(("quinto_", "", "tumba_")):
            pan = .18*(1-i)
            hit(i*1.87+.05, prefix+"open", 95, pan)
            hit(i*1.87+.65, prefix+"muted", 89, pan)
            hit(i*1.87+1.1, prefix+"tap", 81, pan)
            hit(i*1.87+1.36, prefix+"tap", 76, pan)
        hit(5.79, "quinto_slap", 87, .18)
        hit(6.46, "slap", 90)
        hit(7.18, "low_slap", 94, -.18)
        hit(8.05, "low_open", 90, -.18)
        hit(9.16, "low_lifted", 90, -.18)
        length = 10.6
    elif name == "quinto_techniques":
        for i in range(4):
            hit(.05+i*.63, "heel", 88, -.09)
            hit(.35+i*.63, "tip", 85, .09)
        hit(2.84, "flam", 93)
        length = 4
    elif name == "bongo":
        for i, style in enumerate(("high_open", "low_open", "high_muted", "low_muted",
                                   "open_slap", "closed_slap")):
            hit(.06+i*.52, style, 88, .14 if i%2 else -.14)
        for i in range(3):
            hit(3.35+i*.47, "manoteo", 77, .12, duration=.45)
        hit(5.08, "high_finger_roll", 86, -.14, duration=.57)
        hit(5.98, "low_finger_roll", 86, .14, duration=.57)
        hit(7.03, "high_roll", 81, -.14, duration=1.08)
        hit(8.66, "low_roll", 96, .14, duration=1.21)
        length = 10.8
    else:
        for i, style in enumerate(("bass", "short_bass", "tone")):
            for j, velocity in enumerate((54, 83, 104)):
                hit(.08+i*1.46+j*.41, style, velocity)
        for i, style in enumerate(("thump", "thud", "snare", "rimshot", "slap", "kick")):
            hit(4.61+i*.55, style, 83)
        length = 8.5
    return dict(kind="sfx", seed=seed, length=length, events=events)


def plaza(seed, bpm, bars):
    """A four-bar market theme with conga answers, a cajon pulse and bongo fills."""
    rng = random.Random(seed)
    events = []
    shapes = [("D2", "F4 A4 C5 A4"), ("G2", "B4 D5 A4 G4"),
              ("C2", "E4 G4 C5 D5"), ("A2", "E5 C#5 B4 A4")]
    for bar in range(bars):
        def play(beat, voice, velocity, pan, gain, **options):
            events.append(dict(voice=voice, at=bar*4+beat, velocity=velocity+rng.randint(-3, 3),
                               pan=pan, gain=gain, **options))

        root, lead = shapes[bar%4]
        for at, style, velocity in [(0, "bass", 102), (1, "snare", 76), (1.75, "short_bass", 84),
                                    (2.5, "bass", 91), (3, "rimshot", 82)]:
            play(at, "cajon", velocity, 0, .72, articulation=style)
        for at, style, velocity in [(.5, "muted", 78), (1.25, "tap", 77), (1.5, "open", 96),
                                    (2.25, "quinto_muted", 75), (3.5, "tumba_open", 94)]:
            play(at, "conga", velocity, -.26, .62, articulation=style)
        play(.75, "bongo", 72, .22, .46, articulation="high_muted")
        play(2, "bongo", 85, .25, .54, articulation="low_open")
        if bar == bars-1 or bar%4 == 3:
            play(3, "bongo", 84, .18, .52, articulation="high_roll", duration=1, release=.25)
        elif bar%2:
            play(3, "bongo", 81, .18, .46, articulation="low_finger_roll", duration=.92)
        else:
            play(2.75, "bongo", 76, .18, .45, articulation="manoteo", duration=.78)
            play(3.75, "bongo", 85, .22, .46, articulation="high_open")
        for at in (0, 2.5):
            play(at, "finger_bass", 87, -.05, .69, pitch=root, duration=.82, release=.16)
        for i, (beat, pitch) in enumerate(zip((.25, 1, 1.75, 3.25), lead.split())):
            play(beat, "marimba", 83 if i != 2 else 93, .08, .78, pitch=pitch,
                 duration=.52, release=.44, articulation="single_stroke")
    return dict(kind="bgm", seed=seed, bpm=104 if bpm is None else bpm,
                length=4*bars, events=events, room=.14, reverb_seconds=1.35)


def bright_demo(voice, seed):
    """Compare dry strokes, full gestures and the two glockenspiel timbres."""
    rng = random.Random(seed)
    events = []

    def hit(at, style, velocity=85, **options):
        events.append(dict(voice=voice, at=round(at, 4), articulation=style,
                           velocity=velocity+rng.randint(-2, 2), **options))

    if voice == "timbales":
        hit(.06, "high", pan=.14)
        hit(.8, "low", pan=-.14)
        hit(1.73, "high_rimshot", 90, pan=.14)
        for i in range(4):
            hit(2.66+i*.34, ("high_short", "low_short")[i%2], 79, pan=.14*(-1)**i)
        hit(4.21, "accent")
        hit(5.1, "double")
        hit(6.32, "ruff")
        length = 7.85
    elif voice == "cowbell":
        for i, velocity in enumerate((40, 66, 88, 105)):
            hit(.08+i*.44, "hit", velocity)
        for i, style in enumerate(("open", "muted", "low_open", "low_muted", "double", "drumstick", "blastick")):
            hit(2.05+i*.65, style, 89)
        for i in range(9):
            hit(6.81+i*.23, "stopped", 78)
        length = 9.6
    elif voice == "claves":
        for i, style in enumerate(("hit", "bright")):
            for j, velocity in enumerate((53, 82, 98)):
                hit(.08+i*1.22+j*.36, style, velocity)
        hit(2.62, "low")
        hit(3.1, "high")
        for i in range(4):
            hit(3.69+i*.23, "side", 82)
        hit(4.87, "bounce")
        length = 5.6
    elif voice == "glockenspiel":
        for i, style in enumerate(("hit", "plastic_mallet")):
            for j, pitch in enumerate(("C6", "E6", "G6", "C7")):
                hit(.08+i*2.12+j*.39, style, (54, 76, 89, 101)[j], pitch=pitch,
                    duration=.34, release=1.06)
        for at, style, duration in [(4.6, "fast_glissando_up", .48), (5.96, "fast_glissando_down", .48),
                                    (7.36, "glissando_up", 1.08), (9.28, "glissando_down", 1.08),
                                    (11.18, "pentatonic_up", .92), (13.02, "pentatonic_down", .75),
                                    (14.72, "slow_glissando_up", 1.85), (17.42, "slow_glissando_down", 1.68)]:
            hit(at, style, 80, duration=duration, release=1.56 if at < 17 else 3.5)
        length = 22.8
    else:
        for at, style, duration in [(.05, "fast_up", .9), (2.48, "up", 1.96), (5.94, "down", 2.65),
                                    (10.16, "slow_up", 4.22), (16.05, "slow_down", 3.9),
                                    (21.6, "random", 4.5), (27.98, "aluminum", 3.6),
                                    (33.2, "long_up", 3.9), (39.8, "long_down", 4.1)]:
            hit(at, style, 83, duration=duration, release=2.4 if at < 39 else 5.8)
        length = 50
    return dict(kind="sfx", seed=seed, length=length, events=events)


def lanterns(seed, bpm, bars):
    """A two-bar 3–2 clave under a glockenspiel answer and a short timbales fill."""
    rng = random.Random(seed)
    events = []
    harmony = [("C2", "G3 E4", "E6 G6 A6"), ("A1", "E3 C4", "C7 B6 G6"),
               ("F1", "C4 A4", "A6 G6 E6"), ("G1", "D4 B4", "D6 G6 D6")]
    for bar in range(bars):
        def play(beat, voice, velocity, gain, pan, **options):
            events.append(dict(voice=voice, at=bar*4+beat, velocity=velocity+rng.randint(-2, 2),
                               gain=gain, pan=pan, **options))

        bass, chord, melody = harmony[bar%4]
        for at in (0, 2.5):
            play(at, "finger_bass", 90, .72, 0, pitch=bass, duration=.89, release=.19)
        for at in (.75, 2.25):
            for i, note in enumerate(chord.split()):
                play(at+.06*i, "harp", 85, .62, -.15, pitch=note, duration=.37, release=.48)
        for beat in ((1, 2) if bar%2 else (0, 1.5, 3)):
            play(beat, "claves", 88, .47, -.36, articulation="side" if bar%2 else "hit")
        for beat, style in ((.5, "low_muted"), (1.75, "muted"), (2.5, "low_open"), (3.5, "muted")):
            play(beat, "cowbell", 72, .27, .34, articulation=style)
        play(0, "timbales", 81, .56, -.08, articulation="low")
        play(1.25, "timbales", 76, .38, .1, articulation="high_short")
        finish = bar%4 == 3 or bar == bars-1
        if finish:
            play(3.25, "timbales", 76, .47, .12, articulation="ruff")
        else:
            play(3, "timbales", 78, .4, .12, articulation="accent" if bar%2 else "high")
        for beat, pitch in zip((.25, 1, 2.75) if bar%2 == 0 else (0, 1.5, 2), melody.split()):
            play(beat, "glockenspiel", 79, .58, .06, articulation="plastic_mallet" if bar%2 else "hit",
                 pitch=pitch, duration=.51, release=.85)
        if bar%4 == 0:
            play(0, "wind_chimes", 71, .32, -.23, articulation="fast_up", duration=1.4, release=1.4)
        if finish:
            play(2.5, "wind_chimes", 74, .4, .24, articulation="up", duration=1.5, release=1.7)
    return dict(kind="bgm", seed=seed, bpm=108 if bpm is None else bpm,
                length=4*bars, events=events, room=.115, reverb_seconds=1.27)
