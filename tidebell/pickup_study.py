"""Audition a hypothetical coin pickup against the existing village and battle music."""
import argparse
import json
from pathlib import Path

import numpy as np

from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.foley import hit
from .battle_v2 import save_preview
from .battle_v3 import score_and_audio
from .compose import ROOT, read


def pickup(part, contact):
    score = dict(kind="sfx", length=.8, seed=37, parts={"tidebell": part}, events=[
        dict(part="tidebell", pitch="A5", at=.016, duration=.10, gain=.69, velocity=79),
        dict(part="tidebell", pitch="D6", at=.111, duration=.15, gain=.89, velocity=82),
    ])
    if contact:
        score["events"].append(dict(voice="foley", clip="coin", start=hit("coin"), at=0,
                                    duration=.107, rate=1.12, highpass=650, release=.02, gain=.6))
    # Match RMS over the first 500 ms of each isolated sound, preserving its attack.
    raw = mix_project(score)
    rms = np.sqrt(np.mean(raw[:RATE//2]**2))
    score["peak_db"] = round(float(-22.5 + 20*np.log10(np.max(np.abs(raw))/rms)), 5)
    return score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Root with the two original cues")
    root = parser.parse_args().out
    out = root/"pickup/output"
    out.mkdir(parents=True, exist_ok=True)
    village = root/"village/output/01-village.wav"
    battle = root/"skirmish/output/05-skirmish.wav"
    part = json.loads(village.with_suffix(".json").read_text(encoding="utf8"))["parts"]["tidebell"]
    # A shorter harp tail belongs only to the two study sounds.
    for layer in part["layers"]:
        if layer["voice"] == "harp":
            layer["release"] = .13

    span = round(3.75*RATE)
    clips = []
    for path, offset in ((village, 0), (battle, 12.1875)):
        start = round(offset*RATE)
        clip = read(path)[start:start+span].astype(float)
        clip[:500] *= np.linspace(0, 1, 500)[:, None]
        clip[-8000:] *= np.linspace(1, 0, 8000)[:, None]
        clips.append(clip)
    bed = np.concatenate(clips)
    save_preview(out/"music-only.wav", bed)
    trials = []
    for name, contact in (("A", False), ("B", True)):
        path = out/f"pickup-{name}.wav"
        score_and_audio(pickup(part, contact), path)
        fx = read(path)
        demo = bed.copy()
        for start in (0, span):
            at = start + round(1.57*RATE)
            demo[at:at+len(fx)] += fx
        trials.append(demo)
    save_preview(out/"pickup-ab.wav", np.concatenate(trials))


if __name__ == "__main__":
    main()
