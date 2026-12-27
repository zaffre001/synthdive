"""Build CC0 vocal cuts and a layered choir from local recordings. See banks/CREDITS.txt."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

from build_banks import loop_body
from build_vsco import DEST, RATE, power, read

REVISION = "fac6461ee4c7f498b23246eced644616fa58d2ec"
# Freesound IDs for owstu's single notes, in pitch order. The high, airy takes skip C#5.
DA = (364, 365, 347, 336, 328, 329, 350, 357, 352, 345, 340, 344, 361, 362, 359, 334, 327, 330, 332, 348, 353)
EH = (338, 360, 367, 335, 326, 324, 333, 349, 354, 356, 342, 346, 337, 363, 366)
AIR = (358, 325, 331, 351, 355, 341, 339, 343)
LIMITS = {"da": (48, 84), "eh": (48, 84), "air": (60, 84), "ah": (36, 72), "mixed": (36, 84)}


def sources():
    for style, ids, root in (("da", DA, 53), ("eh", EH, 53), ("air", AIR, 68)):
        for i, suffix in enumerate(ids):
            uid = 508000+suffix
            yield (style, root+i+int(style == "air" and i >= 5), 1, f"{uid}.mp3",
                   f"https://freesound.org/people/owstu/sounds/{uid}/")
    # The sustained fundamentals sound an octave below the supplier's filenames.
    for root in range(36, 59):
        note = "c db d eb e f gb g ab a bb b".split()[root%12]+str(root//12)
        for take in range(5):
            kind = "short" if take else "sustain"
            suffix = f"_short_rr{take}" if take else ""
            path = f"Samples/vowel_{kind}/a/vowel_a_{note}{suffix}.wav"
            yield ("ah", root, take, path,
                   f"https://github.com/sfzinstruments/legato_vocal_tutorial/blob/{REVISION}/{path}")


def tune(x, root):
    """Reduce pitch drift within notes, leaving a little of the natural inflection."""
    period = RATE/(440*2**((root-69)/12))
    lags = np.arange(round(period*.86), round(period*1.14)+1)
    frames = np.lib.stride_tricks.sliding_window_view(x.mean(axis=1), RATE//12)[::RATE//50]
    energies = frames.std(axis=1)
    voiced = np.flatnonzero(energies > .34*energies.max())
    spec = np.fft.rfft(frames[voiced]*np.hanning(frames.shape[1]), n=8192)
    corr = np.fft.irfft(abs(spec)**2)
    peaks = lags[corr[:, lags].argmax(axis=1)]
    a, b, c = corr[np.arange(len(peaks)), peaks+np.arange(-1, 2)[:, None]]
    offsets = .5*(a-c)/(a-2*b+c)
    cents = 1200*np.log2(period/(peaks+offsets))
    centre = round(np.median(cents))
    # Map source positions to output time. The renderer handles the constant offset.
    times = voiced*(RATE//50)+frames.shape[1]//2
    drift = np.interp(np.arange(len(x)), times, .72*(cents-centre))
    dest = np.cumsum(np.exp2(drift/1200))-1
    samples = np.arange(round(dest[-1])+1)
    return np.column_stack([np.interp(samples, dest, channel) for channel in x.T]), centre


def prepare(folder, item):
    style, root, take, filename, source = item
    path = folder/filename
    x = read(path, 34 if style == "ah" else 75).copy()
    # Trim variable pre-roll. Keep consonants and the start of the pitched vowel.
    rms = power(x, RATE//500)
    start = max(0, int(np.argmax(rms > .05*rms.max()))*(RATE//500)-RATE//250)
    x = x[start:start+round((2.4 if not take else .8)*RATE)]
    x, cents = tune(x, root)
    meta = dict(file=filename, source=source, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                offset=start, midi=root, cents=cents)
    return x, meta


def section(root, pool):
    """Stack six nearby sustained takes at one pitch. Crossfade before the loop seam."""
    sound = np.zeros((2*RATE, 2))
    sources = []
    nearest = sorted(pool, key=lambda pair: abs(pair[1]["midi"]-root))[:6]
    for i, (x, m) in enumerate(nearest):
        # Remove the 'd' on the longer female takes. Never loop an onset.
        mono = x[round(.14*RATE):].mean(axis=1)
        join = loop_body(mono, lower=.18, upper=.55, overlap=.06)
        detune = (3, -3, -10, 10, 6, -6)[i]
        step = 2**((root-m["midi"]+(detune-m["cents"])/100)/12)
        pos = np.arange(len(sound))*step
        pos = np.where(pos < len(mono), pos, join+(pos-join)%(len(mono)-join))
        tone = np.interp(pos, np.arange(len(mono)+1), np.r_[mono, mono[join]])
        angle = (.21, .79, .06, .94, .6, .4)[i]*np.pi/2
        sound += (tone/tone.std())[:, None]*[np.cos(angle), np.sin(angle)]
        sources.append(m)
    sound[:RATE//8] *= np.linspace(0, 1, RATE//8)[:, None]
    width = RATE//5
    start = RATE//2
    fade = np.linspace(0, np.pi/2, width)[:, None]
    sound[-width:] = sound[-width:]*np.cos(fade)+sound[start-width:start]*np.sin(fade)
    return sound, dict(loop_start=start, sources=sources)


def build(folder):
    catalog, pcm, pool = {}, {}, []

    def store(style, key, take, x, meta):
        voice = "choir" if style == "mixed" else "vocal_chop"
        name = f"{voice}_{style}_{key}_{take}"
        gain = min(.94/abs(x).max(), .18/power(x, RATE//20).max())
        pcm[name] = np.rint(x*(gain*32767)).astype("<i2")
        catalog[name] = dict(voice=voice, bank="vocal", articulation=style, midi=key,
                             dynamic=1, frames=len(x), **meta)

    items = list(sources())
    with ThreadPoolExecutor(max_workers=4) as workers:
        for (style, key, take, _, _), (x, m) in zip(items, workers.map(lambda item: prepare(folder, item), items)):
            if not take or style in ("da", "air"):
                pool.append((x, m))
            if take:
                cut = x.copy()
                # Bring the consonant and breath forward over a dense synth chord.
                if style != "ah":
                    kernel = np.hanning(29)/14
                    for channel in cut.T:
                        channel += .82*(channel-np.convolve(channel, kernel, "same"))
                cut[-RATE//25:] *= np.linspace(1, 0, RATE//25)[:, None]
                store(style, key, take, cut, dict(cents=m["cents"], sources=[m]))
    for key in range(39, 76, 3):
        store("mixed", key, 1, *section(key, pool))

    for style, (low, high) in LIMITS.items():
        entries = [m for m in catalog.values() if m["articulation"] == style]
        keys = sorted({m["midi"] for m in entries})
        for m in entries:
            i = keys.index(m["midi"])
            m["lokey"] = low if not i else (keys[i-1]+keys[i])//2+1
            m["hikey"] = high if i == len(keys)-1 else (keys[i]+keys[i+1])//2
    np.savez_compressed(DEST/"vocal.npz", **pcm)
    rows = [f'  "{key}": {json.dumps(m)}' for key, m in catalog.items()]
    (DEST/"vocal.json").write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
