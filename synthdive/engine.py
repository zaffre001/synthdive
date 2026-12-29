"""Render time in seconds for one-shots and quarter notes for loops."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import math
from pathlib import Path
import re

import numpy as np

from . import (bass, bowed, choir, dx7, electric, fm, harp, legato, licenses, marimba, piano, picking, vcsl, vocals,
               vsco, whammy, winds)
from . import orchestral_percussion as percussion
from .audio import RATE, export, workers
from .harmonics import PINCH_RANGES, pinch
from .foley import add_clip
from .frets import string_id, render_phrase
from .instruments import BANKS, DRUMS, FRETTED, PROGRAMS, add_room, drum, electric_amp, play

SAMPLE_BANKS = (vsco.BANK, vcsl.BANK, fm.BANK, dx7.BANK, vocals.BANK, choir.BANK, choir.TONE_BANK)
LIBRARIES = {voice: bank for bank in SAMPLE_BANKS for voice in bank.styles}
VOICES = ("sine", "triangle", "bell", "pluck", "pad", "bass", "noise", "kick", "hat", "snare",
          *vocals.RANGES, *PROGRAMS, *percussion.UNPITCHED, *LIBRARIES, "drums", "foley", "sampler")
ONE_SHOTS = {"piano": piano.ONE_SHOTS, "harp": harp.ONE_SHOTS, "marimba": marimba.ONE_SHOTS,
             "electric_guitar": picking.ONE_SHOTS}
TAU = 2 * np.pi


def number(data, key, low, high, default=None):
    value = data.get(key, default)
    if type(value) not in (float, int) or not low <= value <= high:
        raise ValueError(f"{key} must be a number in [{low}, {high}]")
    return value


def fields(obj, allowed):
    if not isinstance(obj, dict) or obj.keys() - set(allowed.split()):
        raise ValueError(f"Expected object with fields: {allowed}")


def hz(value):
    if isinstance(value, str):
        match = re.fullmatch(r"([A-G])([#b]?)([0-8])", value)
        if not match:
            raise ValueError(f"Invalid note: {value}")
        letter, accidental, octave = match.groups()
        midi = 12 * (int(octave) + 1) + "C D EF G A B".index(letter)
        midi += {"": 0, "#": 1, "b": -1}[accidental]
        value = 440 * 2**((midi - 69) / 12)
    return number({"pitch": value}, "pitch", 15, 8000)


def synth(voice, n, start, end, attack, rng):
    t = np.arange(n) / RATE
    u = t * RATE / n
    # Integrate an exponential pitch glide to keep phase continuous.
    slope = math.log(end / start)
    cycles = start * t if slope == 0 else start * (n / RATE) * np.expm1(slope*u) / slope
    phase = TAU * cycles
    if voice == "sine":
        signal = np.sin(phase)
    elif voice == "triangle":
        signal = 2/np.pi * np.arcsin(np.sin(phase))
    elif voice == "bell":
        signal = np.sin(phase + 1.7*np.exp(-7*u)*np.sin(2.01*phase)) * np.exp(-4*u)
    elif voice == "pluck":
        signal = (np.sin(phase) + .45*np.sin(2*phase) + .2*np.sin(3*phase)) * np.exp(-5*u)
    elif voice == "pad":
        signal = (np.sin(phase) + .6*np.sin(phase*1.004) + .4*np.sin(phase*1.996)) * .5
        signal *= np.sin(np.pi*u)**.7
    elif voice == "bass":
        signal = np.tanh(1.6*np.sin(phase) + .45*np.sin(phase*2)) * np.exp(-1.6*u)
    elif voice == "kick":
        signal = np.sin(TAU*(50*t + 3*(1-np.exp(-60*t)))) * np.exp(-5*u)
    else:
        noise = rng.standard_normal(n)
        if voice == "hat":
            signal = np.diff(noise, prepend=0) * .25 * np.exp(-7*u)
        elif voice == "snare":
            signal = (.45*noise + np.sin(TAU*183*t)*np.exp(-10*u)) * np.exp(-5*u)
        else:
            # Sliding average for low, rumbling noise at lower pitches.
            width = min(n, round(RATE / start))
            sums = np.cumsum(noise)
            sums[width:] -= sums[:-width]
            signal = sums / math.sqrt(width) * .6 * np.exp(-3*u)
    fade = min(n//2, max(2, round(attack*RATE)))
    signal[:fade] *= np.linspace(0, 1, fade)
    release = min(n//2, round(.025*RATE))
    signal[-release:] *= np.linspace(1, 0, release)
    return signal


class Band:
    """Sounds notes on several threads and adds them to the mix in score order.

    A sum of floats depends on its order. Keeping the order gives every number of threads one result.
    """

    def __init__(self, loop):
        self.loop = loop
        self.pool = ThreadPoolExecutor(workers())
        self.waiting = deque()
        self.ahead = 0

    def play(self, note, frames, out, offset, source):
        self.waiting.append((self.pool.submit(note), frames, out, offset, source))
        self.ahead += frames

    def settle(self, ahead=0):
        """Mix the oldest notes until at most `ahead` frames are still being sounded."""
        while self.waiting and (not ahead or self.ahead > ahead):
            note, frames, out, offset, source = self.waiting.popleft()
            self.ahead -= frames
            try:
                stereo = note.result()
            except Exception as exc:
                self.pool.shutdown(wait=False, cancel_futures=True)
                if isinstance(exc, ValueError):
                    raise ValueError(f"events[{source}]: {exc}") from exc
                raise
            # A long release can span several passes through a short loop.
            while len(stereo):
                count = min(len(stereo), len(out)-offset)
                out[offset:offset+count] += stereo[:count]
                if not self.loop:
                    break
                stereo = stereo[count:]
                offset = 0


def sound_note(make, used, pedal, level):
    """One note from its recording or oscillator to its place between the speakers."""
    samples = make()
    if isinstance(samples, tuple):
        samples, name = samples
        if used is not None:
            used.add(name)
    if pedal is not None:
        samples = pedal(samples)
    return samples * level


def guitar_tone(event, held, velocity, unit, contact, used, picked, samples):
    if contact is not None:
        picking.add_contact(samples, event, held, velocity, contact, used)
    if "sustain_curve" in event:
        electric.shape_sustain(samples, event["sustain_curve"], unit)
    drive = number(event, "drive", 0, 1, 0)
    samples = electric_amp(samples, drive)
    return picking.speaker(samples, drive) if picked else samples


def mix_project(project, recorded=None, harmonics=None, electric_takes=None, bass_takes=None,
                drum_takes=None, string_takes=None, *, wind_takes=None, wind_adaptations=None,
                piano_takes=None, harp_takes=None, harp_adaptations=None,
                marimba_takes=None, marimba_adaptations=None, percussion_takes=None,
                vsco_takes=None, vcsl_takes=None, fm_takes=None, dx7_takes=None, vocal_takes=None,
                choir_takes=None, choir_tones_takes=None,
                picking_takes=None, sampled=None, base_dir=".", output=None, split=None):
    """Mix the score. With `split`, return one stem per name instead, before the soft clip.

    `split` names the stem of an event from its index in the score as written. A stem holds
    its notes and its part effects. The room of all of them is one more stem, named None,
    so the stems sum to the mix.
    """
    from .parts import expand
    from .sampler import Sampler
    project, sources, routes = expand(project)
    # The notation object only guides engraving. The mix ignores it.
    project = {k: v for k, v in project.items() if k != "notation"}
    fields(project, "kind bpm length seed peak_db events room reverb_seconds samples soft_clip")
    sampler = Sampler(project.get("samples", {}), base_dir, output)
    room = number(project, "room", 0, 1, 0)
    soft_clip = number(project, "soft_clip", 0, 4, 0)
    decay = number(project, "reverb_seconds", .2, 12) if "reverb_seconds" in project else None
    kind = project.get("kind")
    if kind not in ("sfx", "bgm"):
        raise ValueError("kind must be sfx or bgm")
    loop = kind == "bgm"
    if not loop and "bpm" in project:
        raise ValueError("bpm only applies to bgm")
    unit = 60 / number(project, "bpm", 30, 300) if loop else 1
    seconds = number(project, "length", .01, 600) * unit
    if not .01 <= seconds <= 120:
        raise ValueError("Output must last 0.01 to 120 seconds")
    seed = number(project, "seed", 0, 2**32-1, 0)
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    rng = np.random.default_rng(seed)
    events = project.get("events")
    if not isinstance(events, list) or not 1 <= len(events) <= 4096:
        raise ValueError("Expected 1 to 4096 events")
    frames = round(seconds*RATE)
    mix = np.zeros((frames, 2))
    # name: its dry sum and the buses of its parts with effects.
    stems = {} if split else {None: (mix, {})}

    def stem(index):
        name = split(sources[index]) if split else None
        if name not in stems:
            # Single precision halves the memory of twenty stems and is finer than the 24 bits they are written in.
            stems[name] = np.zeros((frames, 2), np.float32), {}
        return stems[name]

    budget = 1800 * RATE
    schedule = []
    hats = []
    triangle_stops = []
    strings = {}
    string_keys = {}
    voicings = {}
    lines = {}
    pedals = {}
    for index, event in enumerate(events):
        try:
            if not isinstance(event, dict):
                raise ValueError("expected an event object")
            voice = event.get("voice")
            style = event.get("articulation")
            if voice not in VOICES:
                raise ValueError(f"voice must be one of {VOICES}")
            if voice == "foley":
                budget -= add_clip(stem(index)[0], event, project["length"], unit, loop)
                if budget < 0:
                    raise ValueError("Exceeded combined voice time")
                continue
            if voice in vocals.RANGES or percussion.handles(event) or voice in LIBRARIES:
                if percussion.triangle_alias(event):
                    event = dict(event, voice="orchestral_triangle")
                if voice in vocals.RANGES:
                    vocals.validate(event)
                elif voice in LIBRARIES:
                    LIBRARIES[voice].validate(event)
                else:
                    percussion.validate(event)
                offset = round(number(event, "at", 0, project["length"], 0)*unit*RATE)
                if event["voice"] == "orchestral_triangle" and event.get("articulation") in ("damped", "muted"):
                    triangle_stops.append(offset)
                schedule.append((offset, index, event))
                continue
            if voice == "piano":
                piano.validate(event)
            elif voice == "electric_guitar" and isinstance(style, str) and style in picking.RANGES:
                voicings[index] = picking.voicing(event)
            elif voice == "harp" and "articulation" in event:
                harp.validate(event)
            elif voice == "marimba" and "articulation" in event:
                marimba.validate(event)
            elif voice == "sampler":
                fields(event, "at duration voice sample mode pitch transpose tune_cents gain pan attack velocity "
                              "release nonghyeon pluck_response")
            else:
                fields(event, "at duration voice pitch end_pitch gain pan attack velocity release piece muted "
                       "string fret moves drive articulation vibrato_cents vibrato_hz vibrato_delay_ms "
                       "bend_semitones bend_release_at pinch_partial pick_contact pickup_texture sustain_curve "
                       "whammy flam_ms line")
            for control in ("pick_contact", "pickup_texture"):
                if control not in event:
                    continue
                if voice != "electric_guitar" or "string" not in event or style not in (None, "bend") or event.get("muted"):
                    raise ValueError(f"{control} requires a fretted electric guitar note or bend")
                number(event, control, 0, 1)
            if "whammy" in event:
                whammy.validate(event)
            if "pinch_partial" in event:
                if voice != "electric_guitar" or style != "bend":
                    raise ValueError("pinch_partial requires a guitar bend")
                multiple = event["pinch_partial"]
                if type(multiple) is not int or multiple not in (2, 3, 4, 5):
                    raise ValueError("pinch_partial must be an integer from 2 to 5")
            if "vibrato_hz" in event or "vibrato_delay_ms" in event:
                if voice != "electric_guitar" or "vibrato_cents" not in event:
                    raise ValueError("vibrato settings require electric guitar with vibrato_cents")
                number(event, "vibrato_hz", 1, 12, 5.65)
                number(event, "vibrato_delay_ms", 0, 2000, 0)
            if "vibrato_cents" in event:
                if "string" not in event or event.get("muted"):
                    raise ValueError("vibrato_cents requires an unmuted string and fret")
                number(event, "vibrato_cents", 0, 100)
            if voice != "piano" and "line" in event and (
                    style != "legato" or not isinstance(event["line"], str) or not event["line"].strip()):
                raise ValueError("line requires a non-empty name and legato")
            if voice == "strings" and "articulation" in event:
                bowed.validate(event)
            elif voice in winds.WINDS and "articulation" in event:
                winds.validate(event)
            elif voice in bass.VOICES and isinstance(style, str) and style in bass.ARTICULATIONS:
                bass.validate(event)
            elif index not in voicings and voice != "piano" and not (voice in ("harp", "marimba") and "articulation" in event):
                electric.validate(event)
            if event.get("articulation") == "pinch_harmonic":
                if voice not in PINCH_RANGES:
                    raise ValueError("pinch_harmonic requires electric_guitar, finger_bass or pick_bass")
                if "pitch" not in event or {"string", "fret", "moves", "muted"} & event.keys():
                    raise ValueError("pinch_harmonic requires sounding pitch without string, fret, moves or muted")
            if "drive" in event and voice != "electric_guitar":
                raise ValueError("drive requires electric_guitar")
            if "flam_ms" in event:
                if voice != "drums" or event.get("piece") != "flam":
                    raise ValueError("flam_ms requires a drum flam")
                number(event, "flam_ms", 25, 62)
            if voice == "drums":
                piece = event.get("piece")
                if not isinstance(piece, str) or piece not in DRUMS:
                    raise ValueError(f"piece must be one of {tuple(DRUMS)}")
                if {"pitch", "end_pitch", "attack", "release"} & event.keys():
                    raise ValueError("drum hits use piece and optional duration")
            elif "piece" in event:
                raise ValueError("piece requires drums")
            if "muted" in event and (voice not in FRETTED or type(event["muted"]) is not bool):
                raise ValueError("muted must be a boolean on a guitar or bass")
            offset = round(number(event, "at", 0, project["length"], 0)*unit*RATE)
            if {"string", "fret", "moves"} & event.keys():
                family, string = string_id(event)
                count = len(voicings[index]) if index in voicings else 1
                string_keys[index] = [(family, string-i) for i in range(count)]
                for key in string_keys[index]:
                    offsets = strings.setdefault(key, set())
                    if offset in offsets:
                        raise ValueError("simultaneous attacks on the same string")
                    offsets.add(offset)
            if style == "sustain_pedal":
                length = round(number(event, "duration", .001, project["length"])*unit*RATE)
                pedals.setdefault(event.get("line"), []).append((offset, offset+length))
            if style == "legato":
                length = round(number(event, "duration", .001, project["length"])*unit*RATE)
                pitch = hz(event["pitch"])
                key = bowed.midi(pitch) if voice == "strings" else winds.midi(voice, pitch)
                line = lines.setdefault((voice, event.get("line")), {})
                line.setdefault(offset, []).append((index, length, key))
            schedule.append((offset, index, event))
            if voice == "drums" and piece.endswith("_hat"):
                hats.append(offset)
        except ValueError as exc:
            raise ValueError(f"events[{sources[index]}]: {exc}") from exc

    piano.prepare_pedals(pedals, frames if loop else 0)
    incoming, outgoing = legato.links(lines, frames if loop else 0)
    takes = {}
    library_takes = {vsco.BANK: vsco_takes, vcsl.BANK: vcsl_takes, fm.BANK: fm_takes, dx7.BANK: dx7_takes,
                     vocals.BANK: vocal_takes, choir.BANK: choir_takes, choir.TONE_BANK: choir_tones_takes}
    shake_index = 0
    band = Band(loop)
    # Keep the original synth noise sequence for existing scores.
    if voicings or any(percussion.handles(e) or e["voice"] in LIBRARIES or e["voice"] in ("drums", "pizzicato", "spiccato") or
           electric.articulation(e) in electric.ARTICULATIONS or
           e.get("articulation") == "staccato" or
           (e["voice"] in ("piano", "harp") and "articulation" in e) or
           e.get("articulation") in bass.ARTICULATIONS for e in events):
        schedule.sort()
    for offset, index, event in schedule:
        try:
            voice = event["voice"]
            kit = voice == "drums"
            library = LIBRARIES.get(voice)
            orchestral = library is not None or percussion.handles(event)
            note = sampler.note(event) if voice == "sampler" else None
            shots = ONE_SHOTS.get(voice, {})
            if orchestral and "duration" not in event:
                # Tighten this upper bound after choosing a dynamic and take.
                n = 120*RATE if loop else frames-offset
            elif event.get("articulation") in shots and "duration" not in event:
                n = shots[event["articulation"]]
                if not loop:
                    n = min(n, frames-offset)
            elif note and note.mode == "classic" and "duration" not in event:
                n = min(note.frames, 120*RATE if loop else frames-offset)
            elif kit and "duration" not in event:
                # Full uncut snare rolls can ring for over eight seconds.
                n = round((9 if event["piece"] in ("snare_roll", "roll_build") else 3.8)*RATE)
                if not loop:
                    n = min(n, frames-offset)
            else:
                n = round(number(event, "duration", .001, project["length"])*unit*RATE)
            if offset >= frames or (not loop and offset+n > frames+1):
                raise ValueError("Event outside project")
            acoustic = voice in PROGRAMS or note is not None or orchestral
            synth_vocal = voice in vocals.RANGES
            tail = 0
            if acoustic or synth_vocal:
                if acoustic and "end_pitch" in event:
                    raise ValueError("end_pitch is not available on sampled instruments")
                if synth_vocal:
                    default = vocals.RELEASE[voice]
                elif orchestral:
                    releases = library.releases if library else percussion.RELEASE
                    default = releases[voice] if "duration" in event else 0
                else:
                    default = 0 if note else PROGRAMS[voice][2]
                tail = round(RATE * number(event, "release", 0, 12, default))
                if not loop:
                    tail = max(0, min(tail, frames-offset-n))
                if index in voicings and event["articulation"] == "ghost_note":
                    limit = shots["ghost_note"]
                    n = min(n, limit)
                    tail = min(tail, limit-n)
            elif not kit and ("velocity" in event or "release" in event):
                raise ValueError("velocity and release require a sampled instrument or vocal voice")
            for key in string_keys.get(index, ()):
                offsets = strings[key]
                following = min((t for t in offsets if t > offset),
                                default=min(offsets)+frames if loop else frames)
                if index in voicings and "duration" not in event:
                    # A dead stroke with no written length gives way to the next pick.
                    n = min(n, following-offset)
                if offset+n > following+1:
                    raise ValueError("overlapping notes on the same string, use moves or shorten duration")
                tail = min(tail, max(0, following-offset-n))
            pitch = hz(event.get("pitch", 440))
            gain = number(event, "gain", 0, 4, 1)
            pan = (number(event, "pan", -1, 1, 0)+1)*math.pi/4
            attack = number(event, "attack", 0, 10, vocals.ATTACK.get(voice, .0004 if acoustic else .002))
            if acoustic or kit or synth_vocal:
                velocity = number(event, "velocity", 1, 127, 80)
                if type(velocity) is not int:
                    raise ValueError("velocity must be an integer")
                style = electric.articulation(event)
                if synth_vocal:
                    group = None
                elif library:
                    choices, step = library.select(event, pitch, velocity)
                    group = (voice, choices)
                elif orchestral:
                    choices, step = percussion.select(event, pitch, velocity, n, shake_index)
                    if voice == "shaker" and style in (None, "shake"):
                        # Direction follows time, even across velocity layers.
                        shake_index += 1
                    group = (voice, choices)
                elif index in voicings:
                    # The picking bank rotates each string's velocity layer separately.
                    group = None
                elif voice == "harp" and style:
                    group = (voice, style, event.get("direction", "up"))
                elif voice == "piano" and style:
                    group = (voice, style, event.get("line"), event.get("direction", "up"), event.get("action"))
                elif style in bass.ARTICULATIONS:
                    key, choices = bass.zone(event, pitch, unit, n, velocity)
                    group = (style, choices)
                elif style in electric.ARTICULATIONS:
                    key, delta = electric.sounding_midi(event, pitch, unit, n)
                    group = (voice, style, key, delta, event.get("string"))
                else:
                    group = (voice, event.get("piece", pitch), style)
                if group is not None:
                    take = takes.get(group, 0)
                    takes[group] = take+1
            if orchestral:
                name = choices[take % len(choices)]
                if library:
                    # Some SFZ regions shorten the voice's default release.
                    if "release" not in event and "release" in library.catalog()[name]:
                        tail = min(tail, round(RATE*library.catalog()[name]["release"]))
                    step, n, tail = library.plan(name, step, n, tail, "duration" in event)
                else:
                    n, tail = percussion.limits(name, step, n, tail, "duration" in event)
                if voice == "orchestral_triangle" and triangle_stops and style in (None, "open", "roll"):
                    # Gripping the triangle stops any earlier ringing, even across a loop.
                    stop = min((t for t in triangle_stops if t > offset),
                               default=min(triangle_stops)+frames if loop else frames)
                    n = min(n, stop-offset)
                    tail = min(tail, stop-offset-n)
            elif kit:
                piece = event["piece"]
                if piece.endswith("_hat"):
                    # Choke at the next hat strike, including the first of the next pass.
                    following = min((t for t in hats if t > offset),
                                    default=min(hats)+frames if loop else frames)
                    n = min(n, following-offset)
                samples = drum(piece, velocity, take, n, flam_ms=event.get("flam_ms"),
                               extend="duration" in event, used=drum_takes)
                n = len(samples)
            elif voice == "marimba" and style and "duration" not in event:
                tail = 0
            elif index in voicings:
                budget -= (n+tail)*(len(voicings[index])-1)
            elif voice == "harp" and style in harp.ONE_SHOTS:
                if "pitches" in event:
                    budget -= (n+tail)*(len(event["pitches"])-1)
                else:
                    n = min(n, harp.ONE_SHOTS[style])
                    tail = 0
            elif voice == "piano":
                limit = 2*frames+12*RATE if loop else frames-offset
                if style == "sustain_pedal":
                    tail = min(2*RATE, max(0, limit-n)) if event.get("pedal_noise", 1) else 0
                elif style in piano.ONE_SHOTS:
                    n = min(n, piano.ONE_SHOTS[style])
                    tail = 0
                else:
                    spans = piano.windows(pedals.get(event.get("line"), ()), offset, n)
                    if spans:
                        budget -= max(0, spans[-1][1]-n)
            budget -= n + tail
            if index in outgoing:
                budget -= outgoing[index].overlap
            if budget < 0:
                raise ValueError("Exceeded 1800 seconds of combined voices")
            used = None
            if synth_vocal:
                end = hz(event.get("end_pitch", pitch))
                make = partial(vocals.play, event, pitch, end, n, tail, velocity, attack, seed)
            elif library:
                make = partial(library.stroke, name, step, velocity, n, tail, attack, library_takes[library])
            elif orchestral:
                make = partial(percussion.stroke, name, step, velocity, n, tail, attack,
                               "duration" in event, percussion_takes)
            elif note:
                make = partial(note.play, n, tail, velocity, attack)
            elif voice == "marimba" and style:
                make = partial(marimba.stroke, event, pitch, velocity, n, tail, attack,
                               marimba_takes, marimba_adaptations)
            elif index in voicings:
                chosen = picking.reserve(event, voicings[index], velocity, takes)
                make = partial(picking.play, event, voicings[index], velocity, n, tail, attack, chosen,
                               picking_takes, unit, recorded)
            elif voice == "harp" and style:
                make = partial(harp.gesture, event, pitch, velocity, take, n, tail, attack, unit,
                               harp_takes, harp_adaptations)
            elif voice == "piano" and style:
                make = partial(piano.gesture, event, pitch, velocity, take, n, limit, piano_takes)
            elif voice == "piano" and (spans or event.get("key_release")):
                level = event.get("key_release", .55)
                make = partial(piano.note, pitch, velocity, n, tail, attack, spans, level, limit, piano_takes)
            elif voice == "strings" and style == "legato":
                make = partial(bowed.legato, pitch, velocity, n, tail, attack, incoming.get(index, 0),
                               outgoing.get(index), string_takes)
            elif voice == "strings" and style in bowed.ARTICULATIONS:
                make = partial(bowed.stroke, style, pitch, velocity, n, tail, attack, take, string_takes)
            elif voice in winds.WINDS and style == "legato":
                make = partial(winds.legato, voice, pitch, velocity, n, tail, attack, incoming.get(index, 0),
                               outgoing.get(index), wind_takes, wind_adaptations)
            elif voice in winds.WINDS and style in winds.ARTICULATIONS:
                make = partial(winds.stroke, voice, style, pitch, velocity, n, tail, attack, take,
                               wind_takes, wind_adaptations)
            elif acoustic and style in bass.ARTICULATIONS:
                name = choices[take % len(choices)]
                make = partial(bass.play_take, name, key, velocity, n, tail, attack)
                if bass_takes is not None:
                    bass_takes.add(name)
            elif acoustic and style in electric.ARTICULATIONS:
                release_at = None
                if "bend_release_at" in event:
                    release_at = round(number(event, "bend_release_at", 0, event["duration"])*unit*RATE)
                make = partial(electric.play_take, style, key, delta, event.get("string"), velocity,
                               n, tail, attack, take, event.get("vibrato_cents", 0),
                               release_at, vibrato_hz=event.get("vibrato_hz", 5.65),
                               vibrato_delay_ms=event.get("vibrato_delay_ms"),
                               pinch_partial=event.get("pinch_partial"))
                used = electric_takes
            elif "string" in event:
                make = partial(render_phrase, event, unit, n, tail, velocity, attack, recorded)
                if sampled is not None:
                    sampled.add(voice)
            elif "articulation" in event:
                make = partial(pinch, voice, pitch, velocity, n, tail, attack, take, event, unit)
                used = harmonics
            elif acoustic:
                make = partial(play, voice, pitch, velocity, n, tail, attack, take, event.get("muted", False))
                if sampled is not None:
                    sampled.add(voice)
            else:
                if not kit:
                    # Noise continues one random sequence from event to event.
                    samples = synth(voice, n, pitch, hz(event.get("end_pitch", pitch)), attack, rng)[:, None]
                make = partial(np.asarray, samples)
            contact = None
            if voice == "electric_guitar" and (event.get("pick_contact") or event.get("pickup_texture")):
                contact = takes.get("pick_contact", 0)
                takes["pick_contact"] = contact+1
            pedal = partial(guitar_tone, event, n, velocity, unit, contact, picking_takes,
                            index in voicings) if voice == "electric_guitar" else None
            out, buses = stem(index)
            if routes[index] is not None:
                # A part with effects is summed on a bus of its own first.
                route = id(routes[index])
                if route not in buses:
                    buses[route] = routes[index], np.zeros((frames, 2))
                out = buses[route][1]
            level = gain * np.array([math.cos(pan), math.sin(pan)])
            band.play(partial(sound_note, make, used, pedal, level), n+tail, out, offset, sources[index])
        except ValueError as exc:
            # An earlier note that cannot be sounded is reported first.
            band.settle()
            raise ValueError(f"events[{sources[index]}]: {exc}") from exc
        band.settle(40*RATE)
    band.settle()
    heard = np.zeros((frames, 2)) if split and room else None
    from .effects import apply
    # A chain works on several copies of its bus. Two at a time keep the peak memory in bounds.
    with ThreadPoolExecutor(min(2, workers())) as pool:
        treated = {id(bus): pool.submit(apply, bus, effects, unit, loop)
                   for _, buses in stems.values() for effects, bus in buses.values()}
        for dry, buses in stems.values():
            send = dry.copy() if buses else None
            for effects, bus in buses.values():
                treated[id(bus)].result()
                dry += bus
                send += bus*effects.get("reverb_send", 1)
            if heard is not None:
                heard += dry if send is None else send
            elif room:
                add_room(dry, room, loop, decay, send)
    if split:
        out = {name: dry for name, (dry, _) in stems.items()}
        if room:
            # One reverb return for all stems, as on a mixing desk.
            out[None] = np.zeros((frames, 2))
            add_room(out[None], room, loop, decay, heard)
        return out
    if soft_clip:
        np.tanh(mix*soft_clip, out=mix)
    return mix


def perform(project, path, *, base_dir=".", split=None):
    """Mix the score for the file at `path` without writing it.

    Returns the mix (or the stems named by `split`), the report of the
    recordings it used and the credits they require.
    """
    recorded = set()
    sampled = set()
    harmonics = set()
    electric_takes = set()
    picking_takes = set()
    bass_takes = set()
    drum_takes = set()
    percussion_takes = set()
    library_takes = {bank.name+"_takes": set() for bank in SAMPLE_BANKS}
    string_takes = set()
    wind_takes, wind_adaptations = set(), set()
    piano_takes = set()
    harp_takes, harp_adaptations = set(), set()
    marimba_takes, marimba_adaptations = set(), set()
    mix = mix_project(project, recorded, harmonics, electric_takes, bass_takes, drum_takes, string_takes,
                      wind_takes=wind_takes, wind_adaptations=wind_adaptations, piano_takes=piano_takes,
                      harp_takes=harp_takes, harp_adaptations=harp_adaptations,
                      marimba_takes=marimba_takes, marimba_adaptations=marimba_adaptations,
                      percussion_takes=percussion_takes, picking_takes=picking_takes, sampled=sampled,
                      **library_takes,
                      base_dir=base_dir, output=path, split=split)
    from .parts import expand
    from .sampler import sample_spec
    project = expand(project)[0]
    report = {"loop": project["kind"] == "bgm"}
    names = {e["sample"] for e in project["events"] if e["voice"] == "sampler"}
    if names or project.get("samples"):
        specs = project.get("samples", {})
        report["samples"] = {name: sample_spec(specs, name).copy() for name in sorted(names)}
    for field, used in library_takes.items():
        if used:
            report[field] = sorted(used)
            report["credits"] = str(BANKS/"CREDITS.txt")
    if percussion_takes:
        report["percussion_takes"] = sorted(percussion_takes)
        report["credits"] = str(BANKS/"CREDITS.txt")
        attributions = [percussion.recordings().get(key, {}).get("attribution")
                        for key in report["percussion_takes"]]
        if any(attributions):
            report["percussion_attributions"] = [text for text in attributions if text]
    if marimba_takes:
        report["marimba_takes"] = sorted(marimba_takes)
        report["marimba_adaptations"] = sorted(marimba_adaptations)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if harp_takes:
        report["harp_takes"] = sorted(harp_takes)
        report["harp_adaptations"] = sorted(harp_adaptations)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if piano_takes:
        report["piano_takes"] = sorted(piano_takes)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if wind_takes:
        report["wind_takes"] = sorted(wind_takes)
        report["wind_adaptations"] = sorted(wind_adaptations)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if string_takes:
        report["string_takes"] = sorted(string_takes)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if drum_takes:
        report["drum_takes"] = sorted(drum_takes)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if bass_takes:
        report["bass_takes"] = sorted(bass_takes)
        report["credits"] = str(BANKS/"CREDITS.txt")
    if electric_takes:
        report["electric_takes"] = sorted(electric_takes)
    if picking_takes:
        report["picking_takes"] = sorted(picking_takes)
    if harmonics:
        report["harmonic_takes"] = sorted(harmonics)
    if recorded or harmonics or any(e["voice"] == "electric_guitar" for e in project["events"]):
        report["credits"] = str(BANKS/"CREDITS.txt")
        report["transition_takes"] = sorted(recorded)
        adaptations = {
            f"{e['voice']}: {m['technique']} from electric_guitar"
            for e in project["events"] for m in e.get("moves", [])
            if e["voice"] == "acoustic_guitar" or
            (e["voice"].endswith("_bass") and m["technique"] == "pull_off")
        }
        if any(m["technique"] == "tap" for e in project["events"] for m in e.get("moves", [])):
            adaptations.add("electric_guitar: tap from hammer_on with modeled fret contact")
        report["adaptations"] = sorted(adaptations)
    return mix, report, licenses.attributions(report, sampled)


def render(project, path, *, base_dir=".", cc0_only=False):
    """Write the WAV and report what it contains.

    Recordings that require attribution are listed in the report and in a
    credits file beside the WAV. With cc0_only such a score is refused and
    nothing is written.
    """
    mix, report, credits = perform(project, path, base_dir=base_dir)
    peak = number(project, "peak_db", -60, 0, -1)
    if credits and cc0_only:
        raise ValueError(licenses.refusal(credits))
    return deliver(mix, path, peak, report, credits)


def deliver(mix, path, peak, report, credits):
    """Write the mix and its credits file, and complete the report."""
    report = {**export(mix, path, peak), **report, "attribution_required": bool(credits)}
    sidecar = credits_path(path)
    if credits:
        report["attributions"] = [item["text"] for item in credits]
        report["licenses"] = sorted({item["license"] for item in credits})
        sidecar.write_text(licenses.credits_text(Path(path).name, credits), encoding="utf8")
        report["credits_file"] = str(sidecar.resolve())
    elif sidecar.is_file() and sidecar.read_text(encoding="utf8", errors="replace").startswith(licenses.HEADER):
        # The same output no longer contains the recordings an earlier render credited.
        sidecar.unlink()
    return report


def credits_path(path):
    path = Path(path)
    return path.with_name(path.stem+".credits.txt")
