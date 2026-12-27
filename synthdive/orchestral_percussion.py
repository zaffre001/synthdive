"""Recorded orchestral and hand percussion, sustained rolls and timed swells."""
from functools import lru_cache
import json
import math

import numpy as np

from .audio import RATE
from .instruments import BANK_RATE, BANKS, PROGRAMS, envelope, resample, sample, sustain

ARTICULATIONS = {
    "timpani": ("hit", "damped", "roll", "crescendo", "glissando"),
    "concert_bass_drum": ("hit", "muted", "side_hit", "roll", "fast_roll", "crescendo", "rub"),
    "orchestral_cymbal": ("clash", "short_clash", "suspended", "stick", "bell", "roll",
                           "crescendo", "bowed", "scrape"),
}
HAND_ARTICULATIONS = {
    "tambourine": ("hit", "shake", "down", "up", "roll", "slow_roll", "fast_roll", "crescendo"),
    "orchestral_triangle": ("open", "damped", "muted", "roll"),
    "shaker": ("shake", "down", "up", "double_down", "double_up", "large_down", "large_up",
               "hit", "slap", "roll", "crescendo"),
}
HAND_DRUM_ARTICULATIONS = {
    "conga": ("open", "muted", "tap", "slap", "quinto_open", "quinto_muted", "quinto_tap",
              "quinto_slap", "tumba_open", "tumba_muted", "tumba_tap", "low_open", "low_lifted",
              "low_slap", "heel", "tip", "flam"),
    "bongo": ("high_open", "low_open", "high_muted", "low_muted", "high_roll", "low_roll",
              "open_slap", "closed_slap", "manoteo", "high_finger_roll", "low_finger_roll"),
    "cajon": ("bass", "short_bass", "tone", "thump", "thud", "snare", "rimshot", "slap", "kick"),
}
GLOCK_RANGES = {"hit": PROGRAMS["glockenspiel"][:2], "plastic_mallet": (84, 103)}
BRIGHT_ARTICULATIONS = {
    "timbales": ("high", "low", "high_rimshot", "high_short", "low_short", "accent", "ruff", "double"),
    "cowbell": ("hit", "open", "muted", "low_open", "low_muted", "double", "drumstick", "blastick", "stopped"),
    "claves": ("hit", "bright", "low", "high", "side", "bounce"),
    "glockenspiel": (*GLOCK_RANGES, "glissando_up", "glissando_down", "fast_glissando_up",
                     "fast_glissando_down", "slow_glissando_up", "slow_glissando_down",
                     "pentatonic_up", "pentatonic_down"),
    "wind_chimes": ("up", "down", "fast_up", "slow_up", "slow_down", "random",
                    "long_up", "long_down", "aluminum"),
}
STYLES = ARTICULATIONS | HAND_ARTICULATIONS | HAND_DRUM_ARTICULATIONS | BRIGHT_ARTICULATIONS
UNPITCHED = tuple(voice for voice in STYLES if voice not in PROGRAMS)
RELEASE = {"timpani": 2.2, "concert_bass_drum": 7, "orchestral_cymbal": 10,
           "tambourine": 5.5, "orchestral_triangle": 11, "shaker": 4.5,
           "conga": .75, "bongo": .6, "cajon": .5, "timbales": 1.1, "cowbell": .85,
           "claves": .35, "glockenspiel": PROGRAMS["glockenspiel"][2], "wind_chimes": 10}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"orchestral_percussion.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def hand_catalog():
    return json.loads((BANKS/"hand_percussion.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def hand_drum_catalog():
    return json.loads((BANKS/"hand_drums.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def bright_catalog():
    return json.loads((BANKS/"bright_percussion.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def recordings():
    return catalog() | hand_catalog() | hand_drum_catalog() | bright_catalog()


@lru_cache(maxsize=None)
def zone(voice, style):
    return tuple((k, m) for k, m in recordings().items()
                 if m["voice"] == voice and m["articulation"] == style)


def triangle_alias(event):
    # Bare "triangle" is the original pitched oscillator in SFX scores.
    return event.get("voice") == "triangle" and "articulation" in event


def glock_sweep(event):
    return event.get("voice") == "glockenspiel" and event.get("articulation", "hit") not in ("hit", "plastic_mallet")


def handles(event):
    voice = event.get("voice")
    # Ordinary, gated timpani notes retain the original instrument path.
    return (voice in UNPITCHED or voice == "glockenspiel" or triangle_alias(event)
            or (voice == "timpani" and ("articulation" in event or "duration" not in event)))


def validate(event):
    from .engine import fields
    voice = event["voice"]
    styles = STYLES[voice]
    if event.get("articulation", styles[0]) not in styles:
        raise ValueError(f"{voice} articulation must be one of {styles}")
    pitched = voice not in UNPITCHED and not glock_sweep(event)
    fields(event, "voice at articulation velocity gain pan attack duration release"
           + (" pitch" if pitched else ""))
    if pitched and "pitch" not in event:
        raise ValueError(f"{voice} requires pitch")
    if "release" in event and "duration" not in event:
        raise ValueError("release needs a duration to start from")


def select(event, pitch, velocity, held, shake_index=0):
    """Return interchangeable takes in a single pitch, dynamic and timing zone."""
    voice = event["voice"]
    style = event.get("articulation", STYLES[voice][0])
    if voice == "shaker" and style == "shake":
        style = ("down", "up")[shake_index % 2]
    choices = [(k, m) for k, m in zone(voice, style) if m["dynamic"] <= velocity]
    if voice == "timpani" or (voice == "glockenspiel" and style in GLOCK_RANGES):
        midi = 69+12*math.log2(pitch/440)
        low, high = GLOCK_RANGES[style] if voice == "glockenspiel" else PROGRAMS[voice][:2]
        if not low-.001 <= midi <= high+.001:
            raise ValueError(f"{voice} pitch outside MIDI range {low}–{high}")
        # Different dynamics can have slightly different tunings. For ordinary
        # timpani hits the lowest drum only has a soft layer, so pick it first.
        if style == "roll" or voice == "glockenspiel":
            layer = max(m["dynamic"] for _, m in choices)
            choices = [(k, m) for k, m in choices if m["dynamic"] == layer]
        root = min((m["hz"] for _, m in choices), key=lambda hz: abs(math.log2(hz/pitch)))
        choices = [(k, m) for k, m in choices if m["hz"] == root]
        step = BANK_RATE/RATE * pitch/root
    else:
        step = BANK_RATE/RATE
    if style == "crescendo":
        target = held*step if "duration" in event else 0
        choices = [min(choices, key=lambda pair: abs(pair[1]["peak"]-target))]
    layer = max(m["dynamic"] for _, m in choices)
    return tuple(k for k, m in choices if m["dynamic"] == layer), step


def limits(name, step, held, tail, timed):
    """Only charge the voice budget for audible material, including the decay."""
    meta = recordings()[name]
    total = meta["frames"]+meta.get("release_frames", 0)
    if not timed:
        return min(held, math.ceil(total/step)), 0
    if "onsets" in meta:
        count = len(meta["onsets"])
        if held < count*RATE//50:
            raise ValueError(f'{meta["articulation"]} needs at least 20 ms per stroke')
        remaining = math.ceil((total-meta["onsets"][-1])/step) - held//count
        return held, min(tail, max(0, remaining))
    pivot = meta.get("end", meta.get("peak", meta.get("sweep_end")))
    if pivot is None:
        length = math.ceil(total/step)
        return min(held, length), min(tail, max(0, length-held))
    return held, min(tail, math.ceil((total-pivot)/step))


def roll(pcm, name, meta, step, held, tail, used):
    end = meta["end"]
    body = sustain(resample(pcm[:end], step, held), held)
    if not tail:
        return body
    if "release_file" in meta:
        if used is not None:
            used.add(name+"_rel")
        decay = sample(meta["bank"], name+"_rel")
    else:
        # The ending is part of the same performance.
        decay = pcm[end:]
    overlap = min(RATE//25, held//3)
    if meta["voice"] in HAND_ARTICULATIONS or meta["voice"] == "bongo":
        # A short jingle or grain rattle may die away in just a few ms.
        overlap = min(overlap, RATE//80, int(len(decay)/step)//4)
    ring = resample(decay, step, tail+overlap)
    if meta["voice"] == "timpani" and held*step < end:
        # The player diminuendos over several seconds. For an early stop match
        # that much quieter final resonance to the immediately preceding roll.
        window = RATE//12
        level = np.std(body[-window:])
        reference = np.std(ring[:window])
        ring *= np.clip(.72*level/max(reference, 1e-6), .5, 5)
    if overlap:
        angle = np.linspace(0, np.pi/2, overlap)[:, None]
        ring[:overlap] = body[-overlap:]*np.cos(angle) + ring[:overlap]*np.sin(angle)
    return np.concatenate((body[:held-overlap], ring))


def crescendo(pcm, peak, step, held, tail):
    """Keep the peak and subsequent decay together. Edit only the approach."""
    from .sampler import stretch_interval
    pivot = round(peak/step)
    sound = resample(pcm, step, pivot+tail)
    if held <= pivot:
        # A short lead-in starts inside the recorded build. Restore the soft entry.
        sound = sound[pivot-held:]
        if held < pivot:
            fade = np.linspace(0, 1, held)[:, None]
            sound[:held] *= 1 - (1-held/pivot)*(1-fade**1.5)
    else:
        # Preserve the last 80 ms leading into the accent, including its phase.
        join = pivot-RATE*8//100
        overlap = RATE//50
        lead = stretch_interval(sound[:join+overlap], held-pivot+join+overlap)
        w = np.linspace(0, 1, overlap)[:, None]
        lead[-overlap:] += (sound[join:join+overlap]-lead[-overlap:])*w
        sound = np.concatenate((lead, sound[join+overlap:]))
    return sound


def timed_gesture(pcm, onsets, step, held, tail):
    """Space a performed pair or four-finger roll evenly without repitching."""
    out = np.zeros((held+tail, 2))
    for i, first in enumerate(onsets):
        last = onsets[i+1] if i+1 < len(onsets) else len(pcm)
        at = round(i*held/len(onsets))
        # Let each finger ring underneath the following attack. Fade the
        # edges of the source slice so no adjacent stroke leaks through.
        hit = resample(pcm[first:last], step, len(out)-at)
        fade = min(RATE//160, len(hit)//3)
        if i:  # The instrument envelope already fades in the initial attack.
            hit[:24] *= np.linspace(0, 1, 24)[:, None]
        hit[-fade:] *= np.linspace(1, 0, fade)[:, None]
        out[at:at+len(hit)] += hit
    return out


def sweep(pcm, end, step, held, tail):
    """Retime the moving part of the glissando, leaving the ringing bars alone."""
    from .sampler import stretch_interval
    pivot = round(end/step)
    sound = resample(pcm, step, pivot+tail)
    if pivot == held:
        return sound
    # Blend back to the unchanged recording just before the end of the sweep.
    overlap = min(RATE//40, held//4, pivot//4)
    body = stretch_interval(sound[:pivot], held)
    if overlap:
        w = np.linspace(0, 1, overlap)[:, None]
        body[-overlap:] += w*(sound[pivot-overlap:pivot]-body[-overlap:])
    return np.concatenate((body, sound[pivot:]))


def stroke(name, step, velocity, held, tail, attack, timed, used):
    meta = recordings()[name]
    if used is not None:
        used.add(name)
    pcm = sample(meta["bank"], meta.get("sample", name))
    if held+tail < 2:
        return np.zeros((held+tail, 2))
    if "sweep_end" in meta and timed:
        sound = sweep(pcm, meta["sweep_end"], step, held, tail)
    elif "onsets" in meta and timed:
        sound = timed_gesture(pcm, meta["onsets"], step, held, tail)
    elif "end" in meta and (timed or "release_file" in meta):
        if not timed:
            body = min(held, round(meta["end"]/step))
            held, tail = body, held-body
        sound = roll(pcm, name, meta, step, held, tail, used)
        if "release_file" in meta:
            attack = max(attack, .035)
    elif "peak" in meta and timed:
        sound = crescendo(pcm, meta["peak"], step, held, tail)
        attack = max(attack, min(.12, .15*held/RATE))
    else:
        sound = resample(pcm, step, held+tail)
    return envelope(sound, held, tail, velocity, attack,
                    ended="end" in meta or "peak" in meta or "sweep_end" in meta)
