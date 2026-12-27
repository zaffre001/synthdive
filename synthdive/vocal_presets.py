"""Wordless toplines over the built-in Night Ferry rhythm section."""
import random

from .forms import measures
from .parts import shifted
from .vocals import ARTICULATIONS, BANK

DEMOS = (*BANK.styles, *ARTICULATIONS)
LOOPS = ("edm", "future_bass")
CUTS = {"ya": "da", "eh": "eh", "ah": "ah", "hey": "air", "oh": "eh", "woah": "da", "ee": "air", "oo": "air"}

# Beat, gate, pitch, syllable. Short repeated cuts answer longer vowel changes.
EDM = (
    ("F#1", "A3 C#4 E4", ((.25, .43, "F#4", "ya"), (.75, .22, "E4", "eh"), (1.5, .17, "F#4", "ah"),
                          (1.75, .17, "F#4", "ah"), (2.5, .6, "C#5", "hey"), (3.25, .38, "A4", "oh"))),
    ("D1", "A3 D4 F#4", ((.25, .64, "A4", "woah"), (1, .23, "F#4", "ah"), (1.5, .36, "E4", "ee"),
                         (2.25, .87, "D4", "ya"))),
    ("A1", "A3 C#4 E4", ((.25, .43, "E4", "ya"), (.75, .22, "C#4", "eh"), (1.5, .17, "E4", "ah"),
                         (1.75, .17, "E4", "ah"), (2.5, .6, "B4", "hey"), (3.25, .38, "A4", "oh"))),
    ("E1", "G#3 B3 E4", ((.25, .4, "G#4", "oh"), (.75, .21, "B4", "oo"), (1.25, .72, "E4", "woah"),
                         (3.5, .18, "C#4", "ah"), (3.75, .17, "E4", "eh"))),
)
FUTURE = (
    ("Eb1", "G3 Bb3 D4 F4", ((.5, .67, "Bb4", "hey"), (1.25, .18, "G4", "eh"), (1.5, .18, "G4", "eh"),
                             (2.25, .42, "F4", "oo"), (2.75, .97, "G4", "ya"))),
    ("F1", "A3 C4 D4 F4", ((.25, .41, "C5", "ah"), (.75, .82, "A4", "woah"), (2.5, .35, "F4", "oh"),
                           (3, .17, "F4", "oh"), (3.25, .42, "D4", "ee"))),
    ("D1", "A3 C4 D4 F4", ((.5, .67, "A4", "hey"), (1.25, .18, "F4", "eh"), (1.5, .18, "F4", "eh"),
                           (2.25, .42, "D4", "oo"), (2.75, .63, "C5", "ya"), (3.5, .33, "A4", "oh"))),
    ("G1", "G3 Bb3 D4 A4", ((.25, .68, "Bb4", "ah"), (1, .43, "A4", "oh"), (1.5, 1.2, "G4", "woah"))),
)


def audition(name, seed):
    events = []
    rng = random.Random(seed)
    if name in ("vocal_chop", "synth_vocal_chop"):
        for bar, (_, _, hook) in enumerate(EDM):
            for at, gate, pitch, style in hook:
                options = (dict(articulation=CUTS[style]) if name == "vocal_chop" else
                           dict(articulation=style, formant_shift=2 if bar < 2 else -2))
                events.append(dict(voice=name, at=bar*2+at/2, duration=gate/2, pitch=pitch,
                                   velocity=rng.randint(90, 98), **options))
        return dict(kind="sfx", seed=seed, length=8.15, events=events)
    for i, pitch in enumerate(("G2", "Bb3", "D4", "F4", "G4")):
        style = "mixed" if name == "choir" else ARTICULATIONS[name][i]
        events.append(dict(voice=name, at=round(.05+i*.42, 2), pitch=pitch,
                           duration=round(2.6-i*.42, 2), articulation=style, velocity=rng.randint(77, 83)))
    for i, (_, chord, _) in enumerate(FUTURE):
        for pitch in chord.split():
            events.append(dict(voice=name, at=round(3.1+1.2*i, 2), pitch=pitch, duration=1.15,
                               articulation="mixed" if name == "choir" else ("oo", "oh", "eh", "ah")[i]))
    return dict(kind="sfx", seed=seed, length=8.85, events=events, room=.19, reverb_seconds=1.9)


# The drop quotes the old four bars. Answer it on a different bass line,
# first ending open, then landing on the minor tonic in the last chorus.
EDM_ANSWER = (
    ("D1", "A3 D4 F#4", ((.25, .43, "F#4", "ya"), (.75, .22, "E4", "eh"), (1.5, .38, "F#4", "ah"),
                        (2, .45, "A4", "hey"), (2.75, .85, "D5", "oh"))),
    ("A1", "A3 C#4 E4", ((0, .95, "C#5", "ya"), (1.5, .4, "B4", "oh"), (2, 1.4, "A4", "woah"))),
    ("B1", "A3 D4 F#4", ((.5, .36, "B4", "eh"), (1.25, .39, "A4", "oh"), (2, .2, "F#4", "ah"),
                        (2.25, .2, "F#4", "ah"), (3.5, .45, "D4", "oo"))),
    ("E1", "G#3 B3 E4", ((0, .8, "A4", "ya"), (.85, 1.2, "G#4", "oh"), (2.5, .85, "E4", "woah"))),
)
FUTURE_ANSWER = (
    ("C2", "G3 Bb3 D4 Eb4", ((.5, .67, "Bb4", "hey"), (1.25, .18, "G4", "eh"), (1.5, .18, "G4", "eh"),
                            (2.25, .4, "C5", "ya"), (2.75, .82, "D5", "oh"))),
    ("Bb1", "F3 A3 D4 F4", ((0, 1.24, "F5", "ya"), (1.5, .45, "D5", "oh"), (2.75, .84, "C5", "ee"))),
    ("Eb1", "G3 Bb3 D4 G4", ((0, .68, "Bb4", "ah"), (.75, .45, "G4", "eh"), (1.5, .4, "F4", "oh"),
                             (2.25, .62, "G4", "ya"), (3.25, .5, "Bb4", "hey"))),
    ("F1", "A3 C4 F4 A4", ((0, .65, "G4", "ya"), (.75, 1.48, "F4", "oh"), (2.75, .35, "C4", "ee"))),
)
EDM_END = (
    ("C#2", "G#3 B3 E#4", ((.5, .4, "G#4", "ya"), (1.5, .4, "B4", "eh"), (2.5, .65, "E#4", "oh"))),
    ("F#1", "A3 C#4 F#4", ((0, 1.1, "F#4", "ya"), (1.5, 1.75, "F#5", "oh"))),
)
FUTURE_END = (
    ("D2", "F#3 A3 C4", ((.5, .4, "A4", "ya"), (1.5, .45, "C5", "eh"), (2.5, .65, "F#4", "oh"))),
    ("G1", "G3 Bb3 D4", ((0, 1.1, "G4", "ya"), (1.5, 1.75, "G5", "oh"))),
)

# Bass, close voicing, piano line. Bm7–E7–A and Cm7–F7–Bb open up
# the relative major in the bridge, away from the drop's four chords.
EDM_VERSE = (
    ("A1", "A3 C#4 E4", "C#5 B4 A4 E4"), ("G#1", "G#3 B3 E4", "B4 G#4 E4"),
    ("F#1", "A3 C#4 E4", "A4 G#4 F#4 C#4"), ("D1", "A3 D4 F#4", "E4 F#4 A4"),
    ("B1", "A3 D4 F#4", "D5 C#5 B4 F#4"), ("C#2", "G#3 B3 E4", "G#4 B4 C#5"),
    ("D1", "A3 C#4 F#4", "A4 B4 C#5 D5"), ("E1", "G#3 B3 E4", "B4 G#4 E4"),
)
FUTURE_VERSE = (
    ("G1", "F3 Bb3 D4", "D5 C5 Bb4 F4"), ("D2", "F3 A3 C4", "A4 F4 D4"),
    ("Eb1", "G3 Bb3 D4", "G4 A4 Bb4 D5"), ("F1", "F3 A3 C4", "C5 A4 F4"),
    ("Bb1", "F3 A3 D4", "F5 Eb5 D5 A4"), ("C2", "G3 Bb3 Eb4", "G4 Bb4 C5"),
    ("G1", "G3 Bb3 D4", "D5 C5 Bb4 G4"), ("D2", "F#3 A3 C4", "A4 F#4 D4"),
)
EDM_BRIDGE = (
    ("B1", "A3 D4 F#4", "F#4 B4 A4"), ("E1", "G#3 D4 E4", "G#4 E4"),
    ("A1", "A3 C#4 E4", "C#4 E4 A4"), ("F#1", "A3 C#4 E4", "G#4 F#4"),
    ("D1", "A3 C#4 F#4", "A4 D5 C#5"), ("A1", "A3 C#4 E4", "B4 A4"),
    ("B1", "A3 D4 F#4", "F#4 D4 B4"), ("C#2", "G#3 B3 E#4", "G#4 E#4"),
)
FUTURE_BRIDGE = (
    ("C2", "Bb3 Eb4 G4", "G4 C5 Bb4"), ("F1", "A3 Eb4 F4", "A4 F4"),
    ("Bb1", "A3 D4 F4", "D4 F4 Bb4"), ("G1", "Bb3 D4 G4", "A4 G4"),
    ("Eb1", "Bb3 D4 G4", "G4 Bb4 D5"), ("D2", "A3 C4 F4", "C5 A4"),
    ("C2", "G3 Bb3 Eb4", "Eb4 G4 C5"), ("D2", "F#3 A3 C4", "A4 F#4"),
)


def _quiet(events, hit, start, section, bar, size, future):
    verse = section == "verse"
    bridge = section == "bridge"
    if verse:
        bass, chord, line = (FUTURE_VERSE if future else EDM_VERSE)[bar]
    elif bridge or section == "turn":
        bass, chord, line = (FUTURE_BRIDGE if future else EDM_BRIDGE)[bar if bridge else bar+4]
    else:
        bass, chord, hook = (FUTURE if future else EDM)[bar]
        line = ""
        # A distant fragment of the hook, without its response.
        for t, gate, pitch, style in hook[:2 if bar % 2 == 0 else 1]:
            events.append(dict(at=start+t, part="chops", articulation=CUTS[style],
                               duration=gate, pitch=pitch, gain=1.18))

    def keys(at, pitch, duration, gain):
        events.append(dict(at=start+at, voice="piano", pitch=pitch, duration=duration,
                           release=.53, velocity=82, gain=gain, pan=-.14))

    keys(0, shifted(bass, 12), 3.45, 1.1)
    for i, pitch in enumerate(chord.split()):
        keys(i*.5 if bridge else i*.04, pitch, 2.6-i*.45, .76)
        if not verse or bar >= 4:
            events.append(dict(at=start, part="voices", pitch=pitch, duration=3.8,
                               gain=.45 if bridge else .28, pan=(i-1)*.35))
    if not bar:
        hit(0, "foam", .16, duration=7.5, mode="stretch")
    if verse:
        for t in ((0, 1.5) if future else (0, 2) if bar < 4 else range(4)):
            hit(t, "deck", .68)
        for t in ((2,) if future else (1, 3)):
            hit(t, "block", .32, pan=.18)
        if bar >= 4:
            for i in range(4):
                hit(i+.5, "sand", .24, pan=-.25)
            hit(.5, "rubber", .48, pitch=bass, duration=1.4, release=.07)
    elif section == "post" or (section == "intro" and bar >= 2):
        hit(0, "deck", .58)
        hit(2, "hands", .32)
    elif section == "turn":
        keys(.5, line.split()[0], 1.25, 1.18)
        keys(2.5, line.split()[-1], 1.36, 1.09)
        if bar < 3:
            hit(.5, "open", .2)
            hit(2.5, "tick", .18)
    if bridge:
        # Tie the last note of bar one across the dominant. Resolve the
        # suspended fourth a beat late, without re-attacking on the barline.
        rhythm = ((0, 1.45), (1.5, .84), (2.5, 2.5 if bar == 0 else 1.4)) if not bar%2 else (
            (1 if bar == 1 else 0, 1.35), (2.5, 1.28))
        for (t, gate), pitch in zip(rhythm, line.split(), strict=True):
            events.append(dict(at=start+t, part="reply", articulation="oo" if t == 0 else "oh",
                               pitch=pitch, duration=gate, gain=.96, release=.12))
            keys(t, pitch, gate, .93)
    elif verse:
        rhythm = ((.5, .62), (1.25, .23), (1.5, 1.1), (3.25, .55)) if not bar%2 else (
            (0, 1.14), (1.5, .48), (2.25, 1.32))
        for (t, gate), pitch in zip(rhythm, line.split(), strict=True):
            keys(t, pitch, gate, 1.32)
            if bar%2 or bar >= 4:
                hit(t, "chirp", .21, pitch=pitch, duration=gate, release=.13, pan=.2)
    elif bar == size-1:
        hit(2, "suck", .18, duration=1.9, mode="stretch")


def _build(events, hit, start, bar, future, second):
    # A rising bass under a repeated vocal, then a full beat of air.
    if future:
        bass, chord, top = FUTURE_VERSE[(5, 1, 2, 3)[bar]]
    else:
        bass, chord, top = EDM_VERSE[bar+4]
    if bar >= 2:
        bass = shifted(bass, 12)
    if not bar:
        hit(0, "spray", .24, duration=15, mode="stretch")
    for pitch in chord.split():
        events.append(dict(at=start, part="voices", pitch=pitch, duration=2.8 if bar == 3 else 3.7,
                           gain=.5, release=.13))
    for i in range(3 if bar == 3 else 4):
        if bar < 2:
            hit(i, "deck", .6)
        hit(i+.5, "rubber", .47, pitch=bass, duration=.34, release=.04)
    # Three vocal accents against two quarter beats in the second build.
    times = (0, 2/3, 4/3, 2, 8/3, 10/3) if second else (.5, 1.5, 2.5, 3.5)
    for i, t in enumerate(times):
        if bar == 3 and t >= 3:
            break
        events.append(dict(at=round(start+t, 5), part="chops", articulation="da", gain=1.36,
                           pitch=top.split()[i%2], duration=.29 if second else .44))
    rate = (1, 2, 2, 4)[bar]
    for i in range((3 if bar == 3 else 4)*rate):
        hit(i/rate, "snare", .18+.021*(4*bar+i/rate), duration=.23, transpose=bar*2, release=.043)


def dance(name, seed, bpm, bars, plan=None):
    future = name == "future_bass"
    tempo = 150 if future else 128
    rng = random.Random(seed)
    parts = {
        "chops": dict(layers=[dict(voice="vocal_chop")],
                      effects=dict(highpass=170, reverb_send=1.65, chain=[
                          dict(type="chorus", depth=.32, mix=.18),
                          dict(type="delay", mode="ping_pong", time=.75, feedback=.34, mix=.21)])),
        "reply": dict(layers=[dict(voice="synth_vocal_chop", breath=.54 if future else .22)],
                      effects=dict(delay=.5, delay_feedback=.25, delay_mix=.24, reverb_send=1.8)),
        "voices": dict(layers=[dict(voice="choir"), dict(voice="synth_choir", articulation="oh", gain=.36)],
                       effects=dict(reverb_send=2.1)),
        "low": dict(layers=[dict(voice="sampler", sample="house.rubber", gain=.61),
                            dict(voice="sampler", sample="house.growl", gain=.47 if future else .59)],
                    effects=dict(reverb_send=.04)),
    }
    events = []
    for start, section, bar, size in measures(plan or [("clip", bars)]):
        def hit(t, patch, gain, **kw):
            events.append(dict(at=round(start+t, 4), voice="sampler", sample="house."+patch,
                               gain=gain, velocity=rng.randint(87, 93), **kw))

        if section in ("build", "rebuild"):
            _build(events, hit, start, bar, future, section == "rebuild")
            continue
        if section not in ("clip", "drop", "return"):
            _quiet(events, hit, start, section, bar, size, future)
            continue
        final = section == "return"
        root, chord, hook = (FUTURE if future else EDM)[bar%4]
        if plan and bar >= 4:
            root, chord, hook = (FUTURE_ANSWER if future else EDM_ANSWER)[bar-4]
        if final and bar >= size-2:
            root, chord, hook = (FUTURE_END if future else EDM_END)[bar-size]
        lift = bar%4 == 3
        drop = bar%8 >= 4 or final
        if plan and not bar:
            hit(0, "foam", .23, duration=8, mode="stretch")
            hit(0, "rubber", .56, pitch=root, duration=.18, release=.03)
            hit(0, "chirp", .35, pitch=hook[0][2], duration=.24, release=.08)

        # Straight quarters for the club beat, syncopated kicks and a half-time snare for future bass.
        kicks = (0, 1.5, 3.25) if bar%2 == 0 else (0, .75, 2.75)
        if not future:
            kicks = range(4)
        for beat in kicks:
            hit(beat, "anchor", .91)
        for beat in (2,) if future else (1, 3):
            hit(beat, "hands", .68)
            hit(beat+.015, "snare", .56 if future else .23, transpose=-2 if future else 2)
        for i in range(4):
            hit(i+.5, "open" if not future or i%2 else "tick", .21, pan=.24)
            hit(i+.265, "tick", .12, pan=-.31)
            if drop or i%2:
                hit(i+.77, "sand", .16, pan=-.17)
        if lift and not (plan and bar == size-1):
            for i in range(4):
                hit(3.5+i*.125, "tick", .13+.03*i, transpose=3*i, pan=.4-i*.24)
        if bar%4 == 0:
            hit(0, "splash", .29)

        # Leave a hole on the kick, then swell the saw stack into the gaps.
        if future:
            pulses = ((.19, .43), (.96, .85), (2.19, .43), (2.96, .86)) if bar%2 else (
                (.2, 1.13), (1.69, .27), (2.2, .81), (3.44, .45))
        else:
            pulses = ((.46, .4), (1.46, .4), (2.46, .4), (3.46, .4))
        for t, gate in pulses:
            if lift and t > 3:
                continue
            events.append(dict(at=round(start+t, 4), part="low", pitch=root, duration=gate, release=.036))
            if not lift:
                for pitch in chord.split():
                    hit(t, "horizon", (.22 if future else .119)*(.62 if not drop else 1),
                        pitch=pitch, duration=gate, attack=.085 if future else .02, release=.063)
        if drop and not lift:
            for i, pitch in enumerate(chord.split()[::-1]):
                hit(2.5+i*.25, "chirp", .16, pitch=pitch, transpose=12, pan=(-1)**i*.56)

        for i, pitch in enumerate(chord.split()):
            events.append(dict(at=start, part="voices", pitch=pitch, gain=.64 if lift else .32,
                               pan=round(-.45+.3*i, 2), duration=3.67, release=.36))
        for i, (t, gate, pitch, style) in enumerate(hook):
            if drop and lift and t > 1 and not plan:
                continue
            cut = "da" if future and style == "ah" else CUTS[style]
            chop = dict(at=start+t, part="chops", pitch=pitch, duration=gate, articulation=cut,
                        velocity=rng.randint(91, 98), pan=-.09 if i%2 else .09, gain=1.3 if cut == "ah" else 1.85)
            if future and not lift and i == len(hook)-2:
                chop.update(part="reply", articulation=style, formant_shift=2, end_pitch=hook[-1][2], gain=1.05)
            elif final and lift and t == 1.5:
                chop.update(part="reply", articulation="oh", gain=1.07)
            elif drop and t >= 2.25:
                chop.update(part="reply", articulation=style, formant_shift=-2, gain=1.05)
            events.append(chop)
    return dict(kind="bgm", seed=seed, bpm=tempo if bpm is None else bpm, length=bars*4, parts=parts,
                events=events, room=.125, reverb_seconds=1.78, soft_clip=1.43)
