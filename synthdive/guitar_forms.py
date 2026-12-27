"""String phrasing, rhythm guitar, bass and kit for the instrumental songs."""
from .frets import GUITAR
from .parts import key, shifted


def _fretted(play, voice, tune, gain, *, lead=False, bend=False):
    """Connect neighbouring notes with one pick. Leave long ties intact."""
    i = 0
    while i < len(tune):
        t, pitch, gate = tune[i]
        midi = key(pitch)
        string = next(j for j, root in enumerate(GUITAR, 1) if midi-root >= 3)
        fret = midi-GUITAR[string-1]
        opts = dict(string=string, fret=fret)
        electric = voice != "acoustic_guitar"
        if lead:
            opts["part"] = "lead"
        if electric:
            opts["articulation"] = "picking"
            if gate > 1.1:
                opts["vibrato_cents"] = 27 if lead else 16
        if bend and i == 0 and 1.25 <= gate < 2 and midi >= 59:
            opts.update(articulation="bend", fret=fret-2, bend_semitones=2, vibrato_cents=29)
        elif i+1 < len(tune) and gate < 1.5:
            when, nxt, hold = tune[i+1]
            delta = key(nxt)-midi
            if 0 < abs(delta) <= 4 and 1 <= fret+delta <= 20 and when-t-gate < .18 and hold < 2:
                technique = "slide" if abs(delta) > 2 else "hammer_on" if delta > 0 else "pull_off"
                move = dict(at=round(when-t, 5), fret=fret+delta, technique=technique)
                if technique == "slide":
                    move["slide_ms"] = 53
                opts["moves"] = [move]
                gate = round(when-t+hold, 5)
                i += 1
        play(voice, t, None, gate, 93 if lead or bend else 81, gain, .09 if lead else .19,
             release=.19, **opts)
        i += 1


def _kit(play, kicks, *, band=False, quiet=False, alternate=False, fill=False, crash=False):
    def hit(piece, t, velocity, gain, duration=.38):
        part = dict(part="kick" if piece == "kick" else "kit") if band else {}
        play(None if band else "drums", t, None, duration, velocity, gain,
             -.24 if piece.endswith("_hat") else 0, piece=piece, **part)

    for t in kicks:
        hit("kick", t, 94, 1.19)
    if crash:
        hit("crash", 0, 85, .47, 2.2)
    for t in ((2,) if quiet else (1, 3)):
        hit("rimshot" if alternate else "snare", t+.012, 87, .8, .54)
    if alternate:
        for t in (.52, 1.76, 2.02):
            hit("snare_ghost", t, 55, .59, .21)
    for k in range(4 if quiet else 8):
        hat = "open_hat" if k == 7 and not fill else "closed_hat"
        hit(hat, k if quiet else k*.5, 68 if k%2 == 0 else 57, .32)
    if fill:
        for k, piece in enumerate(("snare", "high_tom", "low_tom")):
            hit(piece, 3.25+k*.25, 83+5*k, .76)


def _rock(play, name, role, i, size, harmony, tune):
    bass, *chord = harmony
    if bass == "E2":
        bass = "E1"
    low = shifted(bass, 12)
    band = name in ("pick_band", "pick_solo")
    riff = name == "pick_riff"
    quiet = role in ("break", "pickup")
    build = role == "build"
    end = role == "cadence" and i == size-1
    # Outline the actual chord on slash bass notes in the break and build.
    root = {"F#1": "D3", "G1": "E2"}.get(bass, low) if quiet or build else low
    if quiet:
        strokes = [(0, root, 1.36, "picking"), (1.5, chord[0], 1.53, "picking")]
    elif build:
        strokes = [(t, root, .32, "palm_mute") for t in (.5, 1.5, 2.5, 3.5)]
        if i == size-1:
            strokes = [(0, root, 1.76, "power_chord"), (2.5, root, .33, "palm_mute")]
    elif end:
        strokes = [(0, root, 3.2, "power_chord")]
    else:
        strokes = [(0, root, 1.22, "power_chord"), (1.25, root, .12, "ghost_note"),
                   (1.5, root, .32, "palm_mute"), (2, root, .45, "palm_mute"),
                   (2.75, root, .69, "power_chord"), (3.5, root, .24, "palm_mute")]
    if band or riff:
        # Let the single-guitar cut carry the suspended top voice, too.
        if quiet or build or end:
            strokes += [(t, pitch, gate, "picking") for t, pitch, gate in tune]
        elif i%2:
            strokes = strokes[:4]+[(2.75, chord[1], .43, "picking"), (3.5, chord[2], .46, "picking")]
    for t, pitch, gate, style in strokes:
        if riff and style == "palm_mute":
            # The solo riff uses just the original DI bank.
            style, gate = "picking", .18
        if not band:
            play("electric_guitar", t, pitch, gate, 96, .88, 0 if riff else -.35,
                 articulation=style, release=.08)
        else:
            for delay, pan in ((0, -.82), (.016, .82)):
                play(None, t+delay, pitch, gate, 96 if not delay else 91, .91, pan,
                     part="guitars", articulation=style, release=.098,
                     **(dict(strum_ms=15 if delay else 9) if style == "power_chord" else {}))
    if riff:
        return
    kicks = (0,) if quiet or end else (0, 1.5, 2.75)
    for t in kicks:
        play(None if band else "pick_bass", t, bass, 2.93 if len(kicks) == 1 else .89, 97, 1,
             **(dict(part="bass") if band else {}))
    _kit(play, kicks, band=band, quiet=quiet or end, crash=role == "chorus" and not i,
         fill=build and i == size-1)
    if name == "pick_solo":
        if quiet:
            return
        if role == "cadence" and size == 2 and i == 0:
            # In a four-bar return the quoted slide on string 2 rings for
            # .48 beat into B7. Answer off the beat after the hand shifts.
            _, pitch, gate = tune[0]
            tune = [(.75, pitch, gate-.75), *tune[1:]]
        if build or end:
            tune = [(t, shifted(p, 12), gate) for t, p, gate in tune]
        _fretted(play, None, tune, .94, lead=True, bend=role == "chorus" and i%2 == 0)
    elif name == "overdrive":
        _fretted(play, "electric_guitar", tune, .88, bend=role == "chorus")


def _funk(play, name, role, i, size, harmony, tune):
    bass, *chord = harmony
    quiet = role in ("break", "pickup")
    alternate = name == "backbeat"
    if bass in ("E2", "F2"):
        bass = shifted(bass, -12)
    pattern = ((0, "slap"), (.75, "pop"), (1.25, "ghost_note"), (1.5, "slap"),
               (2.25, "pop"), (2.75, "ghost_note"), (3.5, "pop"))
    for t, style in pattern[:3] if quiet else pattern:
        play("finger_bass", t, shifted(bass, 12) if style == "pop" else bass, .32 if not t else .18,
             101 if style == "slap" else 87, 1.08, articulation=style, release=.045)
    if not quiet:
        for t in ((.75, 1.75, 2.75, 3.75) if role == "bridge" else (1.25, 3)):
            for j, pitch in enumerate(chord):
                play("electric_guitar", t+j*.013, pitch, .15, 75, .35, .37, release=.04)
        _fretted(play, "electric_guitar", tune, .58)
    _kit(play, (0,) if quiet else (0, .75, 1.5, 2.25) if alternate else (0, 1.5, 2.25),
         alternate=alternate, fill=i == size-1 and (quiet or role == "bridge"))


def guitars(play, name, role, i, size, harmony, tune):
    if name.startswith("pick_") or name == "overdrive":
        return _rock(play, name, role, i, size, harmony, tune)
    if name in ("pocket", "backbeat"):
        return _funk(play, name, role, i, size, harmony, tune)
    bass, *chord = harmony
    quiet = role in ("bridge", "intro", "turn", "pickup")
    if name == "trail":
        for t in ((0,) if quiet else (0, 1.5, 2.75, 3.5)):
            up = t in (1.5, 3.5)
            for k, pitch in enumerate(chord[::-1] if up else [shifted(bass, 12), *chord]):
                play("acoustic_guitar", t+.018*k, pitch, 2.8 if quiet else .39 if up else 1.12,
                     73 if up else 84, .72, -.39)
        for t, pitch, gate in tune:
            play("strings", t, pitch, gate, 78 if quiet else 93, .88, .14)
        for t in (.5, 1.5, 2.5, 3.5):
            play("pizzicato" if quiet else "spiccato", t, chord[0], .37, 73, .58, .35)
        if not quiet:
            _kit(play, (0, 1.5, 2.75), crash=not i)
    elif name == "afterglow":
        for j, pitch in enumerate(chord):
            play("piano", .5*j, pitch, 3.3-.5*j, 58, .84, -.39+.16*j)
        _fretted(play, "electric_guitar", tune, .52 if quiet else .69)
    else:
        voice = "electric_guitar" if name == "electric" else "acoustic_guitar"
        for j, pitch in enumerate(chord[:2]):
            play(voice, .5*j+.04, pitch, 1.85-.5*j, 57, .77, -.31)
        _fretted(play, voice, tune, .87)
    play("finger_bass", 0, bass, 3.35 if quiet or name == "afterglow" else 1.76, 81, 1.03)
    if not quiet and name != "afterglow":
        play("pick_bass", 2, shifted(bass, 7), 1.57, 77, .88)
