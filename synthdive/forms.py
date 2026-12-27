"""Section lengths in 4/4. Shorten a song by removing whole four-bar phrases."""

# Each number is the shortest cut that includes that phrase. Keep the first
# statement, contrast and return even in the 12-bar cut.
_FIRST = {"verse": (20, 40), "build": (16,), "drop": (12, 32)}
_SECOND = {
    "bridge": (12, 44), "rebuild": (24,), "return": (12, 28), "turn": (48,),
}
_ORCHESTRA = {
    "theme": (12, 20), "development": (28, 32), "middle": (12, 24), "reprise": (12, 16),
}
BAND = {
    "jazz": {"head": (12, 20), "variation": (28, 32), "bridge": (12, 24), "return": (12, 16)},
    "blues": {"head": (12,), "solo": (36,), "return": (24,)},
    "jpop": {
        "intro": (36,), "verse": (16, 28), "pre": (20,), "chorus": (12, 32),
        "bridge": (12, 40), "return": (12, 24),
    },
    "britpop": {
        "verse": (16, 32), "pre": (20,), "chorus": (12, 28), "middle": (12, 36),
        "return": (12, 24), "turn": (40,),
    },
    "jrock": {
        "intro": (32,), "verse": (16, 36), "pre": (20,), "chorus": (12, 28),
        "interlude": (64,), "verse2": (48,), "pre2": (52,), "chorus2": (56, 60),
        "break": (12,), "solo": (40,), "return": (12, 24), "turn": (44,),
    },
    "britrock": {
        "riff": (12,), "verse": (20, 32), "chorus": (12, 28), "break": (36,),
        "build": (16,), "return": (12, 24), "turn": (40,),
    },
}
_AIR = {
    "intro": (28,), "theme": (12, 20), "middle": (12, 24), "reprise": (12, 16), "turn": (32,),
}
_LYRIC = {
    "theme": (12, 20), "variation": (28, 32), "middle": (12, 24), "reprise": (12, 16),
}
_GROOVE = {
    "theme": (12, 20), "response": (28,), "break": (24,), "bridge": (12, 32), "reprise": (12, 16),
}
_DRIVE = {
    "riff": (12, 20), "chorus": (24, 32), "break": (28,), "build": (12,), "return": (12, 16),
}
_FUSION = {
    "head": (12, 20), "solo": (28, 32), "bridge": (12, 24), "return": (12, 16),
}
ARRANGEMENTS = {
    **dict.fromkeys(("drift", "waterlily", "afterglow"), _AIR),
    **dict.fromkeys(("nocturne", "grove", "piano_study", "legato", "electric"), _LYRIC),
    **dict.fromkeys(("raindrops", "boardwalk", "plaza", "lanterns", "pocket", "backbeat"), _GROOVE),
    **dict.fromkeys(("pursuit", "fm_drive", "overdrive", "pick_riff", "pick_band", "pick_solo"), _DRIVE),
    **dict.fromkeys(("nightbus", "blue_hour"), _FUSION),
    "trail": {"verse": (12, 20), "chorus": (28, 32), "bridge": (12, 24), "return": (12, 16)},
}
FORMS = {
    "edm": {"intro": (36,), **_FIRST, **_SECOND},
    "future_bass": {**_FIRST, "post": (36,), **_SECOND},
    **dict.fromkeys(("bastion", "chamber", "windswept", "clocktower"), _ORCHESTRA),
    **BAND,
    **ARRANGEMENTS,
}


def full_length(name):
    return max(max(phrases) for phrases in FORMS[name].values())


def sections(name, bars):
    """Ordered (section, length) pairs. A pickup absorbs odd bars before the song."""
    if name not in FORMS or bars < 12:
        return []
    unit = 12 if name == "blues" else 4
    plan = [("pickup", bars % unit)] if bars % unit else []
    for section, phrases in FORMS[name].items():
        length = unit * sum(bars >= minimum for minimum in phrases)
        if length:
            plan.append((section, length))
    return plan


def measures(plan):
    start = 0
    for section, length in plan:
        for i in range(length):
            yield 4 * (start + i), section, i, length
        start += length


def bar_writer(events, rng, start):
    """Write sampled instruments relative to one downbeat. Gates may cross it."""
    def play(voice, beat, pitch, duration, velocity, gain, pan=0, **options):
        note = dict(at=round(start+beat, 5), duration=duration,
                    velocity=velocity+rng.randint(-3, 3), gain=gain, pan=pan, **options)
        if voice is not None:
            note["voice"] = voice
        if pitch is not None:
            note["pitch"] = pitch
        events.append(note)
    return play
