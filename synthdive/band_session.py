"""Players shared by the four original pop and rock charts."""
import random

from .engine import number
from .forms import bar_writer, measures
from .frets import GUITAR
from .parts import key


def line(row):
    """Read one written bar. Counts are sixteenths, '-' leaves a breath."""
    _, pitches, counts = row
    step = 0
    for pitch, count in zip(pitches.split(), counts, strict=True):
        if pitch != "-":
            yield step/4, pitch, count/4
        step += count
    assert step == 16, row


def arrange(name, seed, bpm, plan):
    if name == "jpop":
        from .pop_forms import JPOP as chart, jpop as player
    elif name == "britpop":
        from .pop_forms import BRITPOP as chart, britpop as player
    elif name == "jrock":
        from .rock_forms import JROCK as chart, jrock as player
    else:
        from .rock_forms import BRITROCK as chart, britrock as player
    score = write_chart(name, seed, bpm, plan, chart, player)
    if name in ("jrock", "britrock"):
        from .rock_forms import perform_lead
        perform_lead(score, name)
    return score


def write_chart(name, seed, bpm, plan, chart, player):
    tempo = number({"bpm": bpm}, "bpm", 30, 300)
    parts = {"lead": dict(layers=[dict(voice="piano" if name == "jpop" else "electric_guitar")])}
    parts["guitars"] = dict(layers=[dict(voice="electric_guitar")])
    if name == "britpop":
        parts["answer"] = dict(layers=[dict(voice="piano")])
    if name == "britrock":
        parts["riff"] = dict(layers=[dict(voice="pick_bass")],
                             effects=dict(chain=[dict(type="overdrive", drive=.48, tone=.41, mix=.42)],
                                          highpass=36, reverb_send=.07))
    events = []
    rng = random.Random(seed)
    for start, section, i, size in measures(plan):
        if section == "pickup":
            rows = chart["turn"] if "turn" in chart else chart["pre"]
            row = rows[-size+i]
        elif section == "clip":
            # Write the actual refrain, including its pickup and final answer.
            row = chart["chorus"][i%8]
        else:
            rows = chart[section]
            # The second sentence of a shortened bridge/return has the cadence.
            tail = section in ("bridge", "middle") or (section == "return" and i >= size//2)
            row = rows[i-size] if tail else rows[i]
        player(bar_writer(events, rng, start), "chorus" if section == "clip" else section,
               i, size, row, tempo)
    return dict(kind="bgm", seed=seed, length=4*sum(size for _, size in plan),
                bpm=tempo, parts=parts, events=events, room=.13 if name.endswith("pop") else .08,
                reverb_seconds=1.32 if name.endswith("pop") else .86, soft_clip=.78)


def hit(play, piece, at, velocity, gain, duration=.37, pan=0):
    play("drums", at, None, duration, velocity, gain, pan, piece=piece)


def strum(play, notes, at, gate, velocity, gain, pan, *, up=False, muted=False):
    strings = notes[-3:][::-1] if up else notes
    for k, pitch in enumerate(strings):
        delay = k*(.013 if up else .018)
        play("acoustic_guitar", at+delay, pitch, gate-delay, velocity-2*k, gain, pan,
             muted=muted, release=.045 if muted else .16)


def guitar(play, tempo, at, pitch, gate, velocity, *, vibrato=0, approach=0, bend=0,
           moves=(), release_at=None, pan=.07, gain=.91):
    """One pick. Pitches name destinations, including bent notes and slides."""
    midi = key(pitch)
    origin = midi-approach-bend
    targets = [key(p) for _, p, _ in moves]
    # Keep a finger behind each slide and preserve the full reach of a run.
    lo, hi = min([origin, midi, *targets]), max([origin, midi, *targets])
    string = next(i for i, base in enumerate(GUITAR, 1) if lo-base >= 2 and hi-base <= 20)
    base = GUITAR[string-1]
    opts = dict(part="lead", string=string, fret=origin-base, articulation="picking", release=.11)
    if vibrato:
        opts["vibrato_cents"] = vibrato
    if bend:
        opts.update(articulation="bend", bend_semitones=bend)
        if vibrato:
            opts.update(vibrato_delay_ms=308, vibrato_hz=5.4 if bend == 1 else 5.83)
        if release_at is not None:
            opts["bend_release_at"] = release_at
    else:
        gestures = []
        if approach:
            gestures.append(dict(at=.075, technique="slide", fret=midi-base,
                                 slide_ms=min(96, round(190*60/tempo, 2))))
        for (beat, _, style), target in zip(moves, targets, strict=True):
            move = dict(at=beat, fret=target-base, technique=style)
            if style == "slide":
                ms = min(112, 160*60/tempo)
                move.update(at=round(beat-ms*tempo/60000, 5), slide_ms=round(ms, 2))
            gestures.append(move)
        if gestures:
            opts["moves"] = gestures
    play(None, at, None, gate, velocity, gain, pan, **opts)
