"""Draw docs/assets/hero.svg from the waveform of the `trail` preset.

Run from the repository root: python3 -m tools.build_hero
"""
import tempfile
import wave
from pathlib import Path

import numpy as np

from synthdive import preset, render

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "hero.svg"
WIDTH, HEIGHT, BARS = 1200, 360, 150
LEFT, RIGHT, MID, REACH = 60, 1140, 236, 74


def levels(count=BARS):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "trail.wav"
        render(preset("trail", bars=8), str(path))
        with wave.open(str(path)) as wav:
            pcm = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
    mono = pcm.reshape(-1, 2).mean(axis=1) / 32768
    rms = np.array([np.sqrt(np.mean(chunk ** 2)) for chunk in np.array_split(mono, count)])
    floor = rms.min() * 0.85
    return ((rms - floor) / (rms.max() - floor)) ** 1.3


def main():
    step = (RIGHT - LEFT) / BARS
    bars = []
    for index, level in enumerate(levels()):
        half = max(2.0, level * REACH)
        bars.append(f'<rect x="{LEFT + index * step:.1f}" y="{MID - half:.1f}" '
                    f'width="{step * 0.56:.1f}" height="{half * 2:.1f}" rx="{step * 0.28:.1f}"/>')
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="SynthDive">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1020"/>
      <stop offset="1" stop-color="#141033"/>
    </linearGradient>
    <linearGradient id="wave" gradientUnits="userSpaceOnUse" x1="{LEFT}" y1="0" x2="{RIGHT}" y2="0">
      <stop offset="0" stop-color="#22d3ee"/>
      <stop offset="0.55" stop-color="#a78bfa"/>
      <stop offset="1" stop-color="#f472b6"/>
    </linearGradient>
  </defs>
  <rect width="{WIDTH}" height="{HEIGHT}" rx="24" fill="url(#bg)"/>
  <text x="{WIDTH // 2}" y="104" text-anchor="middle" fill="#f8fafc" font-size="76" font-weight="800"
        letter-spacing="-2" font-family="ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif">SynthDive</text>
  <g fill="url(#wave)">
    {"".join(bars)}
  </g>
  <text x="{WIDTH // 2}" y="338" text-anchor="middle" fill="#94a3b8" font-size="17"
        font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace">synthdive bgm trail --bars 8  ·  19.2 s  ·  48 kHz stereo</text>
</svg>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(svg, encoding="utf8")
    print(OUT)


if __name__ == "__main__":
    main()
