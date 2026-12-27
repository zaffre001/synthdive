"""Wordless, separately playable choir sections assembled from VocalSet vowels."""
import random

from .multisample import SampleLibrary

SECTIONS = ("choir_bass", "choir_tenor", "choir_alto", "choir_soprano")
PITCHES = ("D3", "A3", "F4", "A4")
VOWELS = ("wa", "o", "a", "u")
BANK = SampleLibrary("choir", dict.fromkeys(SECTIONS, ("a", "o", "u", "wa")),
                     {"choir_breath": ("inhale",)}, {**dict.fromkeys(SECTIONS, .46), "choir_breath": 0})
TONES = ("pp", "messa", "forte")
TONE_VOICES = tuple(f"{voice}_{tone}" for tone in TONES for voice in SECTIONS)
TONE_BANK = SampleLibrary("choir_tones", dict.fromkeys(TONE_VOICES, ("a", "o", "u", "wa")),
                          {}, dict.fromkeys(TONE_VOICES, .46))
DEMOS = ("choir_satb", "choir_vowels", *SECTIONS, *("choir_"+tone for tone in TONES),
         *TONE_VOICES)


def audition(name, seed):
    """Compare vowels on the same note, one section at a time or as a chord."""
    for tone in TONES:
        if name.endswith("_"+tone):
            base = name.removesuffix("_"+tone)
            demo = audition("choir_satb" if base == "choir" else base, seed)
            for event in demo["events"]:
                event["voice"] += "_"+tone
            return demo
    rng = random.Random(seed)
    events = []
    together = name == "choir_satb"
    for index, (voice, pitch) in enumerate(zip(SECTIONS, PITCHES)):
        if name in SECTIONS and name != voice:
            continue
        for i, vowel in enumerate(VOWELS):
            start = index*5 if name == "choir_vowels" else 0
            at = start+.04+i*(2.25 if together else 1.25)
            events.append(dict(voice=voice, pitch=pitch, at=round(at, 3), articulation=vowel,
                               duration=1.63 if together else .84, velocity=93+rng.randint(-3, 3),
                               pan=(.15, -.24, .31, -.33)[index] if together else 0,
                               gain=(1.16, .86, .8, .74)[index] if together else 1))
    length = {"choir_satb": 10.8, "choir_vowels": 20}.get(name, 5)
    return dict(kind="sfx", length=length, seed=seed, room=.23 if together else .10,
                reverb_seconds=2.35 if together else .8, events=events)
