"""Compose an editable piano loop from a rhythmic cell and a bass-led harmonic plan."""
import random

from .parts import key, name


# Bass first. The remaining notes are the inner voices, kept below the tune.
VOICINGS = {
    "Dm9": "D2 A2 F3 C4 E4", "Dm/C": "C2 A2 F3 A3 D4",
    "G/B": "B1 D3 G3 A3 D4", "Bbmaj7": "Bb1 F3 A3 D4 F4",
    "Em7b5": "E2 Bb2 G3 Bb3 D4", "A7b9": "A2 E3 G3 Bb3 C#4",
    "Gm9": "G2 D3 F3 A3 Bb3", "A7sus": "A2 E3 G3 B3 D4",
    "F6": "F2 C3 A3 C4 D4", "F/E": "E2 C3 F3 A3 C4",
    "Am7": "A2 E3 G3 C4 E4", "Ab6": "Ab2 Eb3 Ab3 C4 F4",
    "Bbm6": "Bb1 F3 G3 Bb3 Db4", "C13": "C2 Bb2 E3 A3 D4",
    "C/E": "E2 G2 C3 G3 D4", "Eb9": "Eb2 Bb2 G3 Db4 F4",
    "Cm9": "C2 G2 Eb3 Bb3 D4", "F/C": "C2 G2 F3 A3 D4",
    "Bb/C": "C2 G2 F3 Bb3 D4", "Eb/G": "G2 Bb2 Eb3 G3 D4",
    "F/A": "A2 C3 F3 A3 D4", "Dbmaj7": "Db2 Ab2 F3 C4 F4",
    "Emaj9": "E2 B2 G#3 D#4 F#4", "F#/E": "E2 C#3 F#3 A#3 C#4",
    "C#m7": "C#2 G#2 E3 B3 E4", "Amaj9": "A1 E3 G#3 B3 C#4",
    "Am6": "A1 E3 A3 C4 F#4", "B13": "B1 A2 D#3 F#3 G#3",
    "Gmaj7": "G2 D3 F#3 B3 D4", "D/A": "A2 D3 F#3 A3 D4",
    "F#m9": "F#2 C#3 A3 E4 G#4", "G#m7": "G#2 D#3 F#3 B3 D#4",
}

# Each row offers alternative two-bar spans (beats, chord) for a phrase function.
# The return points back to the opening, even when the requested length is odd.
PLANS = (
    {   # Descending minor line, then a suspended or altered dominant.
        "theme": (((4, "Dm9"), (4, "Dm/C")), ((6, "Dm9"), (2, "C/E"))),
        "reply": (((4, "G/B"), (4, "Bbmaj7")), ((3, "F6"), (3, "Em7b5"), (2, "A7sus"))),
        "bridge": (((6, "Bbmaj7"), (2, "Am7")), ((4, "Gm9"), (2, "C13"), (2, "F6"))),
        "return": (((4, "Em7b5"), (2, "A7sus"), (2, "A7b9")), ((6, "Gm9"), (2, "A7b9"))),
    },
    {   # Major with a chromatic descent or a borrowed minor subdominant.
        "theme": (((4, "F6"), (4, "F/E")), ((6, "F6"), (2, "Am7"))),
        "reply": (((4, "Dm9"), (4, "Bbmaj7")), ((3, "Am7"), (3, "Ab6"), (2, "Gm9"))),
        "bridge": (((4, "Gm9"), (4, "C/E")), ((6, "Bbmaj7"), (2, "Bbm6"))),
        "return": (((4, "Bbm6"), (4, "Eb9")), ((3, "Dm9"), (3, "Gm9"), (2, "C13"))),
    },
    {   # Changing upper structures over a pedal, then a moving bass.
        "theme": (((4, "Cm9"), (4, "F/C")), ((8, "Cm9"),)),
        "reply": (((3, "Bb/C"), (3, "F/C"), (2, "Cm9")), ((4, "Eb/G"), (4, "F/A"))),
        "bridge": (((4, "Ab6"), (4, "Bbmaj7")), ((3, "Eb/G"), (3, "F/A"), (2, "Gm9"))),
        "return": (((6, "Bb/C"), (2, "Dbmaj7")), ((4, "F/A"), (4, "Bb/C"))),
    },
    {   # Raised fourth above E, with a detour through G major.
        "theme": (((6, "Emaj9"), (2, "F#/E")), ((4, "Emaj9"), (4, "C#m7"))),
        "reply": (((3, "F#m9"), (3, "G#m7"), (2, "Amaj9")), ((3, "F#/E"), (3, "Emaj9"), (2, "D/A"))),
        "bridge": (((6, "Gmaj7"), (2, "D/A")), ((4, "C#m7"), (4, "Amaj9"))),
        "return": (((4, "Amaj9"), (4, "Am6")), ((6, "F#/E"), (2, "B13"))),
    },
)

# Separate the attack pattern from the pitch contour (semitones relative to
# the first note). The rhythm determines how much of the contour we hear.
RHYTHMS = ((0, 1.5, 1.75, 2.5), (.5, .75, 1.5, 3), (0, .75, 2.25, 2.75),
           (.75, 1, 2.5), (0, .5, 1, 2.75, 3.25), (.25, 1, 1.75, 2),
           (0, 2.25, 3), (1.25, 1.5, 2, 2.75, 3), (.5, 1.5, 2), (0, 1, 1.5, 2.25, 3))
CONTOURS = ((0, 7, 5, 3, 2), (0, -2, -3, 5, 3), (0, 2, 9, 7, 4), (0, -7, -5, -2, 0),
            (0, 0, 5, 4, 2), (0, -3, 2, -5, -3), (0, 5, -2, 0, 5), (0, 1, -4, -2, 3))
ANSWERS = (
    ((3.75, 5.5, 6), (2, -3, -5)),
    ((4.5, 5.25, 5.5, 6.75), (-3, -1, 0, 4)),
    ((4, 6.5), (5, 3)),
    ((4.25, 4.75, 5, 5.75, 6.5), (-5, -3, -2, 2, 0)),
    ((3.75, 4.5, 6.25, 7), (-2, -5, 0, -2)),
)


def _phrase(role, rhythm, contour, center, rng):
    """Place a related or contrasting gesture above the current harmony."""
    if role == "reply":
        # Invert the cell, or leave a rest where the listener expects its end.
        if rng.choice((True, False)):
            contour = tuple(-n for n in contour)
        else:
            rhythm = rhythm[:-1]
    elif role == "bridge":
        # Stretch the first leap or compress the cell and move the peak.
        rhythm = rng.choice(((0, 2.5, 3), (.5, 1, 1.25, 1.75), (1.5, 3)))
        contour = (0, abs(contour[1]) or 5, 3, 7)
    if role == "return":
        times, tail = rng.choice((((4, 6), (3, 0)), ((4.5, 5, 6.5), (-3, -2, 0))))
    else:
        times, tail = rng.choice(ANSWERS)
    contour = contour[:len(rhythm)]
    base = center - (max(contour) + min(contour)) // 2
    return [(at, base + step) for at, step in zip(rhythm + times, contour + tail)]


def _melody(targets, harmony, chords):
    """Find a continuous line near the targets instead of snapping notes independently.

    Keep a cheapest path to each possible last pitch. Long notes outline the
    harmony. Short non-chord tones should resolve by step.
    """
    for i, ((at, target), chord) in enumerate(zip(targets, chords)):
        notes = harmony[chord][2]
        tones = {p % 12 for p in notes}
        pickup = 0 < i < len(targets) - 1 and targets[i + 1][0] - at <= .5
        candidates = [p for p in range(max(64, max(notes) + 1), 88) if pickup or p % 12 in tones]
        if i == 0:
            opening = min(candidates, key=lambda p: abs(p - target))
            paths = {opening: (0, [opening])}
            previous_tones = tones
            continue
        desired = target - targets[i - 1][1]
        gap = at - targets[i - 1][0]
        next_paths = {}
        for pitch in candidates:
            passing = pitch % 12 not in tones
            cost = abs(pitch - target) + int(passing)
            if i == len(targets) - 1:
                # Prefer a step to the opening, even if it bends the contour.
                cost += 4 * abs(abs(opening - pitch) - 2)
            options = []
            for prev, (total, line) in paths.items():
                step = pitch - prev
                if passing and abs(step) not in (1, 2):
                    continue
                if prev % 12 not in previous_tones and (passing or abs(step) not in (1, 2)):
                    continue
                # Preserve tight figures more strictly than jumps after a pause.
                penalty = abs(step - desired) * (1.4 if gap < 1.75 else .45)
                penalty += 3 * max(0, abs(step) - 9)
                if step == 0 and desired:
                    penalty += 3
                options.append((total + cost + penalty, line))
            if options:
                best, path = min(options)
                next_paths[pitch] = (best, path + [pitch])
        paths = next_paths
        previous_tones = tones
    return min(paths.values())[1]


def _plan(rng, length):
    plan = rng.choice(PLANS)
    rhythm, contour = rng.choice(RHYTHMS), rng.choice(CONTOURS)
    middle = rng.choice((("reply", "bridge"), ("bridge", "reply"), ("bridge", "theme")))
    form = ("theme", *middle, "return")
    # The contrast can sink into the middle register or be the only high point.
    home, reply, bridge = rng.choice(((73, 70, 79), (77, 79, 70), (70, 75, 81), (74, 71, 75)))
    centers = {"theme": home, "reply": reply, "bridge": bridge, "return": home}
    harmony, targets = [], []
    for i, start in enumerate(range(0, length, 8)):
        role = form[i % len(form)]
        if start and start + 8 >= length:
            role = "return"
        changes = rng.choice(plan[role])
        short = start + 8 > length
        if short:
            # A lone bar starts at home. An odd final bar plays the turnaround.
            _, symbol = changes[-1] if start else changes[0]
            changes = ((4, symbol),)
        pos = start
        for beats, symbol in changes:
            notes = tuple(key(p) for p in VOICINGS[symbol].split())
            harmony.append((pos, beats, notes))
            pos += beats
        for t, pitch in _phrase(role, rhythm, contour, centers[role], rng):
            if not short or t < 3.5:
                targets.append((start + t, pitch))
    return harmony, targets


def sketch(seed, bpm, bars):
    rng = random.Random(seed)
    length = 4 * bars
    harmony, targets = _plan(rng, length)
    texture = rng.choice(("roll", "offbeat", "broken"))

    events = []

    def play(part, at, pitch, duration, velocity):
        events.append(dict(part=part, at=round(at, 4), pitch=name(pitch),
                           duration=round(duration, 4), velocity=velocity + rng.randint(-2, 2)))

    for at, beats, (bass, *inner) in harmony:
        play("bass", at, bass, beats * .86, 66)
        if texture == "broken":
            for j, note in enumerate(inner):
                delay = (0, .5, 1.5, 2.5)[j] * min(1, beats / 4)
                play("chords", at + delay, note, beats * .96 - delay, 56 + j * 2)
        else:
            for j, note in enumerate(inner):
                delay = (.5 if texture == "offbeat" else .03) + j * .018
                play("chords", at + delay, note, beats * .48 if texture == "offbeat" else beats * .85, 59 - j)
        if beats >= 6 or (texture == "offbeat" and beats == 4):
            for j, note in enumerate(inner[-2:]):
                play("chords", at + beats - 1.25 + j * .025, note, .7, 50)

    # A note a sixteenth before a change anticipates the new harmony.
    chords = []
    chord = 0
    for at, _ in targets:
        while chord + 1 < len(harmony) and harmony[chord + 1][0] <= at + .25:
            chord += 1
        chords.append(chord)
    line = _melody(targets, harmony, chords)
    for i, ((at, _), pitch, chord) in enumerate(zip(targets, line, chords)):
        end = targets[i + 1][0] if i + 1 < len(targets) else length
        # Release before a conflicting change, but let common tones ring across it.
        if chord + 1 < len(harmony):
            change, _, notes = harmony[chord + 1]
            if pitch % 12 not in {p % 12 for p in notes}:
                end = min(end, change)
        gap = end - at
        velocity = 72 if gap <= .25 else 87 if gap > 1 else 80
        play("melody", at, pitch, min(1.9, gap * .91), velocity + (pitch - 72) // 2)

    parts = {part: dict(layers=[dict(voice="piano", pan=pan, gain=gain)])
             for part, pan, gain in (("melody", .12, 1), ("chords", -.08, .6), ("bass", -.15, .78))}
    return dict(kind="bgm", length=length, bpm=96 if bpm is None else bpm, seed=seed,
                room=.19, parts=parts, events=sorted(events, key=lambda e: e["at"]))
