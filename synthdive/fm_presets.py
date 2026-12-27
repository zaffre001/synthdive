"""TX81Z auditions and a bass comparison with FreePats' Dexed recording."""
import random

from .fm import EA1, UNPITCHED

BASSES = ("tx81z_bass", "lately_bass_dexed")
DEMOS = (*BASSES, "fm_basses", *EA1, *UNPITCHED)


def bass_line(events, instrument, start, beat, rng):
    """Repeat the same pitches, articulation lengths and accents on each bass."""
    target = {"part": instrument} if instrument == "tx81z_bass" else {"voice": instrument}
    riff = ((0, "E1", .69), (.77, "E2", .18), (1.25, "B1", .37), (1.84, "D2", .19),
            (2.25, "E2", .52), (3.02, "G2", .22), (3.5, "B1", .35),
            (4, "A1", .46), (4.75, "A2", .2), (5.25, "C2", .37), (5.75, "D2", .2),
            (6, "E2", .77), (7, "D2", .22), (7.5, "F#1", .32))
    for at, pitch, gate in riff:
        velocity = 102 if at in (0, 2.25, 4, 6) else 79 if gate < .3 else 92
        events.append(dict(target, at=round(start+at*beat, 5), pitch=pitch, duration=round(gate*beat, 5),
                           velocity=velocity+rng.randint(-3, 3)))


def audition(name, seed):
    events = []
    rng = random.Random(seed)
    t = .08
    if name in BASSES or name == "fm_basses":
        for instrument in BASSES if name == "fm_basses" else (name,):
            bass_line(events, instrument, t, .5, random.Random(seed))
            t += 4.5
    elif name in EA1:
        for pitch in "C2 E2 G2 B2 D3 C3 C3 G3 C4 E4 G4 C5".split():
            events.append(dict(voice=name, pitch=pitch, at=round(t, 3), duration=.47,
                               velocity=91+rng.randint(-6, 6)))
            t += .39
        t += .56
    else:
        for style in UNPITCHED[name]:
            length = {"tx81z_drums": .41, "tx81z_percussion": .83, "tx81z_fx": 2.95}[name]
            if style in ("gong_1", "gong_2", "tube_bells", "malibunite", "gurgle"):
                length = 3.85
            events.append(dict(voice=name, articulation=style, at=round(t, 3), duration=length,
                               release=.35, velocity=90+rng.randint(-4, 4)))
            t += length+.19
    return dict(kind="sfx", seed=seed, length=round(t+.49, 3), events=events)


def fm_drive(seed, bpm, bars):
    """A two-bar groove. Alternate the hardware layer and Dexed every two bars."""
    rng = random.Random(seed)
    events = []
    for bar in range(bars):
        start = bar*4
        if bar%2 == 0:
            line = []
            bass_line(line, BASSES[bar//2%2], start, 1, random.Random(seed))
            events.extend(e for e in line if e["at"] < bars*4)

        def hit(beat, style, velocity, gain, pan=0, voice="tx81z_drums"):
            events.append(dict(at=start+beat, voice=voice, articulation=style,
                               gain=gain, pan=pan, velocity=velocity+rng.randint(-3, 3)))

        for beat in (0, 1.75, 2.5) if bar%2 else (0, 1.5, 2.25, 3.5):
            hit(beat, "kick_compressed", 108, 1.18)
        for beat in (1, 3):
            hit(beat, "snare_1_low", 88, .68, -.09)
            hit(beat+.02, "extra_snare_1_short", 72, .48, .09)
        for i in range(8):
            hit(i*.5, "hat_high" if i%2 else "hat_low", 77 if i%2 else 56, .34, .3)
        if bar%2:
            for i, style in enumerate(("tom_2_high", "tom_2_med", "tom_2_low")):
                hit(3.25+i*.25, style, 75+i*4, .55, .3-i*.3)
        else:
            hit(2.75, "wood_block", 76, .42, -.35, "tx81z_percussion")
        chord = ("G3 B3 D4 F#4" if not bar%2 else "G3 C4 E4 B4").split()
        for beat in (.5, 1.75, 2.84):
            for i, pitch in enumerate(chord):
                events.append(dict(voice="tx81z_dirty_grand", pitch=pitch, at=round(start+beat+i*.008, 4),
                                   duration=.26 if beat < 2 else .46, release=.3, gain=.38,
                                   velocity=76+rng.randint(-3, 3), pan=-.49+i*.32))
    return dict(kind="bgm", bpm=120 if bpm is None else bpm, length=bars*4, events=events,
                seed=seed, room=.065, reverb_seconds=.72, soft_clip=.74)
