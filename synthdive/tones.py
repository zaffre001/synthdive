"""Editable electric guitar tones for preset scores and recorded DI samples."""
from copy import deepcopy

from . import pedals

TONES = {
    "dry": [],
    **{kind: [dict(type=kind)] for kind in pedals.PARAMETERS},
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
        part = next((name for name in ("lead", "guitars") if name in parts), None)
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
