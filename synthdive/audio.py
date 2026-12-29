"""PCM export and measurements on the actual quantized samples."""
import wave
from pathlib import Path

import numpy as np

RATE = 48000


def fast_len(n):
    """Smallest FFT length of at least n whose only prime factors are 2, 3 and 5.

    A loop's frame count follows its tempo and can hold a large prime, which makes the
    transform many times slower than one of nearly the same length that factors well.
    """
    best = 1 << (n-1).bit_length()
    five = 1
    while five < best:
        odd = five
        while odd < best:
            best = min(best, odd << (-(-n//odd)-1).bit_length())
            odd *= 3
        five *= 5
    return best


class Memo:
    """Sounds already worked out, kept up to a byte limit. A loop plays most of its notes many times."""

    def __init__(self, limit):
        self.limit = limit
        self.size = 0
        self.kept = {}

    def get(self, key, make):
        """A copy the caller may change. make() runs only for a key that is not kept."""
        sound = self.kept.pop(key, None)
        if sound is None:
            sound = make()
            self.size += sound.nbytes
        self.kept[key] = sound
        while self.size > self.limit:
            # The least recently used goes first.
            self.size -= self.kept.pop(next(iter(self.kept))).nbytes
        return sound.copy() if key in self.kept else sound


def measure(pcm, rate=RATE):
    x = pcm.astype(np.float64) / 32768
    return {
        "frames": len(x),
        "sample_rate": rate,
        "channels": x.shape[1],
        "seconds": len(x) / rate,
        "peak_dbfs": round(float(20 * np.log10(max(1e-10, np.abs(x).max()))), 3),
        "rms_dbfs": round(float(10 * np.log10(max(1e-20, np.mean(x*x)))), 3),
        "boundary_delta": float(np.max(np.abs(x[0] - x[-1]))),
    }


def export(mix, path, peak_db):
    peak = np.max(np.abs(mix))
    if not np.isfinite(peak) or peak < 1e-9:
        raise ValueError("Empty or invalid mix")
    pcm = np.rint(mix * (32767 * 10**(peak_db / 20) / peak)).astype("<i2")
    path = Path(path)
    if path.suffix.lower() != ".wav":
        raise ValueError("Expected .wav output")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as out:
        out.setparams((pcm.shape[1], 2, RATE, 0, "NONE", ""))
        out.writeframes(pcm.tobytes())
    return {"path": str(path.resolve()), **measure(pcm)}
