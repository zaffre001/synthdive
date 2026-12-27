"""Measure isolated local recordings and map them to SynthDive sampler parts."""
from collections import defaultdict
import hashlib
import json
import math
import os
from pathlib import Path

import numpy as np

from .engine import fields, hz, number
from .parts import key, name
from .sampler import detect_pitch, read_region

VELOCITY = {"soft": 40, "medium": 80, "hard": 112}


def _profile(pcm, rate, start, override):
    """Measure the onset, early partials and time from peak to a sustained 20 dB drop."""
    audio = pcm.astype(float)/32768
    hop = round(.005*rate)
    frames = audio[:len(audio)//hop*hop].reshape(-1, hop, audio.shape[1])
    power = np.mean(frames**2, axis=(1, 2))
    if not len(power) or power.max() < 1e-7:
        return dict(reject="silence")
    first = int(np.argmax(power >= power.max()*.001))
    # Leave a short lead-in so that trimming silence never rounds off a pick transient.
    trim = max(0, first-1)*hop
    active = audio[first*hop:]
    detected = detect_pitch(active[:round(.6*rate)], rate)
    root = hz(override) if override is not None else detected
    result = dict(detected_hz=detected, start=(round(start*rate)+trim)/rate)
    if root is None or not 12 <= key(root) <= 119:
        return dict(result, reject="unstable pitch or out of range")
    midi = key(root)
    power = power[first:]
    peak = int(np.argmax(power >= .8*power.max()))
    smooth = np.convolve(power[peak:], np.ones(6)/6, mode="full")
    below = np.flatnonzero(smooth[5:len(power)-peak] < .01*power.max())
    decay = int(below[0]) if len(below) else len(power)-peak
    # Anchor the level and spectrum near the attack even for slow bowed notes.
    body = active[max(0, peak-4)*hop:(peak+46)*hop]
    rms = math.sqrt(np.mean(body**2))
    db = 20*math.log10(max(1e-10, rms))
    x = body[:, np.argmax(np.sum(body**2, axis=0))]
    power = abs(np.fft.rfft((x-x.mean())*np.hanning(len(x))))**2
    freq = np.fft.rfftfreq(len(x), 1/rate)
    # Compare harmonic numbers across pitches. Bin 0 captures non-harmonic energy.
    k = np.rint(freq/root)
    matched = (k >= 1) & (k <= 8) & (abs(freq-k*root) < np.minimum(.45*root, 10+.02*freq))
    bins = np.bincount(np.where(matched, k, 0).astype(int), weights=power, minlength=9)
    if not bins.sum():
        return dict(result, reject="no harmonic energy")
    return dict(result, root_hz=root, root_note=name(midi),
                detune_cents=round(1200*math.log2(root/hz(name(midi))), 2),
                partials=np.round(bins/bins.sum(), 5).tolist(),
                attack_ms=round(1000*peak*hop/rate, 2), decay_ms=round(1000*decay*hop/rate, 2),
                decay_censored=not len(below), rms_db=round(db, 2),
                gain_db=round(max(-24, min(24, -24-db)), 2))


def _screen(group):
    """Reject distant takes only when the group provides a stable reference."""
    if len(group) < 3:
        return
    spectrum = np.sqrt([r["partials"] for r in group])
    times = np.log2([[r["attack_ms"]+15, r["decay_ms"]+20] for r in group])
    distances = np.linalg.norm(spectrum-np.median(spectrum, axis=0), axis=1)/math.sqrt(2)
    factors = abs(times-np.median(times, axis=0))
    # A single large spectral change, a fourfold time change or several smaller changes.
    scores = np.sqrt((distances/.45)**2 + np.sum((factors/2)**2, axis=1))
    center = np.median(scores)
    limit = max(1., center+3*1.4826*np.median(abs(scores-center)))
    for row, score in zip(group, scores):
        row.update(distance=round(float(score), 3), limit=round(float(limit), 3))
        if score > limit:
            row["reject"] = "timbre outlier"


def _zones(centers, low, high):
    ordered = sorted(centers)
    for i, center in enumerate(ordered):
        top = (center+ordered[i+1])//2 if i+1 < len(ordered) else high
        yield center, low, top
        low = top+1


def build_bank(plan, base_dir, score_dir):
    """Build a dry, editable audition score and a per-take quality report."""
    fields(plan, "instrument takes")
    takes = plan.get("takes")
    if not isinstance(takes, list) or not takes:
        raise ValueError("Expected a non-empty list of takes")
    rows, groups, seen = [], defaultdict(list), set()
    for index, take in enumerate(takes, 1):
        try:
            fields(take, "file note articulation dynamic take request start end root")
            style = take.get("articulation", "normal")
            dynamic = take.get("dynamic", "medium")
            if not isinstance(style, str) or not style.strip():
                raise ValueError("articulation must be a part name")
            if not isinstance(dynamic, str) or dynamic not in VELOCITY:
                raise ValueError("dynamic must be soft, medium or hard")
            if not isinstance(take.get("file"), str):
                raise ValueError("file must be a WAV path")
            if "note" in take:
                hz(take["note"])
            path = Path(base_dir)/take["file"]
            pcm, rate = read_region(path, take)
            stamp = rate, pcm.shape, hashlib.sha256(pcm).digest()
            row = {k: v for k, v in take.items() if k != "request"}
            row.update(articulation=style, dynamic=dynamic, sample=f"take_{index:04}")
            rows.append(row)
            if stamp in seen:
                row.update(reject="duplicate recording")
                continue
            seen.add(stamp)
            row.update(_profile(pcm, rate, take.get("start", 0), take.get("root")))
            if "reject" not in row:
                groups[style, dynamic].append(row)
        except ValueError as exc:
            raise ValueError(f"takes[{index-1}]: {exc}") from exc

    for group in groups.values():
        _screen(group)
    samples, parts, events, zones = {}, {}, [], []
    mapped = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in rows:
        if "reject" in row:
            continue
        path = Path(base_dir)/row["file"]
        spec = dict(file=os.path.relpath(path, score_dir), root=row["root_hz"],
                    gain_db=row["gain_db"], start=row["start"])
        if "end" in row:
            spec["end"] = row["end"]
        samples[row["sample"]] = spec
        mapped[row["articulation"]][VELOCITY[row["dynamic"]]][key(row["root_note"])].append(row["sample"])
    if not samples:
        raise ValueError("No usable takes. Check silence, note stability and selected WAV regions")
    for style, dynamics in mapped.items():
        layers = []
        for velocity, soft, loud in _zones(dynamics, 1, 127):
            pitches = dynamics[velocity]
            for midi, low, high in _zones(pitches, 12, 119):
                names = pitches[midi]
                layer = dict(voice="sampler", note_limit=[name(low), name(high)], velocity_limit=[soft, loud])
                if len(names) == 1:
                    layer["sample"] = names[0]
                else:
                    layer["round_robin"] = names
                layers.append(layer)
                zones.append(dict(articulation=style, velocity_limit=[soft, loud], root_note=name(midi),
                                  note_limit=layer["note_limit"], takes=len(names)))
                for _ in names:
                    if len(events) < 120:
                        events.append(dict(part=style, at=len(events), pitch=name(midi), velocity=velocity,
                                           duration=.85, release=.1))
        parts[style] = dict(layers=layers)
    score = dict(kind="sfx", length=len(events), parts=parts, samples=samples, events=events)
    report = dict(instrument=plan.get("instrument"), accepted=len(samples), total=len(rows),
                  zones=zones, takes=rows)
    return score, report


def write_bank(plan, output):
    plan, output = Path(plan), Path(output)
    if output.suffix.lower() != ".json" or plan.resolve() == output.resolve():
        raise ValueError("Use a separate .json score path")
    score, report = build_bank(json.loads(plan.read_text(encoding="utf8")), plan.parent, output.parent)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(score, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    return dict(report, score=str(output.resolve()))
