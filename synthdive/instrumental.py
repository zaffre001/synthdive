"""Acoustic, mallet, hand percussion and FM players for the long scores."""
from .parts import key, shifted


def acoustic(play, name, role, i, size, harmony, tune):
    bass, *chord = harmony
    quiet = role in ("bridge", "intro", "turn", "pickup")
    peak = role == "cadence"
    if name == "waterlily":
        # The middle lets the harp speak at its ordinary pitch. Harmonics
        # return over a rolled chord, then the left hand damps the echo.
        if quiet:
            play("harp", 0, shifted(bass, 12), 3.3, 77, .82, -.22)
            play("harp", 1.5, chord[1], 1.7, 63, .63, -.14)
        else:
            play("harp", 0, None, 3.23, 83, .93, -.2, articulation="arpeggio",
                 pitches=[shifted(bass, 12), *chord], spread=.48, direction="down" if i%2 else "up")
            for t in (.75, 2.25, 3.5):
                play("harp", t, chord[0], .24, 67, .57, -.15, articulation="mute")
        for t, pitch, gate in tune:
            style = {} if quiet else dict(articulation="harmonic")
            play("harp", t, pitch, gate, 78, .83, .22, release=.77, **style)
        if role == "bridge" and i == size-1:
            play("harp", 3, None, 1.15, 73, .32, .31, articulation="glissando", direction="up")
        return

    trio = name == "grove"
    study = name == "piano_study"
    if study:
        # Lift early before the suspension resolves, so the clashing
        # notes don't both remain in the pedal for the rest of the bar.
        play("piano", 0, None, .86 if quiet and i == size-1 else 3.6, 66, 1,
             articulation="sustain_pedal", pedal_noise=.48)
    play("piano", 0, bass, 2.75 if quiet else 3.62, 62 if quiet else 73, .83, -.19)
    hand = "harp" if trio else "piano"
    if quiet:
        for j, pitch in enumerate(chord):
            play(hand, 1.5+j*.035, pitch, 1.72, 57, .61, -.22)
    elif study:
        for t in (.5, 1.5, 2.5, 3.5):
            for k in (0, 2):
                play("piano", t, chord[k], .32, 63, .69, -.16, key_release=.47)
    else:
        # Cross the dotted melody with two groups of three left-hand notes.
        for j, k in enumerate((0, 1, 2, 1, 2, 0)):
            play(hand, j*2/3, chord[k], .62, 69 if j%3 == 0 else 56, .64, -.27)
    for t, pitch, gate in tune:
        if trio and not quiet:
            play("marimba", t, pitch, gate, 87, .92, .22,
                 articulation="roll" if gate > 1.6 else "single_stroke", release=.39)
        else:
            play("piano", t, pitch, gate, 79 if quiet else 89, .95, .17, key_release=.62 if study else 0)
        if peak and gate > 1:
            play("piano", t, shifted(pitch, -12), gate, 72, .62, .08)


def percussion(play, name, role, i, size, harmony, tune):
    bass, *chord = harmony
    solo = role == "break"
    quiet = role in ("bridge", "pickup") and i < size-2
    finish = i == size-1

    def hit(voice, t, style, gain, pan, duration=.32):
        play(voice, t, None, duration, 82, gain, pan, articulation=style, release=.27)

    if name == "raindrops":
        low = shifted(bass, 24)
        # A solo for two hands: dry cross accents against straight strokes.
        if solo:
            for k in range(3):
                play("marimba", 4*k/3, low, .3, 94, 1, -.23, articulation="dead_stroke")
            for k in range(4):
                play("marimba", k, shifted(chord[k%3], 12), .4, 82, .89, .21,
                     articulation="double_stroke", release=.19)
            return
        play("marimba", 0, low, 1.08, 88, .9, -.24, articulation="single_stroke")
        if not quiet:
            for t in (.75, 2.25, 3.5):
                play("marimba", t, chord[2], .25, 78, .71, -.08, articulation="dead_stroke")
    elif name == "boardwalk":
        for t in ((0,) if quiet else (0, 1.5, 2.75)):
            play("pizzicato", t, shifted(bass, 12), .64, 84, .8, -.11)
        if not quiet:
            for k in range(8 if not solo else 4):
                hit("shaker", k*(1 if solo else .5), "down" if k%2 == 0 else "up", .44, .32)
            for t in ((0, 4/3, 8/3) if solo else (1, 3)):
                hit("tambourine", t, "hit", .58, -.23)
        if finish:
            hit("orchestral_triangle", 2.5, "roll", .47, .15, 1.5)
    elif name == "plaza":
        if not solo:
            for t in (0, 2.5):
                play("finger_bass", t, bass, .83, 91, .74)
        for t in ((0, 2) if quiet else (0, 1.75, 2.5, 3)):
            hit("cajon", t, "snare" if t == 3 else "bass", .72, 0)
        # One hand drum calls, the other takes its space in the next bar.
        if not quiet:
            if solo and i%2:
                for t in (.25, .75, 1.5, 2.25, 2.75):
                    hit("bongo", t, "low_open" if t == 1.5 else "high_open", .62, .24)
            else:
                for t in (.5, 1.25, 1.5, 2.25, 3.5):
                    hit("conga", t, "open" if t in (1.5, 3.5) else "muted", .68, -.28)
        if finish:
            hit("bongo", 3, "high_roll", .62, .26, 1)
    else:
        # Preserve both sides of the 3–2 clave through the percussion break.
        for t in ((1, 2) if i%2 else (0, 1.5, 3)):
            hit("claves", t, "side" if i%2 else "hit", .48, -.31)
        if not solo:
            for t in (0, 2.5):
                play("finger_bass", t, bass, .9, 91, .76)
            for k, pitch in enumerate(chord):
                play("harp", .75+k*.058, pitch, .59, 77, .66, -.18)
        if not quiet:
            for t in (.5, 1.75, 2.5, 3.5):
                hit("cowbell", t, "low_open" if t == 2.5 else "muted", .31, .34)
            for t in ((0, .75, 1.25, 2, 2.75, 3.25) if solo else (0, 1.25)):
                hit("timbales", t, "low" if t in (0, 2) else "high_short", .54, .08)
        if finish:
            hit("wind_chimes", 2.5, "up", .38, .23, 1.5)
    if solo:
        return
    for t, pitch, gate in tune:
        if name == "lanterns":
            if quiet:
                play("harp", t, pitch, gate, 81, .86, .15)
            else:
                play("glockenspiel", t, shifted(pitch, 24), gate, 75, .52, .1, articulation="hit", release=.7)
        else:
            play("marimba", t, pitch, gate, 78 if quiet else 89, .84, .12,
                 articulation="roll" if gate >= 1.6 else "single_stroke", release=.33)


def electronic(play, name, role, i, size, harmony, tune):
    bass, *chord = harmony
    night = name == "nightbus"
    drive = name == "fm_drive"
    quiet = role in ("bridge", "break", "pickup") and i < size-2
    build = role == "build"
    if night and key(bass) < 36:
        bass = shifted(bass, 12)
    beats = (0, 2) if quiet else (0, .75, 1.5, 2.25, 3.5) if drive else (0, 1.5, 2.75)
    for t in beats:
        pitch = shifted(bass, 12) if drive and t == .75 else bass
        if drive and i%4 < 2:
            play(None, t, pitch, .4, 95, .9, part="tx81z_bass")
        else:
            voice = "lately_bass_dexed" if drive else "tx81z_clavisynth" if night else "dx7_bass"
            play(voice, t, pitch, .78 if quiet else .45, 99, 1, release=.13)
    keys = "tx81z_dirty_grand" if drive else "tx81z_fm_piano" if night else "dx7_epiano_1_hexter"
    for t in ((0,) if quiet else (.5, 1.5, 2.5, 3.5) if build else (.5, 1.75, 2.75)):
        for k, pitch in enumerate(chord):
            play(keys, t+k*.012, pitch, 2.93 if quiet else .38, 74, .52, -.39+k*.29, release=.34)
    # Keep each line in one octave, including the C5 ceiling of this patch.
    octave = -12 if drive and any(key(p) > 72 for _, p, _ in tune) else 0
    for t, pitch, gate in tune:
        if drive:
            play(keys, t, shifted(pitch, octave), gate, 88, .82, .12, release=.23)
        elif night:
            if role == "solo" or (role == "cadence" and i%2 == 0):
                play("tenor_sax", t, pitch, gate, 84, .79, -.13, articulation="vibrato" if gate > 1 else "sustain")
            else:
                play("vibraphone", t, pitch, gate, 81, .86, .28, release=.63)
        elif role == "solo" and i%2:
            play("dx7_brass_7_dexed", t, pitch, gate, 81, .74, -.13, release=.21)
        else:
            play("dx7_epiano_bright_hexter", t, pitch, gate, 94, .91, .15)
    if night:
        for t in ((0, 2) if quiet else (0, 1.5, 2.25)):
            play("frame_drum", t, None, .4, 96, .91, release=.16)
        if not quiet:
            for t in (1, 3):
                play("handclap", t, None, .26, 84, .46, -.16, articulation="group", release=.2)
        return
    if not quiet:
        for t in beats:
            play("tx81z_drums", t, None, .37, 100, 1.06, articulation="kick_compressed" if drive else "kick_1")
    for t in ((2,) if quiet else (1, 3)):
        play("tx81z_drums", t, None, .32, 84, .66, -.12, articulation="snare_1_low" if drive else "snare_2_low")
    if not quiet:
        for k in range(8):
            play("tx81z_drums", k*.5, None, .19, 62, .32, .28, articulation="hat_high" if k%2 else "hat_low")
    if drive and build and i == size-1:
        for k, style in enumerate(("tom_2_high", "tom_2_med", "tom_2_low")):
            play("tx81z_drums", 3.25+k*.25, None, .26, 85+k*5, .6, .25-k*.25, articulation=style)
