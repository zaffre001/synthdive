"""PCM export and measurements on the actual quantized samples."""
from concurrent.futures import Future
import os
import threading
import wave
from pathlib import Path

import numpy as np

RATE = 48000
# Frames of a filter's response kept on either side in a long loop.
REACH = 4*RATE


def workers():
    """Threads to render on. NumPy releases the interpreter during its longer operations.

    SYNTHDIVE_WORKERS sets another number. The output is the same with any.
    """
    value = os.environ.get("SYNTHDIVE_WORKERS", "")
    if not value:
        return min(4, os.cpu_count() or 1)
    if not value.isdecimal() or not 1 <= int(value) <= 64:
        raise ValueError("SYNTHDIVE_WORKERS must be 1–64")
    return int(value)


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


def convolve(x, kernel, mode="full"):
    """np.convolve of a signal with a shorter kernel, equal to rounding error.

    Beyond some twenty taps, transforming short blocks costs a fraction of the direct sum.
    "same" always returns len(x) samples.
    """
    taps = len(kernel)
    lead, trail = {"full": (taps-1, taps-1), "same": (taps//2, (taps-1)//2), "valid": (0, 0)}[mode]
    count = len(x)+lead+trail-taps+1
    if taps < 24 or len(x) < max(4096, taps):
        first = taps-1-lead
        return np.convolve(x, kernel)[first:first+max(0, count)]
    size = max(1 << 14, fast_len(4*taps))
    hop = size-taps+1
    blocks = -(-count//hop)
    padded = np.zeros(blocks*hop+taps-1)
    padded[lead:lead+len(x)] = x
    frames = np.lib.stride_tricks.sliding_window_view(padded, size)[::hop]
    spectrum = np.fft.rfft(kernel, size)
    out = np.empty(blocks*hop)
    # A few blocks at a time stay in the processor's cache.
    for i in range(0, blocks, 16):
        wet = np.fft.irfft(np.fft.rfft(frames[i:i+16])*spectrum, size)[:, taps-1:]
        out[i*hop:i*hop+wet.size] = wet.ravel()
    return out[:count]


def equalize(sound, curve):
    """Scale each frequency by curve(hz) without phase shift. The sound is circular, so a loop has no seam.

    Transforming a long loop at its own frame count is slow unless that factors well. Such a
    loop is extended by its own ends and heard through the first REACH frames of the filter's
    response on either side. The part left out of a lowpass or highpass is far below 16 bits.
    An amp curve with corners is off by about -125 dB.
    """
    n = len(sound)
    if n < 4*REACH or fast_len(n) == n:
        return scale_spectrum(sound, curve(np.fft.rfftfreq(n, 1/RATE)))
    half = np.fft.irfft(curve(np.fft.rfftfreq(4*REACH, 1/RATE)))[:REACH+1]
    fade = REACH//4
    half[-fade:] *= .5+.5*np.cos(np.linspace(0, np.pi, fade))
    size = fast_len(n+2*REACH)
    kernel = np.zeros(size)
    kernel[:REACH+1] = half
    kernel[-REACH:] = half[:0:-1]
    longer = np.zeros((size, sound.shape[1]))
    longer[:n] = sound
    longer[n:n+REACH] = sound[:REACH]
    longer[-REACH:] = sound[-REACH:]
    # The kernel is symmetric around its first frame, so its spectrum is real.
    return scale_spectrum(longer, np.fft.rfft(kernel).real)[:n]


def scale_spectrum(sound, response):
    """Multiply the spectrum of each channel by a real response of len(sound)//2+1 bins.

    A stereo pair is transformed once, as the two parts of one complex signal. A real response
    keeps them apart.
    """
    n = len(sound)
    live = np.flatnonzero(sound.any(axis=0))
    if len(live) < 2 or sound.shape[1] != 2:
        # A silent channel stays exactly silent.
        out = np.zeros_like(sound, dtype=float)
        for side in live:
            out[:, side] = np.fft.irfft(np.fft.rfft(sound[:, side])*response, n=n)
        return out
    pair = np.empty(n, complex)
    pair.real, pair.imag = sound.T
    pair = np.fft.fft(pair)
    pair[:len(response)] *= response
    pair[len(response):] *= response[1:(n+1)//2][::-1]
    pair = np.fft.ifft(pair)
    return np.column_stack((pair.real, pair.imag))


class Memo:
    """Sounds already worked out, kept up to a byte limit. A loop plays most of its notes many times."""

    def __init__(self, limit):
        self.limit = limit
        self.size = 0
        self.kept = {}
        self.making = {}
        self.lock = threading.Lock()

    def get(self, key, make):
        """A copy the caller may change. make() runs only for a key that is not kept."""
        return self.share(key, make).copy()

    def share(self, key, make):
        """The kept array itself, to read only. Threads that ask for the same key wait for one make()."""
        with self.lock:
            sound = self.kept.pop(key, None)
            if sound is not None:
                self.kept[key] = sound
                return sound
            made = self.making.get(key)
            first = made is None
            if first:
                made = self.making[key] = Future()
        if not first:
            return made.result()
        try:
            sound = make()
        except BaseException as exc:
            with self.lock:
                del self.making[key]
            made.set_exception(exc)
            raise
        with self.lock:
            del self.making[key]
            self.kept[key] = sound
            self.size += sound.nbytes
            while self.size > self.limit:
                # The least recently used goes first.
                self.size -= self.kept.pop(next(iter(self.kept))).nbytes
        made.set_result(sound)
        return sound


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
