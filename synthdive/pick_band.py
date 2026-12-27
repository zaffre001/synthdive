"""Arrange the double-tracked Pick Riff for two guitars, picked bass and kit."""
import random

from .band import pick_riff
from .engine import number
from .tones import set_tone


def guitars(seed, bpm, bars):
    # Preserve the two performances from the original double-track demo.
    left = pick_riff(seed, bpm, bars)
    right = pick_riff(seed ^ 44, bpm, bars)
    rng = random.Random(seed ^ 418)
    for a, b in zip(left["events"], right["events"], strict=True):
        a.update(drive=.67, pan=-.82)
        b.update(drive=.51, pan=.82, gain=round(1.12*b.get("gain", 1.), 3))
        b["at"] = round(b["at"]+rng.uniform(.011, .025), 4)
        b["velocity"] += rng.choice([-6, -3, 0, 2])
        b["duration"] = round(b["duration"]*rng.uniform(.91, 1.08), 4)
        b["release"] = .095
        if "string" in b:
            # Keep the two hands independent in the single-string scheduler.
            del b["string"], b["fret"]
            b["pitch"] = "E2"
        if a["articulation"] == "power_chord":
            b["strum_ms"] = rng.randint(12, 21)
            b["include_octave"] = True
        if a["articulation"] == "ghost_note" and "pitch" not in b and rng.random() < .52:
            b["pitch"] = rng.choice(["E2", "B2"])
        bar, step = divmod(round(a["at"]*4), 16)
        # Mute the low pedal and selected passing notes. Leave the fifths open.
        damped = ((3, 6), (6, 7, 8, 11), (0, 3, 6), (11,),
                  (0, 3, 6), (6, 7, 11, 13, 14), (3, 6), ())[bar % 8]
        for event in (a, b):
            del event["voice"]
            event["part"] = "guitars"
            if event["articulation"] == "picking" and step in damped:
                event.update(articulation="palm_mute", release=.042,
                             drive=round(event["drive"]+.11, 2), velocity=event["velocity"]+9,
                             duration=min(.235, event["duration"]))
                # Catch the adjacent string briefly on the heavier E accents.
                if event["pitch"] == "E2" and (step in (0, 8) or step == 6 and bar % 8 >= 4):
                    yield dict(event, at=round(event["at"]+(.017 if event is a else .012), 4),
                               pitch="B2", gain=round(event.get("gain", 1)*.58, 3),
                               velocity=event["velocity"]-11, duration=.145)
            yield event


def rhythm_section(bar, rng):
    """Sixteenth-note positions. The snare sits just behind the bass and kick."""
    section = bar % 8
    turn = section % 4
    events = []

    def time(step, delay=0):
        swing = .012 if step % 2 else 0
        return round(bar*4+step/4+swing+delay+rng.uniform(.001, .009), 4)

    def bass(step, pitch, beats, velocity=94, **extra):
        event = dict(part="bass", at=time(step, .004), duration=beats, release=.065,
                     velocity=velocity+rng.randint(-3, 3), **extra)
        if pitch:
            event["pitch"] = pitch
        events.append(event)

    if turn in (0, 2):
        bass(0, "E1", .63, 105)
        bass(3, "E1", .16, 78)
        bass(4, "G1", .38)
        bass(6, "E1", .35, 91)
        if turn == 0:
            bass(8, "A1", .96, 103)
            bass(12, "A1", .13, 72, articulation="ghost_note")
            bass(13, "G1", .36, 96)
            bass(15, "D2" if section == 0 else "B1", .17, 80)
        else:
            # Carry C up to D in one gesture under the second chord.
            bass(8, None, 1.61, 102, string=3, fret=3,
                 moves=[dict(at=.61, technique="slide", fret=5, slide_ms=78)])
            bass(15, "E2", .17, 75)
    elif turn == 1:
        bass(0, "E1", .82, 105)
        bass(4, "B1", .37)
        bass(6, "A1", .17, 82)
        bass(7, "G1", .17, 78)
        bass(8, "E1", .56, 101)
        bass(11, "E1", .16, 78)
        if section == 1:
            bass(12, "G1", .86, 98)
        else:
            for i, pitch in enumerate(("G1", "A1", "Bb1", "B1")):
                bass(12+i, pitch, .18, (98, 83, 79, 97)[i])
    else:
        bass(0, "A1", 1.27, 103)
        bass(6, "E2", .2, 83)
        bass(8, "G1", .58, 100)
        if section == 3:
            bass(11, "B1", .17, 77)
            bass(12, "A1", .38)
            bass(14, "G1", .18, 88)
            bass(15, "F#1", .16, 81)
        else:
            bass(11, "F#1", .39, 91)
            bass(14, "B1", .32, 105)

    def hit(piece, step, velocity, gain, pan=0, delay=0):
        events.append(dict(part="kick" if piece == "kick" else "kit", piece=piece,
                           at=time(step, delay), velocity=velocity+rng.randint(-3, 3),
                           gain=gain, pan=pan))

    kicks = ((0, 3, 6, 8, 13), (0, 6, 8, 11), (0, 3, 6, 8, 11), (0, 6, 8, 14),
             (0, 3, 6, 8, 13, 15), (0, 6, 8, 11, 14), (0, 3, 6, 8, 11), (0, 6, 8, 11, 14))
    for step in kicks[section]:
        hit("kick", step, 111 if step in (0, 8) else 91 if step in (3, 15) else 103, 1.35)
    hit("snare", 4, 108, .99, -.035, .008)
    hit("snare", 12, 113 if turn == 3 else 106, 1.01, -.035, .01)
    ghosts = ((7,), (2, 10), (5, 15), (2,), (7, 10), (2, 9), (7, 14), (5,))
    for step in ghosts[section]:
        hit("snare_ghost", step, 60 if step % 2 else 53, 1.16, -.04, .004)
    # Move the right hand off the hat for crashes and the two tom fills.
    if section in (0, 4, 7):
        hit("ride", 0, 102, .48, .32)
    for step in range(0, 10 if turn == 3 else 16, 2):
        if step == 0 and section in (0, 4, 7):
            continue
        if step == 14 and turn in (1, 2):
            hit("open_hat", step, 81, .46, -.3)
        elif step in (6, 10) and section >= 4:
            hit("loose_hat", step, 81, .45, -.3)
        else:
            hit("closed_hat", step, 79 if step % 4 == 0 else 61, .36, -.3)
    if turn == 3:
        hit("high_tom", 10, 89, .97, -.2)
        hit("high_tom", 11, 76, .92, -.2)
        hit("low_tom", 13, 97, 1.03, .32)
        if section == 3:
            hit("low_tom", 15, 105, 1.05, .32)
        else:
            hit("crash", 14, 101, .44, -.38)
    return events


def pick_band(seed, bpm, bars):
    rng = random.Random(seed)
    events = list(guitars(seed, bpm, bars))
    for bar in range(bars):
        events.extend(rhythm_section(bar, rng))
    events.sort(key=lambda e: e["at"])
    parts = {
        "guitars": dict(layers=[dict(voice="electric_guitar")],
                        effects=dict(highpass=129, lowpass=7800, reverb_send=.8)),
        "bass": dict(layers=[dict(voice="pick_bass", gain=1.12)], effects=dict(reverb_send=.12)),
        "kick": dict(layers=[dict(voice="drums")], effects=dict(reverb_send=.22)),
        "kit": dict(layers=[dict(voice="drums")], effects=dict(reverb_send=1.35)),
    }
    return dict(kind="bgm", seed=seed, bpm=112 if bpm is None else bpm, length=4*bars,
                events=events, parts=parts, room=.135, reverb_seconds=.92)


def pick_solo(seed, bpm, bars):
    """A lead over Pick Band. The opening slide returns an octave higher in bar five."""
    score = pick_band(seed, bpm, bars)
    tempo = number(score, "bpm", 30, 300)
    rng = random.Random(seed ^ 923)
    score["parts"]["lead"] = dict(layers=[dict(voice="electric_guitar", gain=.93, release=.095)])

    def phrase(at, string, fret, beats, velocity, vibrato=0, *, bend=0, relax=None, moves=()):
        note = dict(part="lead", string=string, fret=fret, at=round(4*bar+at, 4),
                    duration=beats, velocity=velocity+rng.randint(-2, 2))
        if vibrato:
            note["vibrato_cents"] = vibrato
        if bend:
            note.update(articulation="bend", bend_semitones=bend)
            if relax is not None:
                note["bend_release_at"] = relax
        else:
            note["articulation"] = "picking"
            # Brush through lighter string crossings with less pick edge.
            if velocity < 97:
                note["attack"] = round(.002+(97-velocity)*.00038, 5)
        if moves:
            note["moves"] = list(moves)
        score["events"].append(note)

    def rake(at):
        # Brush two damped strings just before the accented bend.
        for pitch, advance, v in (("G3", .048, 48), ("B3", .025, 63)):
            score["events"].append(dict(part="lead", articulation="ghost_note", pitch=pitch,
                                        velocity=v, at=round(4*bar+at-advance, 4), duration=.038,
                                        gain=.39, release=.017))

    def slide(at, fret, ms, strength=1):
        # Keep the arrival in time even when the tempo is changed.
        return dict(at=at, fret=fret, technique="slide",
                    slide_ms=round(ms*112/tempo, 2), strength=strength)

    def hammer(at, fret):
        return dict(at=at, fret=fret, technique="hammer_on")

    def pull(at, fret):
        return dict(at=at, fret=fret, technique="pull_off")

    # Keep the left hand moving within a pick. Let neighbouring strings
    # overlap briefly, but clear them for the rakes and the drums' fills.
    for bar in range(bars):
        section = bar % 8
        if section == 0:
            phrase(.46, 3, 7, 1.05, 98, moves=[slide(.075, 9, 98), hammer(.747, 12)])
            phrase(1.49, 1, 7, .21, 86)
            rake(1.77)
            phrase(1.77, 1, 10, 1.405, 111, 51, bend=2)
            phrase(3.20, 1, 10, .56, 94, moves=[pull(.216, 7)])
            phrase(3.74, 2, 10, .49, 85, moves=[pull(.218, 8)])
        elif section == 1:
            phrase(.22, 3, 9, 1.02, 103, 41)
            phrase(1.47, 3, 9, .27, 72)
            phrase(1.73, 2, 8, .496, 89, moves=[slide(.09, 10, 71)])
            phrase(2.24, 2, 10, 1.464, 107, 48, bend=2)
            phrase(3.74, 2, 12, .74, 89, moves=[slide(.08, 15, 112)])
        elif section == 2:
            phrase(.46, 1, 12, .76, 103, moves=[hammer(.225, 15), pull(.453, 12)])
            phrase(1.21, 2, 15, .337, 90)
            phrase(1.57, 2, 12, 1.145, 99, 32, bend=1)
            phrase(2.74, 2, 15, 1.045, 105, moves=[slide(.701, 12, 75, .78)])
            length = .57 if bar == bars-1 else 1.56
            phrase(3.76, 3, 12, length, 98, 46, moves=[slide(.07, 14, 78)])
        elif section == 3:
            phrase(1.49, 3, 14, .52, 94, moves=[pull(.19, 12)])
            phrase(1.98, 4, 14, .27, 84)
            phrase(2.24, 3, 12, .64, 100, moves=[slide(.235, 7, 141, .25)])
        elif section == 4:
            phrase(.43, 2, 15, .80, 94, 23, moves=[slide(.085, 17, 102)])
            phrase(1.21, 1, 15, .45, 98, moves=[pull(.238, 12)])
            rake(1.73)
            phrase(1.73, 1, 15, 1.445, 113, 58, bend=2)
            phrase(3.20, 1, 15, .55, 99, moves=[pull(.20, 12)])
            phrase(3.72, 2, 15, .306, 86)
        elif section == 5:
            phrase(.015, 1, 12, .714, 99, 29)
            phrase(.72, 2, 15, .51, 96, moves=[pull(.20, 12)])
            phrase(1.20, 3, 14, .21, 82)
            phrase(1.39, 2, 12, .57, 95, moves=[hammer(.158, 15), pull(.34, 12)])
            phrase(1.93, 3, 15, .59, 84, moves=[pull(.165, 14), pull(.348, 12)])
            phrase(2.50, 4, 14, .74, 102, moves=[slide(.393, 9, 128, .22)])
        elif section == 6:
            phrase(.03, 3, 14, 1.0, 104, 43, bend=2)
            phrase(1.01, 2, 12, .79, 96, moves=[hammer(.235, 15), slide(.346, 17, 69)])
            phrase(1.78, 1, 15, 1.22, 110, moves=[pull(.912, 14)])
            phrase(2.98, 2, 15, .87, 100, 25, moves=[slide(.416, 17, 81)])
        else:
            phrase(.015, 1, 15, 2.31, 114, 60, bend=2, relax=1.38)
            phrase(2.35, 1, 12, .99, 94, moves=[hammer(.374, 14)])
            phrase(3.49, 2, 12, .48, 108, moves=[slide(.18, 5, 110, .18)])
    score["events"].sort(key=lambda e: e["at"])
    set_tone(score, ["singing_lead"])
    return score
