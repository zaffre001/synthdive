"""Turn a short, clearly struck monophonic WAV into an editable SynthDive sketch."""
import argparse
import json
from pathlib import Path

import numpy as np

from synthdive.parts import name
from synthdive.sampler import read_region


def strikes(samples, rate):
    """Compare the 30 ms either side of a possible attack, including repeated notes."""
    hop = round(rate * .005)
    frames = samples[:len(samples) // hop * hop].astype(float).reshape(-1, hop, samples.shape[1])
    rms = np.sqrt(np.mean(frames**2, axis=(1, 2)))
    smooth = np.convolve(np.pad(rms, 6), np.ones(6) / 6, mode="valid")
    rise = smooth[6:] - smooth[:-6]
    for i in np.flatnonzero(rise > max(10, .12 * rms.max())):
        start = max(0, i - 20)
        if start + np.argmax(rise[start:i + 21]) == i:
            yield int(i) * hop


def dominant(samples, rate):
    """Prefer the strongest ringing partial over an autocorrelation subharmonic."""
    y = samples[:, np.argmax(np.sum(samples.astype(float)**2, axis=0))]
    window = (y - y.mean()) * np.hanning(len(y))
    size = 1 << (4 * len(y) - 1).bit_length()
    power = abs(np.fft.rfft(window, size))**2
    hz = np.fft.rfftfreq(size, 1 / rate)
    i = np.argmax(power)
    if not 88 < hz[i] < 2150:
        return None
    # Reject broad-band hits. A dry marimba has a distinct sustained peak.
    if power[abs(hz - hz[i]) < 15].sum() < .35 * power.sum():
        return None
    a, b, c = np.log(power[i - 1:i + 2] + 1e-12)
    return float((i + .5 * (a - c) / (a - 2*b + c)) * rate / size)


def extract(path, bpm, bars):
    """Quantize to eighths on a known 4/4 grid. The file starts on beat one."""
    if not 30 <= bpm <= 300 or not 1 <= bars <= 32 or bars * 240 / bpm > 120:
        raise ValueError("Check BPM (30–300), bars (1–32) and score duration (up to 120 s)")
    samples, rate = read_region(Path(path), {})
    starts = list(strikes(samples, rate))
    cells = {}
    for i, start in enumerate(starts):
        tick = round(start / rate * bpm / 30)
        if tick >= bars * 8:
            continue  # the attack of the next loop isn't another bar
        end = starts[i+1] if i+1 < len(starts) else len(samples)
        ring = samples[start + round(.025*rate):min(end, start + round(.195*rate))]
        if len(ring) < .055 * rate:
            continue
        freq = dominant(ring, rate)
        if freq is None:
            continue
        midi = round(69 + 12*np.log2(freq/440))
        if not 41 <= midi <= 96:
            continue
        strength = float(np.sqrt(np.mean(ring.astype(float)**2)))
        if tick not in cells or strength > cells[tick][0]:
            cells[tick] = strength, name(midi), start/rate, freq
    if not cells:
        raise ValueError("No clear pitched attacks. Use a solo instrument with distinct note onsets.")
    loudest = max(v[0] for v in cells.values())
    events, measurements = [], []
    ticks = sorted(cells)
    for tick, following in zip(ticks, ticks[1:] + [8*bars]):
        strength, pitch, time, freq = cells[tick]
        velocity = round(90 + 32*np.log10(strength/loudest))
        events.append(dict(voice="marimba", at=tick/2, pitch=pitch,
                           duration=min(1.4, .43*(following-tick)), velocity=max(45, velocity)))
        measurements.append(dict(seconds=round(time, 4), hz=round(freq, 2), beat=tick/2, pitch=pitch))
    return dict(kind="bgm", length=4*bars, bpm=bpm, peak_db=-8.2, events=events), measurements


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    parser.add_argument("--bpm", type=float, required=True)
    parser.add_argument("--bars", type=int, default=4)
    parser.add_argument("-o", "--score", type=Path, required=True)
    args = parser.parse_args()
    if args.score.suffix.lower() != ".json":
        parser.error("Use a .json output path")
    try:
        score, notes = extract(args.wav, args.bpm, args.bars)
    except ValueError as exc:
        parser.error(str(exc))
    args.score.parent.mkdir(parents=True, exist_ok=True)
    args.score.write_text(json.dumps(score, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(notes, indent=2))
