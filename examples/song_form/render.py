"""Run python3 -m examples.song_form.render to rebuild the local listening room."""
from copy import deepcopy
import json
from pathlib import Path
import wave

import numpy as np

from synthdive import preset, render
from synthdive.forms import BAND, FORMS, sections
from synthdive.presets import _bgm
from synthdive.tones import GUITAR_TONES, guitar_defaults, set_tone
from . import first_band, first_lead, first_signal

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"


def track(name, stem, score, plan=None):
    report = render(score, OUT / f"{stem}.wav")
    (OUT / f"{stem}.json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
    with wave.open(report["path"]) as wav:
        samples = np.frombuffer(wav.readframes(wav.getnframes()), "<i2")
    # 8 stereo RMS windows per beat, normalised for the display only.
    windows = np.array_split(samples, score["length"]*8)
    rms = np.array([np.sqrt(np.mean(w.astype(float)**2)) for w in windows])
    return dict(stem=stem, bpm=score["bpm"], bars=score["length"]//4,
                sections=sections(name, score["length"]//4) if plan is None else plan,
                peaks=np.rint(100*rms/rms.max()).tolist(),
                credits=report["attribution_required"], level=report["rms_dbfs"])


def isolated(score, *names):
    parts = {k: v for k, v in score["parts"].items() if k in names}
    return dict(score, room=0, parts=parts, events=[e for e in score["events"] if e.get("part") in parts])


def lead_only(score):
    return isolated(score, "lead", "answer")


def studio_tones(score):
    set_tone(score, ["studio_lead"], "lead")
    set_tone(score, ["studio_rhythm"], "guitars")


def earlier_song(name):
    """Preserve the old tone and fingering comparisons on their original timeline."""
    def take(suffix, score):
        return track(name, name+suffix, score, first_band.plan(name))

    score = first_band.original(name)
    variants = {}
    if name in GUITAR_TONES and name != "jpop":
        variants["before"] = take("-before", score)
        guitar_defaults(name, score)
        if name.endswith("rock"):
            studio_tones(score)
        else:
            set_tone(score, ["studio_clean"])
    if name.endswith("rock"):
        variants["straight"] = take("-amp", score)
        variants["straight"]["lead"] = take("-amp-lead", lead_only(score))
        first_lead.perform(score, name)
        variants["lead"] = take("-v1-lead", lead_only(score))
    return dict(take("-v1", score), **variants)


def band_takes(name, stem, score):
    """Render both amp settings from one performance, including isolated parts."""
    def take(prefix):
        result = track(name, prefix, score)
        result["lead"] = track(name, prefix+"-lead", lead_only(score))
        result["rhythm"] = track(name, prefix+"-rhythm", isolated(score, "guitars"))
        return result

    current = take(stem)
    score = deepcopy(score)
    if name == "jpop":
        set_tone(score, ["studio_clean"], "guitars")
    elif name == "britpop":
        set_tone(score, ["studio_clean"], "lead")
        set_tone(score, ["studio_rhythm"], "guitars")
    elif name == "jrock":
        set_tone(score, ["jrock_lead"], "lead")
        set_tone(score, ["jrock_rhythm"], "guitars")
    else:
        studio_tones(score)
    current["before"] = take(stem+"-studio")
    return current


def comparison(name, bars=None):
    stem = name if bars is None else f"{name}-{bars}"
    score = preset(name, bars=bars)
    if name in first_band.TEMPO and bars is None:
        current = band_takes(name, stem, score)
        if name == "jrock":
            previous = first_signal.score()
            studio_tones(previous)
            current["previous"] = track(name, stem+"-v2", previous, first_signal.PLAN)
            current["previous"]["lead"] = track(name, stem+"-v2-lead", lead_only(previous), first_signal.PLAN)
            current["original"] = earlier_song(name)
        else:
            current["previous"] = earlier_song(name)
        return current
    current = track(name, stem, score)
    if name in GUITAR_TONES:
        current["before"] = track(name, stem+"-before", _bgm(name, 0, None, bars))
    return current


def write_player(tracks):
    # A local listening session may include the outgoing charts and mixes.
    # Never substitute today's notes for an unavailable historical recording.
    for folder, key in (("r7", "last"), ("r8", "earlyTake"), ("r9", "beforeBends"),
                        ("r10", "priorTake")):
        history = OUT / folder / "tracks.json"
        if not history.is_file():
            continue
        for name, take in json.loads(history.read_text(encoding="utf8")).items():
            if name in tracks and (OUT / (take["stem"]+".wav")).is_file():
                tracks[name][key] = take
    template = (HERE / "player.html").read_text(encoding="utf8")
    (OUT / "index.html").write_text(template.replace("/*TRACKS*/", json.dumps(tracks)), encoding="utf8")


def main():
    OUT.mkdir(exist_ok=True)
    tracks = {}
    for name in FORMS:
        print(name, flush=True)
        tracks[name] = comparison(name)
        if name not in BAND:
            tracks[name]["clip"] = comparison(name, 8)
    write_player(tracks)


if __name__ == "__main__":
    main()
