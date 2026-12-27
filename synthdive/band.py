"""An eight-bar arrangement. Timing is in quarter notes."""
import random


def strum(pitches, at, duration, velocity=78, *, up=False, spread=.075, muted=False):
    """Expand a low-to-high guitar voicing into individually editable notes."""
    if not 1 <= len(pitches) <= 6 or not 0 <= spread < duration:
        raise ValueError("Use 1–6 strings and a spread shorter than the stroke")
    if type(velocity) is not int or not 1 <= velocity <= 127:
        raise ValueError("velocity must be an integer from 1 to 127")
    events = []
    for i, pitch in enumerate(reversed(pitches) if up else pitches):
        delta = spread*i/max(1, len(pitches)-1)
        events.append(dict(voice="acoustic_guitar", pitch=pitch, at=at+delta,
                           duration=duration-delta, muted=muted,
                           velocity=max(1, velocity-3*i)))
    return events


def trail(seed, bpm, bars):
    rng = random.Random(seed)
    events = []
    # Guitar shapes from low to high, bass root / fifth, and upper strings.
    changes = [
        ("E2 B2 E3 G3 B3 F#4", "E1 B1", "B4 G4 F#4 E4"),
        ("C3 E3 G3 B3 E4", "C2 G1", "G4 B4 D5"),
        ("G2 B2 D3 G3 B3 G4", "G1 D2", "D5 B4 A4 G4"),
        ("D3 A3 D4 F#4", "D2 A1", "F#4 A4 D5"),
        ("A2 E3 G3 C4 E4", "A1 E2", "E5 D5 C5 B4"),
        ("E2 B2 E3 G3 B3 E4", "E1 B1", "G4 B4 E5"),
        ("C3 E3 G3 B3 E4", "C2 G1", "E5 D5 B4 G4"),
        ("D3 A3 D4 F#4", "D2 A1", "A4 F#4 D4"),
    ]

    def add(voice, beat, velocity, gain, pan=0, **kwargs):
        events.append(dict(voice=voice, at=round(beat+rng.uniform(.001, .015), 4),
                           velocity=velocity+rng.randint(-3, 3), gain=gain, pan=pan, **kwargs))

    def hit(piece, beat, velocity, gain, pan=0):
        add("drums", beat, velocity, gain, pan, piece=piece)

    for bar in range(bars):
        b = bar*4
        chord, bass, melody = (s.split() for s in changes[bar % 8])
        strokes = [
            (0, 1.1, 76, False, False), (1.5, .4, 63, True, False),
            (2, .28, 72, False, True), (2.75, .66, 69, False, False),
            (3.5, .39, 57, True, False),
        ]
        if bar%2:
            strokes = [(0, .78, 73, False, False), (1, .23, 67, False, True),
                       (1.5, .42, 61, True, False), (2, 1.27, 78, False, False)]
            if bar%4 != 3:
                strokes.append((3.5, .41, 60, True, False))
        for at, length, vel, up, mute in strokes:
            notes = chord[-3:] if up else chord
            for event in strum(notes, b+at, length, vel, up=up, muted=mute,
                               spread=rng.uniform(.04, .105)):
                event.update(gain=.63, pan=-.32)
                events.append(event)
        for at, degree, duration, vel in [(0, 0, 1.28, 86), (1.5, 1, .41, 71),
                                          (2, 0, .56, 83), (2.75, 0, .31, 59),
                                          (3.5, 1, .37, 75)]:
            add("finger_bass" if bar%8 < 4 else "pick_bass", b+at, vel, 1.04,
                pitch=bass[degree], duration=duration, muted=vel < 60)
        line = [(0, 1.39), (1.48, .56), (2, .78), (2.77, 1.14)] if bar%2 == 0 else [
            (0, 1.42), (1.51, .92), (2.5, 1.42)]
        for j, (pitch, (at, duration)) in enumerate(zip(melody, line)):
            add("strings", b+at, (81, 71, 74, 78)[j], .62, .18,
                pitch=pitch, duration=duration)
        for at, pitch in zip((.5, 1.5, 3), chord[-4:-1]):
            add("pizzicato" if bar%8 < 4 else "spiccato", b+at, 72, .53, .41,
                pitch=pitch, duration=.44)
        for at in (0, 1.5, 2.75):
            hit("kick", b+at, 87 if at == 0 else 75, 1.36)
        for at in (1, 3):
            hit("cross_stick" if bar%8 < 4 else "snare", b+at, 85, .68, -.06)
        for j in range(8):
            opened = j == 7 and bar%2 == 1
            hit("open_hat" if opened else "closed_hat", b+j*.5,
                53 if j%2 else 67, .28, -.24)
        if bar%8 == 4:
            hit("crash", b, 83, .35, -.28)
        if bar%4 == 3:
            hit("high_tom", b+3.5, 70, .6, -.18)
            hit("low_tom", b+3.75, 77, .68, .21)
    return dict(kind="bgm", length=bars*4, bpm=100 if bpm is None else bpm,
                events=events, seed=seed, room=.14)


def legato(seed, bpm, bars):
    """D minor duet. The two guitar parts are independent physical strings."""
    rng = random.Random(seed)
    events = []

    def phrase(voice, string, at, duration, frets, changes, velocity, pan):
        moves = []
        for (when, technique), fret in zip(changes, frets[1:], strict=True):
            moves.append(dict(at=when, technique=technique, fret=fret))
        events.append(dict(voice=voice, string=string, fret=frets[0], at=at,
                           duration=duration, moves=moves, pan=pan,
                           velocity=velocity+rng.randint(-3, 3)))

    slide, hammer, pull = "slide", "hammer_on", "pull_off"
    guitar = "acoustic_guitar"
    for bar in range(bars):
        t = bar*4
        i = bar % 4
        bass = "finger_bass" if bar%8 < 4 else "pick_bass"
        # D, C, Bb, A. Let the bass answer the melody between beats.
        root = (5, 3, 1, 0)[i]
        phrase(bass, 3, t, 1.88, [root, root+2, root], [(1.25, hammer), (1.56, pull)], 78, 0)
        phrase(bass, 4, t+2, 1.87, [(5, 3, 1, 5)[i], (8, 6, 3, 9)[i]],
               [(.92, slide)], 72, 0)
        phrase(guitar, 4, t+.04, 1.92, [(0, 2, 3, 2)[i]], [], 58, -.29)
        phrase(guitar, 3, t+.53, 1.33, [(2, 0, 3, 2)[i]], [], 56, -.24)
        if i == 0:
            phrase(guitar, 2, t, 1.94, [3, 5, 6, 5], [(.54, slide), (1, hammer), (1.48, pull)], 89, .19)
            phrase(guitar, 1, t+2, 1.85, [5, 3, 1], [(.66, pull), (1.08, slide)], 83, .16)
        elif i == 1:
            phrase(guitar, 2, t, 2.28, [1, 3, 5], [(.45, hammer), (.86, slide)], 89, .19)
            phrase(guitar, 1, t+2.5, 1.42, [3, 5, 3], [(.47, hammer), (.76, pull)], 82, .16)
        elif i == 2:
            # Two fingers travel together on adjacent strings.
            for string, start in [(2, 3), (1, 1)]:
                phrase(guitar, string, t, 1.87, [start, start+2, start],
                       [(.72, slide), (1.34, slide)], 75, .1*string)
            phrase(guitar, 2, t+2, 1.85, [6, 3, 1], [(.65, pull), (1.12, slide)], 82, .17)
        else:
            phrase(guitar, 2, t, 1.92, [2, 5, 2], [(.37, hammer), (1.1, pull)], 86, .19)
            phrase(guitar, 3, t+2, 1.89, [2, 4, 6], [(.54, hammer), (.88, slide)], 83, .14)
    return dict(kind="bgm", length=bars*4, bpm=94 if bpm is None else bpm,
                events=events, seed=seed, room=.12)


def pick_riff(seed, bpm, bars):
    """Solo electric in E. Short low-string figures answer ringing fifths."""
    rng = random.Random(seed)
    events = []

    def stroke(step, style, velocity, beats, **options):
        # Sixteenth-note grid, with a slightly late offbeat and a little room to lift.
        at = bar*4 + step/4 + (.014 if step%2 else 0) + rng.uniform(.001, .013)
        events.append(dict(voice="electric_guitar", articulation=style, at=round(at, 4),
                           duration=beats, velocity=velocity+rng.randint(-3, 3),
                           release=.125, drive=.56, **options))

    def pick(step, pitch, velocity, beats=.20):
        stroke(step, "picking", velocity, beats, pitch=pitch)

    def ghost(step, velocity, **position):
        stroke(step, "ghost_note", velocity, .14, gain=.78, **position)

    def chord(step, root, velocity, beats, up=False):
        stroke(step, "power_chord", velocity, beats, pitch=root, gain=1.16,
               direction="up" if up else "down", include_octave=not up)

    for bar in range(bars):
        turn = bar % 4
        if turn in (0, 2):
            pick(0, "E2", 109, .37)
            ghost(2, 58, string=6, fret=0)
            pick(3, "E2", 76)
            pick(4, "G2", 100, .31)
            pick(6, "E2", 87)
            ghost(7, 69)
            if turn == 0:
                chord(8, "A2", 115, .82)
                ghost(12, 55)
                chord(13, "G2", 92, .36, up=True)
                pick(15, "D3" if bar < 4 else "B2", 78)
            else:
                chord(8, "C3", 111, .41)
                chord(11, "D3", 94, .74, up=True)
                ghost(15, 59)
        elif turn == 1:
            chord(0, "E2", 114, .67)
            ghost(3, 61, pitch="A2")
            pick(4, "B2", 99, .35)
            pick(6, "A2", 77)
            pick(7, "G2", 87)
            pick(8, "E2", 108, .38)
            ghost(10, 50, pitch="E2")
            pick(11, "E2", 72)
            if bar < 4:
                chord(12, "G2", 110, .68)
            else:
                pick(12, "G2", 102)
                pick(13, "A2", 84)
                pick(14, "Bb2", 75)
                pick(15, "B2", 101)
        else:
            chord(0, "A2", 112, 1.28)
            ghost(6, 80)
            ghost(7, 48)
            chord(8, "G2", 107, .58)
            if bar < 4:
                pick(11, "B2", 83)
                pick(12, "A2", 103, .36)
                pick(14, "G2", 91)
                pick(15, "F#2", 75)
            else:
                chord(11, "F#2", 90, .41, up=True)
                chord(14, "B2", 114, .32)
    return dict(kind="bgm", seed=seed, length=4*bars, bpm=112 if bpm is None else bpm,
                events=events, room=.115, reverb_seconds=.82)


def overdrive(seed, bpm, bars):
    """Palm-muted pedal rhythm with a separate lead guitar and a four-bar turnaround."""
    rng = random.Random(seed)
    events = []
    for i in range(bars):
        t = i*4
        root, bass, fifth = [("E2", "E1", "B2"), ("G2", "G1", "D3"),
                             ("A2", "A1", "E3"), ("B2", "B1", "F#3")][i % 4]
        for step in (0, .5, .75, 1.5, 2, 2.25, 2.75, 3.5):
            accent = step in (0, 1.5, 2.75)
            events.append(dict(voice="electric_guitar", articulation="palm_mute", pitch=root,
                               at=t+step, duration=.21, release=.02, drive=.77, pan=-.32,
                               velocity=rng.randint(99, 108) if accent else rng.randint(76, 88), gain=1.02))
            if accent:
                events.append(dict(voice="electric_guitar", articulation="palm_mute", pitch=fifth,
                                   at=t+step+.012, duration=.22, drive=.77, velocity=84, pan=.39, gain=.75))
                events.append(dict(voice="pick_bass", pitch=bass, at=t+step, duration=.92,
                                   release=.07, velocity=88, gain=1.18))
        for piece, beats, gain in [("kick", (0, 1.5, 2.75), 1.3), ("snare", (1, 3), .94),
                                   ("closed_hat", (.5, 1, 1.5, 2, 2.5, 3, 3.5), .39)]:
            for beat in beats:
                events.append(dict(voice="drums", piece=piece, at=t+beat, gain=gain,
                                   velocity=rng.randint(77, 90)))
        if i % 4 == 0:
            events.append(dict(voice="drums", piece="crash", at=t, velocity=72, gain=.52))
        for beat, pitch, duration, bend in [
            [(1.5, "D4", 1.92, 2)],
            [(.5, "G4", 1.35, 0), (2, "B4", 1.56, 0)],
            [(0, "E5", 1.8, -2), (2.5, "C5", 1.1, 0)],
            [(0, "A4", 1.35, 0), (1.5, "F#4", 1.2, 0), (3, "D#4", .92, 1)],
        ][i % 4]:
            options = dict(articulation="bend", bend_semitones=bend) if bend else dict(articulation="tremolo_picking")
            events.append(dict(voice="electric_guitar", pitch=pitch, at=t+beat, duration=duration,
                               release=.32, drive=.64, gain=.8, velocity=94, pan=.12, **options))
    return dict(kind="bgm", bpm=116 if bpm is None else bpm, length=bars*4, events=events, seed=seed, room=.115)


def pocket(seed, bpm, bars):
    """A syncopated bass line alternating thumb, dead strokes and octave pops."""
    rng = random.Random(seed)
    events = []
    for i in range(bars):
        t = i*4
        root, high, turn, chord = [
            ("A1", "A2", "C2", ("G3", "C4", "E4")),
            ("C2", "C3", "B1", ("G3", "B3", "D4")),
            ("G1", "G2", "A1", ("F3", "B3", "D4")),
            ("E1", "E2", "G1", ("G#3", "D4", "F#4")),
        ][i % 4]
        for step, pitch, length, velocity in [
            (0, root, .42, 105), (2, None, .13, 85), (3, high, .23, 91),
            (5, None, .15, 103), (6, root, .31, 100), (8, turn, .37, 93),
            (10, high, .28, 95), (11, None, .12, 98), (13, root, .22, 93),
            (14, high if i%2 else turn, .32, 87),
        ]:
            kind = "ghost_note" if pitch is None else "pop" if pitch == high else "slap"
            events.append(dict(voice="finger_bass", pitch=pitch or root, articulation=kind,
                               at=t+step/4+(.024 if step%2 else 0), duration=length, release=.032,
                               velocity=velocity+rng.randint(-3, 3), gain=1.12 if pitch else .96))
        for beat in (1.25, 3):
            for j, pitch in enumerate(chord):
                events.append(dict(voice="electric_guitar", pitch=pitch, at=t+beat+.018*j,
                                   duration=.18, release=.04, velocity=77-j*4, gain=.36, pan=.35))
        for piece, grid, gain in [("kick", (0, 1.5, 2.25), .98), ("snare", (1, 3), .68),
                                  ("closed_hat", (0, .5, 1, 1.5, 2, 2.5, 3, 3.5), .36)]:
            for beat in grid:
                events.append(dict(voice="drums", piece=piece, at=t+beat, gain=gain,
                                   velocity=rng.randint(68, 82), pan=-.24 if piece=="closed_hat" else 0))
    return dict(kind="bgm", bpm=106 if bpm is None else bpm, length=bars*4,
                events=events, seed=seed, room=.093)


def backbeat(seed, bpm, bars):
    """An alternate drummer for Pocket, with a four-bar fill."""
    score = pocket(seed, bpm, bars)
    events = [e for e in score["events"] if e["voice"] != "drums"]
    rng = random.Random(seed)

    def hit(piece, beat, v, gain=1., **opts):
        events.append(dict(voice="drums", piece=piece, at=t+beat, velocity=v+rng.randint(-3, 3),
                           pan=-.23 if piece.endswith("_hat") else 0, gain=gain, **opts))

    for bar in range(bars):
        t = 4*bar
        fill = bar%4 == 3 or bar == bars-1
        for beat in (0, .75, 1.5, 2.25):
            hit("kick", beat, 84 if beat != .75 else 69, 1.08)
        hit("snare" if bar%2 == 0 else "rimshot", 1, 87, .74)
        for beat in (.52, 1.76, 2.02):
            hit("snare_ghost", beat, 55 if beat < 1 else 67, .94)
        for step in range(6 if fill else 8):
            piece = "closed_hat"
            if step == 3:
                piece = "loose_hat" if bar%2 == 0 else "open_close_hat"
            if step == 7:
                piece = "open_hat"
            hit(piece, step/2, 81 if step%2 == 0 else 70, .44)
        if fill:
            hit("snare_roll", 2.5, 77, .72, duration=.97)
            hit("flam", 3.5, 94, .75, flam_ms=41)
        else:
            hit("open_rimshot" if bar%2 == 0 else "flam", 3, 85, .72)
            hit("pedal_hat", 3.82, 73, .58)
    return dict(score, events=events)


def chamber(seed, bpm, bars):
    """A connected upper line over cello pulses, bowed bass and tremolo."""
    rng = random.Random(seed)
    events = []
    harmony = [
        ("D2", "A2", "F3", "A3", ("D4", "E4", "F4", "E4")),
        ("Bb2", "F3", "D3", "F4", ("D4", "C4", "D4", "E4")),
        ("G2", "D3", "Bb3", "D4", ("F4", "G4", "F4", "E4")),
        ("A2", "E3", "C#3", "E4", ("D4", "C#4", "B3", "C#4")),
    ]
    for bar in range(bars):
        bass, fifth, third, upper, lead = harmony[bar % 4]

        def note(style, pitch, beat, length, v, gain, pan):
            events.append(dict(voice="strings", articulation=style, pitch=pitch,
                               at=bar*4+beat, duration=length, velocity=v+rng.randint(-3, 3),
                               gain=gain, pan=pan))

        note("vibrato", bass, 0, 3.69, 78, .61, .14)
        note("tremolo", upper, .5, 3.36, 69, .45, -.36)
        for beat, pitch, v in [(0, fifth, 90), (.5, fifth, 67), (1.5, third, 86),
                               (2.25, fifth, 76), (3, third, 81), (3.5, fifth, 66)]:
            note("staccato", pitch, beat, .29, v, .78, .36)
        for pitch, beat, length, v in zip(lead, (0, 1.5, 2, 3.25), (1.5, .5, 1.25, .75),
                                          (80, 78, 86, 78)):
            note("legato", pitch, beat, length, v, 1., -.14)
    return dict(kind="bgm", seed=seed, bpm=92 if bpm is None else bpm, length=bars*4,
                events=events, room=.2, reverb_seconds=2.25)


def windswept(seed, bpm, bars):
    """Alternating woodwind and brass lines over short double reeds."""
    rng = random.Random(seed)
    events = []
    phrases = [
        ("D3", "A3", "F4", "flute", "A4 B4 C5 B4 A4"),
        ("G2", "D3", "B3", "clarinet", "G4 A4 B4 A4 G4"),
        ("Bb2", "F3", "D4", "trumpet", "F4 G4 A4 Bb4 A4"),
        ("A2", "E3", "C#4", "flute", "E5 D5 C#5 D5 E5"),
    ]
    for bar in range(bars):
        bass, fifth, third, lead, pitches = phrases[bar % 4]

        def note(voice, style, pitch, beat, duration, v, gain, pan):
            events.append(dict(voice=voice, articulation=style, pitch=pitch, at=4*bar+beat,
                               duration=duration, velocity=v+rng.randint(-3, 3), gain=gain, pan=pan))

        for beat, pitch, v in [(0, bass, 96), (.5, fifth, 81), (1.5, bass, 85),
                               (2.5, fifth, 87), (3, bass, 85), (3.5, fifth, 74)]:
            note("bassoon", "staccato", pitch, beat, .32, v, .8, .22)
        note("trombone", "vibrato", fifth, 0, 3.56, 74, .43, .32)
        note("oboe", "vibrato", third, .5, 2.85, 66, .51, -.33)
        for pitch, beat, duration, v in zip(pitches.split(), (0, 1, 1.5, 2.5, 3),
                                            (1, .5, 1, .5, .76), (83, 79, 88, 80, 77)):
            note(lead, "legato", pitch, beat, duration, v, 1., -.12)
        if bar % 2 == 0:
            note("horn", "flutter_tonguing", third, 2.5, 1.26, 79, .42, .18)
        else:
            note("flute", "flutter_tonguing", "D5" if bar % 4 == 1 else "A4", 3, .76, 71, .49, -.4)
    return dict(kind="bgm", seed=seed, length=bars*4, bpm=104 if bpm is None else bpm,
                events=events, room=.18, reverb_seconds=1.88)
