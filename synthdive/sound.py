"""Plan individual OpenAI Sound calls for a Codex agent, without network access."""
from itertools import product
from pathlib import Path
import json

from .engine import fields, hz, number
from .parts import key, name


DYNAMICS = {
    "soft": "pianissimo, very gentle contact and a mellow rounded attack",
    "medium": "mezzo forte, even natural attack and a full warm body",
    "hard": "forte, emphatic physical attack with bright upper partials and bite",
}
TECHNIQUES = {
    "normal": "ordinary natural playing technique",
    "pluck": "pluck one string or tine with the thumb, then let it ring",
    "pick": "pick one string and let it ring freely",
    "palm_mute": "rest the picking hand at the bridge, tight palm-muted staccato chug with rapid damping",
    "arco": "one smooth sustained bow stroke with steady pressure",
    "pizzicato": "finger-pluck a single string without the bow, short woody attack and natural decay",
}


def _choices(recipe, field, default):
    values = recipe.get(field, default)
    if (not isinstance(values, list) or not values or
            not all(isinstance(v, str) and v.strip() for v in values) or len(set(values)) != len(values)):
        raise ValueError(f"{field} must be a non-empty list of unique names")
    return values


def sound_plan(recipe):
    """One independent Sound generation per note, articulation, dynamic and take."""
    fields(recipe, "instrument notes articulations dynamics round_robin seconds seed")
    instrument = recipe.get("instrument")
    if not isinstance(instrument, str) or not instrument.strip():
        raise ValueError("instrument must describe the source instrument")
    notes = _choices(recipe, "notes", None)
    if any(not 12 <= key(n) <= 119 for n in notes) or len(set(map(key, notes))) != len(notes):
        raise ValueError("Use distinct notes from C0 to B8")
    styles = recipe.get("articulations", ["normal"])
    if isinstance(styles, dict):
        if not styles or not all(isinstance(k, str) and k.strip() and isinstance(v, str) and v.strip()
                                 for k, v in styles.items()):
            raise ValueError("Use articulation names and non-empty playing instructions")
    else:
        styles = _choices(recipe, "articulations", ["normal"])
        if any(s not in TECHNIQUES for s in styles):
            raise ValueError("Unknown articulation. Supply a mapping of names to playing instructions")
        styles = {s: TECHNIQUES[s] for s in styles}
    dynamics = _choices(recipe, "dynamics", ["medium"])
    if any(d not in DYNAMICS for d in dynamics):
        raise ValueError("dynamics must use soft, medium or hard")
    count = number(recipe, "round_robin", 1, 32, 1)
    seed = number(recipe, "seed", 0, 2**32-1, 0)
    # The local sampler reads up to 60 seconds per WAV region.
    seconds = number(recipe, "seconds", .1, 60, 2.5)
    if type(count) is not int or type(seed) is not int or round(seconds, 1) != seconds:
        raise ValueError("Use integer round_robin and seed, and seconds in tenths")
    if len(notes)*len(styles)*len(dynamics)*count > 4096:
        raise ValueError("Split plans larger than 4096 takes")
    takes = []
    for style, note, dynamic, take in product(styles, notes, dynamics, range(count)):
        pitch = name(key(note))
        description = (
            f"Isolated studio instrument one-shot. {instrument}. ONE single {pitch} note "
            f"({hz(pitch):.2f} Hz), performed {DYNAMICS[dynamic]}. Technique: {styles[style]}. "
            "One attack near the start. Hold a stable pitch and let the sound decay into silence. "
            "Centered close dry microphone, quiet room, no accompaniment, no chord, no other notes, "
            "no echo or voice."
        )
        request = dict(caption=dict(description=description, instruments=[instrument]),
                       seconds=seconds, seed=seed+len(takes))
        takes.append(dict(file=f"takes/{len(takes)+1:04}.wav", note=pitch, articulation=style,
                          dynamic=dynamic, take=take+1, request=request))
    return dict(instrument=instrument, takes=takes)


def write_plan(recipe, output):
    recipe, output = Path(recipe), Path(output)
    if output.suffix.lower() != ".json":
        raise ValueError("Expected a .json plan")
    plan = sound_plan(json.loads(recipe.read_text(encoding="utf8")))
    output.parent.mkdir(parents=True, exist_ok=True)
    for take in plan["takes"]:
        path = output.parent/take["file"]
        if path.exists() or path.with_suffix(".dat").exists():
            raise ValueError(f"Take already exists. Use a fresh plan folder: {path}")
    (output.parent/"takes").mkdir(exist_ok=True)
    with output.open("x", encoding="utf8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return dict(plan=str(output.resolve()), requests=len(plan["takes"]),
                seconds=round(sum(t["request"]["seconds"] for t in plan["takes"]), 1))
