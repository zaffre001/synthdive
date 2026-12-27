"""Combine the original performances with newly scored instrumental phrases."""
import random

from .forms import bar_writer, measures
from .parts import shifted
from .songbook import SONGS, VOICINGS

# A held suspension crosses the penultimate barline without a new attack.
# Offbeat attacks in the buildup anticipate the next main downbeat.
def melody(line, role, i, size):
    if role in ("bridge", "build", "turn", "pickup") and i == size-1:
        rhythm = ((1 if size > 1 else 0, 1.46), (2.5, 1))
    elif role in ("bridge", "build", "turn", "pickup") and i == size-2:
        rhythm = ((.5, .85), (1.5, .86), (2.5, 2.5))
    elif role == "cadence" and i == size-1:
        rhythm = ((0, 2.12), (2.5, .49), (3, .75))
    elif role == "build":
        rhythm = ((.5, .67), (1.5, .7), (2.5, .71), (3.5, .43))[:len(line)]
    else:
        rhythm = {
            2: ((0, 2.32), (2.5, 1.34)),
            3: ((0, .72), (.75, 1.12), (2, 1.67)) if i%2 else ((0, 1.43), (1.5, .46), (2, 1.82)),
            4: ((0, 1.34), (1.5, .46), (2, .67), (2.75, 1.16)) if not i%2 else (
                (.5, .65), (1.25, .2), (1.5, 1.25), (3, .83)),
            5: ((0, .7), (.75, .44), (1.25, .2), (1.5, .93), (2.5, 1.4)),
        }[len(line)]
    return [(t, p, gate) for p, (t, gate) in zip(line, rhythm, strict=True)]


def _sentence(name, section, i, size):
    """Return None for a quote, otherwise the phrase and its local bar."""
    answer, contrast, bridge, end = SONGS[name]
    if section in ("theme", "riff", "head", "verse"):
        if i < 4 or answer is None:
            return None
        return "answer", answer, i-4
    if section in ("reprise", "return"):
        half = size//2
        if i < half:
            return None
        return "cadence", end[-half:], i-half
    if section in ("middle", "bridge", "build", "turn", "pickup"):
        role = "bridge" if section == "middle" else section
        return role, bridge[-size:], i
    if section == "break":
        return section, (contrast[4:] if name in GROOVE else bridge[:4]), i
    if section == "intro":
        return section, end[-1:]+end[:3], i
    return section, contrast[:size], i


GROOVE = ("raindrops", "boardwalk", "plaza", "lanterns", "pocket", "backbeat")


def arrange(name, clip, plan):
    from .instrumental import acoustic, electronic, percussion

    source = [[] for _ in range(8)]
    for e in clip["events"]:
        source[int(e["at"]//4)].append(e)
    events = []
    rng = random.Random(clip["seed"])
    for start, section, i, size in measures(plan):
        sentence = _sentence(name, section, i, size)
        if sentence is None:
            # Preserve physical string gestures, alternate takes and strum timing.
            for e in source[i]:
                events.append(dict(e, at=round(start+e["at"]-4*i, 5)))
            continue
        role, phrase, j = sentence
        chord, line = phrase[j]
        harmony = VOICINGS[chord].split()
        tune = melody(line, role, j, len(phrase))
        if name in ("drift", "pursuit"):
            _synth(events, rng, start, name, role, j, harmony, tune)
            continue
        # Solo fills must not advance the rhythm section's velocity sequence.
        shared = name.startswith("pick_") or name in ("pocket", "backbeat")
        bar_rng = random.Random(clip["seed"]+start) if shared else rng
        play = bar_writer(events, bar_rng, start)
        if name in ("nocturne", "grove", "piano_study", "waterlily"):
            player = acoustic
        elif name in ("nightbus", "blue_hour", "fm_drive"):
            player = electronic
        elif name in ("raindrops", "boardwalk", "plaza", "lanterns"):
            player = percussion
        else:
            from .guitar_forms import guitars
            player = guitars
        player(play, name, role, j, len(phrase), harmony, tune)
    return dict(clip, events=events, length=4*sum(size for _, size in plan))


def _synth(events, rng, start, name, role, i, harmony, tune):
    fast = name == "pursuit"
    quiet = role in ("intro", "bridge", "break", "turn", "pickup")
    bass, *chord = harmony

    def tone(voice, t, pitch, gate, gain, pan=0, **options):
        events.append(dict(voice=voice, at=round(start+t, 5), pitch=pitch,
                           duration=gate, gain=gain, pan=pan, **options))

    for k, pitch in enumerate(chord):
        tone("pad", 0, pitch, 4.3 if quiet else 3.85, .23, (k-1)*.48, attack=.18)
    tone("bass", 0, bass, 2.96 if quiet else 1.27, .44 if quiet else .65)
    if fast and not quiet:
        for t in (.75, 1.5, 2.75, 3.5):
            tone("bass", t, shifted(bass, 12) if t == 2.75 else bass, .39, .59)
        for t in (0, 1, 2, 3):
            tone("kick", t, 50, .66, .98)
            if t%2:
                tone("snare", t, 180, .38, .48)
            tone("hat", t+.5, 6000, .19, rng.uniform(.16, .29), .32)
        if role == "build":
            for k in range(3):
                tone("pluck", k*4/3, chord[k], .47, .38, -.27)
            if i == 3:
                for k in range(6):
                    tone("snare", 2+k/4, 180, .22, .18+.05*k)
    elif not quiet:
        tone("kick", 0, 50, .74, .57)
        for t in (.5, 1.5, 2.5, 3.5):
            tone("hat", t, 6000, .19, rng.uniform(.12, .2), .31)
    elif role == "break":
        tone("snare", 2, 180, .68, .36)
    for t, pitch, gate in tune:
        if fast and not quiet:
            tone("pluck", t, pitch, gate+.35, .52, .14)
            tone("pluck", t, shifted(pitch, -12), gate, .26, -.14)
        else:
            tone("bell", t, pitch, gate+.73, .26 if quiet else .34, -.22)
        if t+.75 < 4 and role != "turn":
            tone("pluck", t+.75, pitch, .87, .12, .33)
