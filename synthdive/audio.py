"""PCM export and measurements on the actual quantized samples."""
import wave
from pathlib import Path

import numpy as np

RATE = 48000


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
