"""Rebuild the studio takes from the repository root with python3 -m examples.guitar.render."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from shutil import copyfile
import struct

import numpy as np

from synthdive import render
from synthdive.pick_band import pick_solo
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.whammy import motion
from .studio import TRACKS, band_tracks, first_solo, print24

HERE = Path(__file__).resolve().parent
TAKES = ("wah", "pinch", "dive", "dive_alt", "tap", "tap_long")
# Fixed at the studio faders of the legato mix so all later takes share one backing.
BAND_GAIN = .8425176950076011
LEAD_RMS = .08003918100850595
PPQ = 960


def score_for(name):
    if name == "legato":
        score = pick_solo(bpm=112, bars=8, seed=0)
        score["parts"] = {"lead": score["parts"]["lead"]}
        score["events"] = [e for e in score["events"] if e["part"] == "lead"]
        score["room"] = 0
        return score
    return json.loads((HERE/f"{name}.json").read_text(encoding="utf8"))


def delta(value):
    raw = [value & 127]
    while value >= 128:
        value >>= 7
        raw.append(128 | (value & 127))
    return bytes(reversed(raw))


def controller(score, points, path):
    # Type 0 MIDI, channel 1. The WAV uses the score at audio resolution.
    arm_notes = [event for event in score["events"]
                 if "whammy" in event and event["articulation"] == "picking"]
    name = b"Lead wah CC4 + tremolo arm (36 st)" if arm_notes else b"Lead Wah - Foot CC4"
    events = bytearray(b"\x00\xff\x03"+bytes([len(name)])+name)
    tempo = round(60_000_000/score["bpm"])
    events += b"\x00\xff\x51\x03"+tempo.to_bytes(3, "big")
    events += b"\x00\xff\x58\x04\x04\x02\x18\x08"
    if arm_notes:
        for cc, value in [(101, 0), (100, 0), (6, 36), (38, 0), (101, 127), (100, 127)]:
            events += bytes([0, 0xB0, cc, value])
    stop = round(score["length"]*PPQ)
    beats, values = zip(*points)
    ticks = np.arange(0, stop, 4) if arm_notes else np.arange(0, stop+1, 8)
    pedals = np.rint(127*np.interp(ticks/PPQ, beats, values)).astype(int)
    arm = np.zeros(len(ticks))
    for event in arm_notes:
        curve = motion(event["whammy"], 1, round(event["duration"]*RATE))
        # Wrap returning arm motion into the next downbeat on the alternate take.
        index = np.rint((ticks/PPQ-event["at"]) % score["length"] * RATE).astype(int)
        active = index < len(curve)
        arm[active] = curve[index[active]]
    wheel = np.clip(8192+np.rint(8192*arm/36), 0, 16383).astype(int)
    last_tick, last_cc, last_wheel = 0, -1, -1
    for tick, cc, position in zip(ticks.tolist(), pedals.tolist(), wheel.tolist()):
        if cc != last_cc:
            events += delta(tick-last_tick)+bytes([0xB0, 4, cc])
            last_tick, last_cc = tick, cc
        if arm_notes and position != last_wheel:
            events += delta(tick-last_tick)+bytes([0xE0, position & 127, position >> 7])
            last_tick, last_wheel = tick, position
    events += delta(stop-last_tick)
    if arm_notes:
        events += b"\xe0\x00\x40\x00"
    events += b"\xff\x2f\x00"
    header = struct.pack(">4sIHHH4sI", b"MThd", 6, 0, 1, PPQ, b"MTrk", len(events))
    path.write_bytes(header+events)


def print_mix(name, band, out):
    score = score_for(name)
    if (score["kind"], score["length"], score["bpm"]) != ("bgm", 32, 112):
        raise ValueError(f"{name} must match the 32-beat backing at 112 BPM")
    lead = mix_project(score)
    if lead.shape != band.shape or lead.std() < 1e-9:
        raise ValueError(f"Expected a full-length, non-silent lead for {name}")
    level = .095*BAND_GAIN if name == "legato" else LEAD_RMS
    pcm = np.rint(lead*(level*2**23/lead.std())).astype(np.int64)
    print24(out/f"{name}_master.wav", band+pcm)
    print24(out/f"{name}_lead.wav", pcm)
    dry = deepcopy(score)
    dry["parts"]["lead"]["effects"]["chain"] = []
    signal = mix_project(dry)
    di = np.rint(signal*(2**23-1)/max(1., abs(signal).max())).astype(np.int64)
    print24(out/f"{name}_DI.wav", di)
    for effect in score["parts"]["lead"]["effects"]["chain"]:
        if effect["type"] == "wah" and effect.get("mode") == "pedal":
            controller(score, effect["position"], out/f"{name}_controls.mid")
    print(out/f"{name}_master.wav")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--take", choices=("legato", *TAKES, "all"), default="tap")
    parser.add_argument("-o", "--output", type=Path, default=Path("output/guitar"))
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    for filename in ("CREDITS.txt", "TAB.txt"):
        copyfile(HERE/filename, out/filename)
    tracks = band_tracks()
    rhythm = sum(tracks)
    band = np.rint(rhythm*BAND_GAIN).astype(np.int64)
    print24(out/"band.wav", band)
    if args.take == "all":
        render(score_for("double"), out/"double.wav")
        folder = out/"rhythm"
        folder.mkdir(exist_ok=True)
        for i, (name, track) in enumerate(zip(TRACKS, tracks, strict=True), 1):
            print24(folder/f"{i:02}_{name}.wav", track)
        print24(folder/"rhythm_master.wav", rhythm)
        first_solo(score_for("first"), tracks, out/"first")
        names = ("legato", *TAKES)
    else:
        names = (args.take,)
    for name in names:
        print_mix(name, band, out)


if __name__ == "__main__":
    main()
