"""Editable electric guitar tones for preset scores and recorded DI samples."""
from copy import deepcopy

from . import pedals

TONES = {
    "dry": [],
    **{kind: [dict(type=kind)] for kind in pedals.PARAMETERS},
    "jpop_clean": [
        dict(type="amp", gain=2.1, level_db=-11.7),
        dict(type="chorus", rate_hz=.86, depth=.24, spread=.72, mix=.19),
        dict(type="reverb", style="room", decay=.55, mix=.085),
    ],
    "britpop_rhythm": [
        dict(type="amp", gain=4.4, level_db=-15.7),
        dict(type="chorus", rate_hz=.41, depth=.26, spread=.73, mix=.21),
        dict(type="reverb", style="room", decay=1.37, mix=.14),
    ],
    "britpop_lead": [
        dict(type="overdrive", drive=.18, tone=.44, mix=.12),
        dict(type="amp", gain=6.3, level_db=-15.7),
        dict(type="delay", ms=113, feedback=.12, mix=.14),
        dict(type="reverb", style="plate", decay=1.67, tone=.42, mix=.16),
    ],
    "jrock_stack": [
        dict(type="overdrive", drive=.38, tone=.45, mix=.21),
        dict(type="amp", cabinet="closed_4x12", gain=19, level_db=-13.4),
        dict(type="reverb", style="room", decay=.42, mix=.09),
    ],
    "jrock_solo": [
        dict(type="amp", gain=24, level_db=-15.6),
        dict(type="delay", ms=22, feedback=.02, mix=.075),
        dict(type="delay", mode="ping_pong", time=.75, feedback=.26, mix=.134),
        dict(type="reverb", style="plate", decay=1.38, predelay_ms=16, tone=.40, mix=.175),
    ],
    "britrock_rhythm": [
        dict(type="overdrive", drive=.38, tone=.45, mix=.29),
        dict(type="amp", gain=15, level_db=-13.2, cabinet="vintage_2x12"),
        dict(type="reverb", style="room", decay=.52, mix=.09),
    ],
    "britrock_lead": [
        dict(type="amp", gain=23, level_db=-14.7),
        dict(type="delay", ms=22, feedback=.02, mix=.075),
        dict(type="delay", mode="ping_pong", time=.75, feedback=.26, mix=.17),
        dict(type="reverb", style="plate", decay=1.38, predelay_ms=16, tone=.40, mix=.175),
    ],
    "studio_lead": [
        dict(type="overdrive", drive=.36, tone=.64, mix=.32),
        dict(type="amp", gain=23, level_db=-16),
        dict(type="delay", mode="ping_pong", time=.75, feedback=.29, mix=.16),
        dict(type="reverb", style="plate", decay=1.38, predelay_ms=21, mix=.13),
    ],
    "studio_rhythm": [
        dict(type="overdrive", drive=.41, tone=.58, mix=.38),
        dict(type="amp", gain=17, level_db=-16.5),
        dict(type="reverb", style="room", decay=.65, mix=.085),
    ],
    "jrock_rhythm": [
        dict(type="overdrive", drive=.37, tone=.53, mix=.32),
        dict(type="amp", cabinet="closed_4x12", gain=24, level_db=-15),
        dict(type="reverb", style="room", decay=.51, mix=.06),
    ],
    "jrock_lead": [
        dict(type="overdrive", drive=.30, tone=.42, mix=.23),
        dict(type="amp", cabinet="closed_4x12", gain=16, level_db=-14),
        dict(type="delay", mode="ping_pong", time=.75, feedback=.23, mix=.14),
        dict(type="reverb", style="plate", decay=1.18, predelay_ms=24, tone=.42, mix=.115),
    ],
    "studio_blues": [
        dict(type="amp", gain=8, level_db=-12),
        dict(type="delay", ms=96, feedback=.08, mix=.09),
        dict(type="reverb", style="room", decay=1.1, mix=.12),
    ],
    "studio_clean": [
        dict(type="amp", gain=3.7, level_db=-10),
        dict(type="chorus", period=8, depth=.28, mix=.12),
        dict(type="reverb", style="plate", decay=1.86, mix=.17),
    ],
    "studio_funk": [
        dict(type="amp", gain=4, level_db=-12),
        dict(type="reverb", style="room", decay=.42, mix=.07),
    ],
    "singing_lead": [
        dict(type="overdrive", drive=.79, tone=.66, level_db=1.2),
        dict(type="delay", mode="ping_pong", time=.75, feedback=.32, mix=.2),
        dict(type="reverb", style="plate", decay=1.85, predelay_ms=23, mix=.12),
    ],
    "phase_crunch": [
        dict(type="phaser", period=8, depth=.89, feedback=.56, spread=.22),
        dict(type="overdrive", drive=.56, tone=.56),
        dict(type="reverb", style="room", decay=.68, mix=.08),
    ],
    "touch_funk": [
        dict(type="wah", mode="touch", sensitivity=6, q=4.3, low_hz=280, high_hz=2750),
        dict(type="overdrive", drive=.32, tone=.78, mix=.76),
        dict(type="delay", ms=92, feedback=.08, mix=.11),
    ],
    "rotary_clean": [
        dict(type="overdrive", drive=.29, tone=.68, level_db=2),
        dict(type="rotary", speed="fast", depth=.77, width=.85),
        dict(type="reverb", style="hall", decay=2.1, mix=.15),
    ],
    "surf_tremolo": [
        dict(type="overdrive", drive=.35, tone=.88, level_db=3),
        dict(type="tremolo", period=.5, depth=.68, spread=.17),
        dict(type="reverb", style="plate", decay=2.5, predelay_ms=8, mix=.27),
    ],
}


def set_tone(score, names, part=None, *, sample=False):
    """Replace only the selected preset part's drive and effects, in place."""
    if part and not names:
        raise ValueError("--fx-part requires --fx")
    if not names:
        return
    chain = [deepcopy(item) for name in names for item in TONES[name]]
    if "dry" in names and len(names) != 1:
        raise ValueError("use dry alone")
    parts = score.setdefault("parts", {})
    if part is None:
        part = next((name for name in ("lead", "guitars", "guitar")
                     if name in parts and all(layer["voice"] == "electric_guitar" for layer in parts[name]["layers"])), None)
    if part is None:
        voice = "sampler" if sample else "electric_guitar"
        raw = [e for e in score["events"] if e.get("voice") == voice]
        if not raw:
            raise ValueError("--fx needs an electric guitar preset or a recorded sample")
        part = "di" if sample else "guitar"
        parts[part] = dict(layers=[dict(voice=voice)])
        for event in raw:
            del event["voice"]
            event["part"] = part
    elif part not in parts or any(e["voice"] != "electric_guitar" for e in parts[part]["layers"]):
        raise ValueError("--fx-part must name an electric guitar part in this preset")
    for layer in parts[part]["layers"]:
        layer.pop("drive", None)
    for event in score["events"]:
        if event.get("part") == part:
            event.pop("drive", None)
    parts[part]["effects"] = dict(chain=chain, reverb_send=0)


# The two-track rhythm sound stays the same when the soloist joins.
GUITAR_TONES = {
    "pick_band": "studio_rhythm", "pick_solo": "studio_rhythm", "pick_riff": "studio_rhythm",
    "overdrive": "studio_rhythm", "britrock": "britrock_rhythm", "jrock": "jrock_stack",
    "blues": "studio_blues", "electric": "studio_lead", "afterglow": "studio_clean",
    "jpop": "jpop_clean", "britpop": "britpop_rhythm", "pocket": "studio_funk", "backbeat": "studio_funk",
}


def guitar_defaults(name, score):
    """Route generated guitars once, leaving saved scores and raw DI untouched."""
    if name not in GUITAR_TONES:
        return
    if name in ("overdrive", "britrock", "jrock"):
        # Power chords and chugs should not intermodulate with the top line.
        parts = score.setdefault("parts", {})
        for e in score["events"]:
            if e.get("voice") == "electric_guitar":
                backing = e.get("articulation") in ("power_chord", "palm_mute", "ghost_note")
                part = "guitars" if backing else "lead"
                parts.setdefault(part, dict(layers=[dict(voice="electric_guitar")]))
                e["part"] = part
                del e["voice"]
    parts = score.get("parts", {})
    if "guitars" in parts:
        set_tone(score, [GUITAR_TONES[name]], "guitars")
    if "lead" in parts and name != "jpop":
        lead = {"britpop": "britpop_lead", "jrock": "jrock_solo", "britrock": "britrock_lead"}.get(name, "studio_lead")
        set_tone(score, [lead], "lead")
    if not ("guitars" in parts or "lead" in parts):
        set_tone(score, [GUITAR_TONES[name]])
