"""Single-string phrases, specified as fret movements after one initial pluck."""
from dataclasses import dataclass
import math

import numpy as np

from .audio import RATE
from .transitions import insert_take
from .instruments import (BANK_RATE, FRETTED, PROGRAMS, envelope, interpolate,
                          pluck_dynamics, roots, sample)

# String 1 is the thinnest string. Numbers are MIDI pitches at fret zero.
GUITAR = (64, 59, 55, 50, 45, 40)
TUNING = {"acoustic_guitar": GUITAR, "electric_guitar": GUITAR,
          "finger_bass": (43, 38, 33, 28), "pick_bass": (43, 38, 33, 28)}
TECHNIQUES = ("slide", "hammer_on", "pull_off", "tap")


@dataclass(frozen=True)
class Move:
    start: int
    end: int
    target: int
    technique: str
    strength: float


def string_id(event):
    voice = event["voice"]
    string = event.get("string")
    if voice not in FRETTED or type(string) is not int or not 1 <= string <= len(TUNING[voice]):
        raise ValueError("expected guitar string 1–6 or bass string 1–4")
    if {"pitch", "end_pitch"} & event.keys():
        raise ValueError("use string and fret without pitch or end_pitch")
    return ("bass" if voice.endswith("_bass") else voice, string)


def fret_pitch(event, fret, max_key=None):
    voice = event["voice"]
    base = TUNING[voice][event["string"]-1]
    highest = min(20, (max_key if max_key is not None else PROGRAMS[voice][1])-base)
    if type(fret) is not int or not 0 <= fret <= highest:
        raise ValueError(f"fret on string {event['string']} must be 0–{highest}")
    return base+fret


def parse_phrase(event, unit, held, max_key=None):
    base = TUNING[event["voice"]][event["string"]-1]
    initial = previous = fret_pitch(event, event.get("fret"), max_key)
    moves = event.get("moves", [])
    if not isinstance(moves, list) or len(moves) > 64:
        raise ValueError("moves must be a list of up to 64 transitions")
    if moves and event.get("muted"):
        raise ValueError("muted strokes cannot carry a legato phrase")
    result = []
    last = 0
    for i, move in enumerate(moves):
        try:
            if not isinstance(move, dict) or move.keys()-{"at", "fret", "technique", "slide_ms", "strength"}:
                raise ValueError("expected at, fret, technique and optional strength or slide_ms")
            kind = move.get("technique")
            target = fret_pitch(event, move.get("fret"), max_key)
            delta = target-previous
            if kind not in TECHNIQUES or not delta:
                raise ValueError(f"change fret with one of {TECHNIQUES}")
            if kind == "slide":
                if min(target, previous) == base:
                    raise ValueError("slide requires two fretted notes")
                ms = move.get("slide_ms", min(360, 30+abs(delta)*23))
                if type(ms) not in (float, int) or not 15 <= ms <= 1500:
                    raise ValueError("slide_ms must be 15–1500")
            else:
                if "slide_ms" in move:
                    raise ValueError("slide_ms only applies to slides")
                if kind == "tap" and event["voice"] != "electric_guitar":
                    raise ValueError("tap requires electric_guitar")
                if (kind == "pull_off") != (delta < 0):
                    raise ValueError("hammer_on and tap must ascend, pull_off must descend")
                ms = {"tap": 4, "hammer_on": 7, "pull_off": 10}[kind]
            strength = move.get("strength", 1.)
            if type(strength) not in (int, float) or not .1 <= strength <= 1.5:
                raise ValueError("strength must be 0.1–1.5")
            at = move.get("at")
            if type(at) not in (float, int) or not 0 < at < event["duration"]:
                raise ValueError("at must be inside the phrase")
            start = round(at*unit*RATE)
            end = start+round(ms*.001*RATE)
            if start < last+round(.012*RATE) or end+round(.012*RATE) > held:
                raise ValueError("leave 12 ms before and after each transition")
            result.append(Move(start, end, target, kind, strength))
            previous, last = target, end
        except ValueError as exc:
            raise ValueError(f"moves[{i}]: {exc}") from exc
    return initial, result


def slide_path(interval, frames):
    """Ease finger travel, with short pitch plateaus between fret crossings."""
    t = np.linspace(0, 1, frames)
    distance = interval*t*t*(3-2*t)
    return distance - .78*np.sin(2*np.pi*distance)/(2*np.pi)


def string_motion(length, travel, vibrato, rate=5.1, delay_ms=150):
    pos = np.arange(length, dtype=float)
    if vibrato:
        # Let the finger settle, then ease into a slightly irregular vibrato.
        t = np.maximum(0, pos/RATE-delay_ms/1000)
        depth = vibrato * (1-np.exp(-5*t)) * np.exp(-.24*t)
        cents = depth*np.sin(2*np.pi*rate*t + .36*np.sin(2*np.pi*1.3*t))
        pos = np.cumsum(np.exp2(cents/1200))-1
    if travel is not None:
        count = len(travel)
        pos[-count:] = length-count + np.cumsum(np.exp2(travel/12))-1
    return pos


def stroke(voice, midi, length, offset, travel=None, match=None, ring=0, vibrato=0,
           rate=5.1, delay_ms=150):
    root = min(roots(voice), key=lambda k: abs(k-midi))
    source = sample(voice, f"{root}_0")
    step = BANK_RATE/RATE * 2**((midi-root)/12)
    if match is not None:
        # Search one target period for the best phase at slide arrival.
        period = math.ceil(RATE/(440*2**((midi-69)/12)))
        probe = np.arange(len(match)+period)*step + offset*BANK_RATE
        x = interpolate(source, probe).mean(axis=1)
        power = np.convolve(x*x, np.ones(len(match)), mode="valid")
        score = np.correlate(x, match.mean(axis=1), mode="valid")
        offset += np.argmax(score/np.sqrt(power+1e-10))*step/BANK_RATE
    # After the body has decayed below the noise floor, hold silence until
    # the next hammer or pull. Bound scratch memory even for 120-second events.
    limit = (7+round(8*ring))*RATE
    if length > limit:
        sound = np.zeros((length, 2))
        sound[:limit] = stroke(voice, midi, limit, offset, ring=ring, vibrato=vibrato,
                               rate=rate, delay_ms=delay_ms)
        sound[limit-RATE:limit] *= np.linspace(1, 0, RATE)[:, None]
        return sound
    pos = string_motion(length, travel, vibrato, rate, delay_ms)
    pos = offset*BANK_RATE + step*pos
    # Long held notes reuse the decaying body, never the pick transient.
    if pos[-1] >= .62*len(source):
        period = BANK_RATE/(440 * 2**((root-69)/12))
        span = round(.32*len(source)/period)*period
        start = .62*len(source)
        excess = np.maximum(0, pos-start)
        phase = np.remainder(excess, span)
        pos = np.minimum(pos, start) + phase
        blend = np.minimum(1, phase/(.12*len(source)))[:, None]
        a = interpolate(source, pos)
        b = interpolate(source, np.maximum(0, pos-span))
        damping = 2 - 1.47*ring
        return ((1-blend)*a + blend*b)*np.exp(-excess[:, None]/BANK_RATE*damping)
    return interpolate(source, pos)


def render_phrase(event, unit, held, tail, velocity, attack, takes=None, picked=None):
    voice = event["voice"]
    bass = voice.endswith("_bass")
    midi, moves = parse_phrase(event, unit, held)
    sound = np.zeros((held+tail, 2))
    initial = midi
    for i in range(len(moves)+1):
        prev = moves[i-1] if i else None
        nxt = moves[i] if i < len(moves) else None
        start = prev.start if prev else 0
        end = nxt.end if nxt else len(sound)
        travel = None
        if nxt and nxt.technique == "slide":
            travel = slide_path(nxt.target-midi, nxt.end-nxt.start)
        match = None
        if prev and prev.technique == "slide":
            start = prev.end-min(round(.011*RATE), (prev.end-prev.start)//3)
            match = sound[start:prev.end]
        skip = 0 if not prev else {"slide": .105, "hammer_on": .069, "pull_off": .034,
                                   "tap": .047}[prev.technique]
        ring = min(1., max(0., (tail/RATE-3)/2)) if not nxt else 0
        vibrato = (event.get("vibrato_cents", 0) if not nxt else 0,
                   event.get("vibrato_hz", 5.1), event.get("vibrato_delay_ms", 150))
        if i == 0 and picked is not None:
            body = picked(end, string_motion(end, travel, *vibrato))
        else:
            body = stroke(voice, midi, end-start, skip, travel, match, ring, *vibrato)
        if prev:
            n = prev.end-start
            ref = sound[max(0, prev.start-round(.055*RATE)):prev.start]
            level = np.sqrt(np.mean(ref**2))
            body_level = np.sqrt(np.mean(body[:round(.065*RATE)]**2))
            if prev.technique == "slide":
                target = .90*level*prev.strength
            else:
                # The tapping hand strikes more directly than a fretting finger.
                energy = {"hammer_on": .054, "pull_off": .072, "tap": .089}[prev.technique]
                target = math.hypot(.46*level, energy*prev.strength)
            body *= min(2., target/max(.001, body_level))
            phase = np.linspace(0, np.pi/2, n)[:, None]
            # Correlated waves need complementary gains at the splice.
            if match is not None:
                sound[start:prev.end] *= np.cos(phase)**2
                body[:n] *= np.sin(phase)**2
            else:
                sound[start:prev.end] *= np.cos(phase)
                body[:n] *= np.sin(phase)
        sound[start:end] += body
        if nxt:
            midi = nxt.target
    midi = initial
    for i, move in enumerate(moves):
        limit = moves[i+1].start if i+1 < len(moves) else held
        path = slide_path(move.target-midi, move.end-move.start) if move.technique == "slide" else None
        source = insert_take(sound, voice, move, midi, limit, path)
        if takes is not None:
            takes.add(source)
        midi = move.target
    if picked is not None:
        # The recorded velocity layer already carries the pick dynamics.
        return envelope(sound, held, tail, velocity, attack)
    if voice == "electric_guitar":
        # Median early/late RMS ratios from 720 isolated Ample SC practice notes.
        db = (3.12, 2.11, 1.65, 1.65, 1.23, 1.09)[event["string"]-1]
        if held >= .23*RATE and (not moves or moves[0].start >= .23*RATE):
            early = np.std(sound[round(.018*RATE):round(.067*RATE)])
            late = np.std(sound[round(.16*RATE):round(.23*RATE)])
            ratio = np.clip(10**(db/20)*late/max(early, .0001), .55, 1.55)
            n = round(.16*RATE)
            sound[:n] *= np.interp(np.arange(n), [0, .067*RATE, n], [ratio, ratio, 1])[:, None]
    # On the thicker strings a given pitch has less pick brightness.
    tone = velocity * (1-.055*(event["string"]-1))
    sound = pluck_dynamics(sound, tone, event.get("muted", False), bass)
    return envelope(sound, held, tail, velocity, attack)
