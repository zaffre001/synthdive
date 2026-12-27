"""Wordless toplines over the built-in Night Ferry rhythm section."""
import random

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


def dance(name, seed, bpm, bars):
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
    for bar in range(bars):
        root, chord, hook = (FUTURE if future else EDM)[bar%4]
        start = bar*4
        lift = bar%4 == 3
        drop = bar%8 >= 4

        def hit(t, patch, gain, **kw):
            events.append(dict(at=round(start+t, 4), voice="sampler", sample="house."+patch,
                               gain=gain, velocity=rng.randint(87, 93), **kw))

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
        if lift:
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
            if drop and lift and t > 1:
                continue
            cut = "da" if future and style == "ah" else CUTS[style]
            chop = dict(at=start+t, part="chops", pitch=pitch, duration=gate, articulation=cut,
                        velocity=rng.randint(91, 98), pan=-.09 if i%2 else .09, gain=1.3 if cut == "ah" else 1.85)
            if future and not lift and i == len(hook)-2:
                chop.update(part="reply", articulation=style, formant_shift=2, end_pitch=hook[-1][2], gain=1.05)
            elif drop and t >= 2.25:
                chop.update(part="reply", articulation=style, formant_shift=-2, gain=1.05)
            events.append(chop)
    return dict(kind="bgm", seed=seed, bpm=tempo if bpm is None else bpm, length=bars*4, parts=parts,
                events=events, room=.125, reverb_seconds=1.78, soft_clip=1.43)
