"""Parts: an event names a stack of voices, each with its own range, shift, level and position."""
import math

from . import vocals
from .effects import validate
from .engine import LIBRARIES, fields, hz, number
from .frets import fret_pitch, string_id
from .harmonics import PINCH_RANGES
from .instruments import FRETTED, PROGRAMS
from .orchestral_percussion import GLOCK_RANGES, UNPITCHED, glock_sweep, triangle_alias

NAMES = "C C# D D# E F F# G G# A A# B".split()
DEFAULTS = ("release", "attack", "piece", "articulation", "muted", "drive", "line", "sample", "mode",
            "nonghyeon", "pluck_response", "key_release", "pedal_noise", "action", "direction", "speed", "spread",
            "gap_ms", "include_octave", "strum_ms", "formant_shift", "breath")
LAYER = "voice note_limit velocity_limit octave transpose gain pan velocity_offset round_robin " + " ".join(DEFAULTS)


def layer(voice, gain=1, pan=0, **more):
    return dict(voice=voice, gain=gain, pan=pan, **more)


# name: (category, layers). The written pitch is the top line; gains are relative to the first layer.
PARTS = {
    "violins_octaves": ("Strings", [layer("strings", 1, -.26, release=.5),
                                    layer("strings", .8, .14, octave=-1, release=.5)]),
    "string_bass": ("Strings", [layer("pizzicato", 1, .34), layer("strings", .55, .34, release=.4)]),
    "horn_cellos": ("Brass", [layer("horn", 1, -.15), layer("strings", .65, .14, release=.5)]),
    "trumpet_violins": ("Brass", [layer("trumpet", 1, .16), layer("strings", .78, -.26, release=.3)]),
    "tuba_basses": ("Brass", [layer("tuba", 1, .4), layer("strings", .85, .34, release=.4)]),
    "flute_oboe": ("Woodwind", [layer("oboe", 1, .06), layer("flute", .75, -.1)]),
    "flute_clarinet_octaves": ("Woodwind", [layer("flute", 1, -.1), layer("clarinet", 1, .02, octave=-1)]),
    "bassoon_cellos": ("Woodwind", [layer("bassoon", 1, .12), layer("strings", 1.2, .34, release=.5)]),
    "violins_flute": ("Ensemble", [layer("strings", 1, -.26, release=.5), layer("flute", .6, -.1)]),
    "choir_octaves": ("Ensemble", [
        layer("choir_soprano", 1, -.34, note_limit=["F4", "A5"]),
        layer("choir_alto", .91, .32, octave=-1, note_limit=["F4", "A5"]),
        layer("choir_tenor", .94, -.18, octave=-1, note_limit=["F4", "A5"]),
        layer("choir_bass", 1.22, .14, octave=-2, note_limit=["F4", "A5"])]),
    "violins_woodwinds": ("Ensemble", [layer("strings", 1, -.26, release=.3), layer("oboe", .6, .06),
                                       layer("flute", .7, -.1, octave=1)]),
    "tutti_melody": ("Ensemble", [layer("strings", 1, -.26, release=.3), layer("trumpet", .85, .16),
                                  layer("flute", .45, -.1), layer("horn", .76, -.15, octave=-1)]),
    "orchestral_run": ("Ensemble", [layer("strings", 1, -.26, release=.12), layer("flute", .5, -.1, release=.1),
                                    layer("clarinet", .5, .02, octave=-1, release=.1)]),
    "flute_piano": ("Keys", [layer("flute", 1, -.2, release=.35),
                             layer("piano", 1.2, .1, velocity_offset=-10, release=1.6)]),
    # A split: bass below C3, piano from C3 up.
    "bass_piano_split": ("Keys", [layer("finger_bass", 1, 0, note_limit=["D1", "B2"]),
                                  layer("piano", .6, 0, note_limit=["C3", "G7"])]),
    "tx81z_split": ("Keys", [layer("tx81z_clavisynth", note_limit=["C2", "B2"]),
                             layer("tx81z_fm_piano", .62, -.23, note_limit=["C3", "C7"]),
                             layer("tx81z_piano_1", .76, .23, note_limit=["C3", "C7"])]),
    # A new bass registration from the two TX81Z through EA-1 recordings.
    "tx81z_bass": ("Keys", [layer("tx81z_init_ea1", .88, note_limit=["C1", "C4"], release=.13),
                            layer("tx81z_dirty_grand", .5, note_limit=["C1", "C4"], release=.09)]),
    # The bass drum joins only on accents.
    "timpani_accent": ("Percussion", [layer("timpani", 1, -.1, release=.8),
                                      layer("drums", 1.3, 0, piece="kick", velocity_limit=[100, 127])]),
}


def key(pitch):
    return round(69 + 12*math.log2(hz(pitch)/440))


def name(midi):
    return NAMES[midi % 12] + str(midi//12 - 1)


def shifted(pitch, semitones):
    if not semitones:
        return pitch
    midi = key(pitch) + semitones
    # Note names cover C0 to B8; outside that a frequency reaches the engine's own range check.
    if isinstance(pitch, str) and 12 <= midi <= 119:
        return name(midi)
    return hz(pitch) * 2**(semitones/12)


def compile_part(layers):
    if not isinstance(layers, list) or not layers:
        raise ValueError("layers must be a non-empty list")
    out = []
    for i, source in enumerate(layers):
        try:
            fields(source, LAYER)
            voice = source.get("voice")
            if not isinstance(voice, str):
                raise ValueError("voice is required")
            rotation = source.get("round_robin")
            if "round_robin" in source:
                if (voice != "sampler" or "sample" in source or not isinstance(rotation, list) or
                        not rotation or not all(isinstance(s, str) and s.strip() for s in rotation) or
                        len(set(rotation)) != len(rotation)):
                    raise ValueError("round_robin requires distinct sampler names and replaces sample")
            shift = 12*number(source, "octave", -3, 3, 0) + number(source, "transpose", -11, 11, 0)
            if type(shift) is not int:
                raise ValueError("octave and transpose must be integers")
            note = source.get("note_limit", [15, 8000])
            velocity = source.get("velocity_limit", [1, 127])
            for pair in (note, velocity):
                if not isinstance(pair, list) or len(pair) != 2:
                    raise ValueError("note_limit and velocity_limit must be [low, high]")
            low, high = key(note[0]), key(note[1])
            soft, loud = (number({"velocity_limit": v}, "velocity_limit", 1, 127) for v in velocity)
            if low > high or soft > loud:
                raise ValueError("a limit must be [low, high] with low <= high")
            # A layer never plays outside its instrument's range.
            ranges = {}
            if voice in PINCH_RANGES:
                # Pinches specify the audible partial, which can be above the
                # highest fretted note. Still respect the written split.
                bottom, top = PINCH_RANGES[voice]
                ranges["pinch_harmonic"] = (max(low, bottom-shift), min(high, top-shift))
            limits = vocals.RANGES.get(voice, PROGRAMS.get(voice))
            if limits and voice != "glockenspiel":
                bottom, top = limits[:2]
                low, high = max(low, bottom-shift), min(high, top-shift)
            offset = number(source, "velocity_offset", -126, 126, 0)
            if type(offset) is not int:
                raise ValueError("velocity_offset must be an integer")
            out.append(dict(voice=voice, shift=shift, low=low, high=high, soft=soft, loud=loud, offset=offset,
                            articulation_ranges=ranges, rotation=rotation,
                            gain=number(source, "gain", 0, 4, 1), pan=number(source, "pan", -1, 1, 0),
                            defaults={k: source[k] for k in DEFAULTS if k in source}))
        except ValueError as exc:
            raise ValueError(f"layers[{i}]: {exc}") from exc
    return out


def expand(project):
    """Replace each part event by one event per sounding layer.

    Returns the project to mix and, for every event in it, the index of the event it came from
    and the effects of its part (None without effects; events of one part share one object).
    """
    events = project.get("events") if isinstance(project, dict) else None
    if not isinstance(events, list):
        return project, [], []
    custom = project.get("parts", {})
    if "parts" not in project and not any(isinstance(e, dict) and "part" in e for e in events):
        return project, list(range(len(events))), [None]*len(events)
    if not isinstance(custom, dict):
        raise ValueError("parts must be an object of part names")
    compiled, effects = {}, {}
    for part, definition in custom.items():
        try:
            fields(definition, "layers category effects")
            # A built-in part may be named with effects alone; it keeps its layers.
            layers = definition["layers"] if "layers" in definition or part not in PARTS else PARTS[part][1]
            compiled[part] = compile_part(layers)
            if "effects" in definition and definition["effects"] != {}:
                try:
                    # The engine keys buses by identity. Two parts may reuse the
                    # same Python settings without sharing a nonlinear insert.
                    effects[part] = validate(definition["effects"]).copy()
                except ValueError as exc:
                    raise ValueError(f"effects: {exc}") from exc
        except ValueError as exc:
            raise ValueError(f"parts.{part}: {exc}") from exc
    out, sources, routes = [], [], []
    rotations = {}
    for index, event in enumerate(events):
        if not isinstance(event, dict) or "part" not in event:
            out.append(event)
            sources.append(index)
            routes.append(None)
            continue
        try:
            part = event["part"]
            if "voice" in event:
                raise ValueError("use part or voice, not both")
            if not isinstance(part, str) or part not in compiled and part not in PARTS:
                raise ValueError(f"part must be one of {tuple(custom) + tuple(PARTS)}")
            if part not in compiled:
                compiled[part] = compile_part(PARTS[part][1])
            pitch = event.get("pitch", 440)
            note = key(pitch)
            velocity = number(event, "velocity", 1, 127, 80)
            if type(velocity) is not int:
                raise ValueError("velocity must be an integer")
            gain = number(event, "gain", 0, 4, 1)
            pan = number(event, "pan", -1, 1, 0)
            count = len(out)
            for layer_index, one in enumerate(compiled[part]):
                voice = one["voice"]
                library = LIBRARIES.get(voice)
                written = note
                if voice in FRETTED and "string" in event:
                    fretted = dict(event, voice=voice)
                    string_id(fretted)
                    written = fret_pitch(fretted, event.get("fret"))
                low, high = one["low"], one["high"]
                style = event.get("articulation", one["defaults"].get("articulation"))
                if isinstance(style, str):
                    low, high = one["articulation_ranges"].get(style, (low, high))
                if not (low <= written <= high and one["soft"] <= velocity <= one["loud"]):
                    continue
                new = {**one["defaults"], **{k: v for k, v in event.items() if k != "part"}, "voice": voice,
                       "gain": gain*one["gain"], "pan": max(-1, min(1, pan + one["pan"])),
                       "velocity": max(1, min(127, velocity + one["offset"]))}
                if voice == "drums":
                    for field in ("pitch", "end_pitch", "attack", "release"):
                        new.pop(field, None)
                elif voice in UNPITCHED or (library and voice not in library.pitched) or triangle_alias(new) or glock_sweep(new):
                    # A pitch may select a layer, but the percussion is unpitched.
                    new.pop("pitch", None)
                    new.pop("end_pitch", None)
                elif voice == "sampler" and "pitch" not in event:
                    # Untuned loops can be layered without triggering root detection.
                    if one["shift"]:
                        new["transpose"] = one["shift"]
                elif voice in FRETTED and "pitch" not in event and (
                        "string" in event or new.get("articulation") in ("picking", "ghost_note", "power_chord")):
                    if one["shift"]:
                        raise ValueError("transposing a fretted layer requires pitch")
                else:
                    if library:
                        library.validate(new)
                        style = new.get("articulation", library.pitched[voice][0])
                        low, high = library.limits_for(voice, style)
                        if not low <= note+one["shift"] <= high:
                            continue
                    # Event overrides can switch a glock layer between pitched bars and a sweep.
                    if voice == "glockenspiel":
                        low, high = GLOCK_RANGES[new.get("articulation", "hit")]
                        if not low <= note+one["shift"] <= high:
                            continue
                    if voice == "harp" and isinstance(event.get("pitches"), list):
                        new["pitches"] = [shifted(p, one["shift"]) for p in event["pitches"]]
                    if voice not in ("piano", "harp", "marimba") or "pitch" in event or "articulation" not in new:
                        new["pitch"] = shifted(pitch, one["shift"])
                    if "end_pitch" in event:
                        new["end_pitch"] = shifted(event["end_pitch"], one["shift"])
                    if voice not in PROGRAMS and voice not in vocals.RANGES and not library and voice != "sampler":
                        # Basic synth voices have no dynamics or release of their own.
                        del new["velocity"]
                        new.pop("release", None)
                if one["rotation"]:
                    if "sample" in event:
                        raise ValueError("cannot override sample on a round_robin layer")
                    group = rotations.setdefault((part, layer_index, written), [])
                    group.append((number(event, "at", 0, 600, 0), new))
                out.append(new)
                sources.append(index)
                routes.append(effects.get(part))
            if len(out) == count:
                raise ValueError(f"no layer of part {part} plays pitch {pitch} at velocity {velocity}")
        except ValueError as exc:
            raise ValueError(f"events[{index}]: {exc}") from exc
    # Choose takes in playback order, retaining the original event order for routing and errors.
    for (part, layer_index, _), group in rotations.items():
        names = compiled[part][layer_index]["rotation"]
        for i, (_, new) in enumerate(sorted(group, key=lambda pair: pair[0])):
            new["sample"] = names[i % len(names)]
    return {**{k: v for k, v in project.items() if k != "parts"}, "events": out}, sources, routes


def catalog():
    """Built-in parts for `synthdive list`: category, written ranges, and each layer with its own range."""
    out = {}
    for part, (category, layers) in PARTS.items():
        ranges = [[name(one["low"]), name(one["high"])] if one["voice"] != "drums" else None
                  for one in compile_part(layers)]
        lows, highs = zip(*((key(r[0]), key(r[1])) for r in ranges if r))
        # full: where every pitched layer sounds; a split has no such range.
        out[part] = dict(category=category, range=[name(min(lows)), name(max(highs))],
                         full=[name(max(lows)), name(min(highs))] if max(lows) <= min(highs) else None,
                         layers=[{**one, **({"range": r} if r else {})} for one, r in zip(layers, ranges)])
    return out
