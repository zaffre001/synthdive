"""Build the README demo clips in docs/assets/demos from rendered examples.

Each demo becomes an MP4 that plays the excerpt over a card (title, waveform)
with a moving playhead. Render the examples first, then run from the
repository root:

    python3 -m tools.build_demos

Needs Pillow and FFmpeg. GitHub plays a video inside a README only when it was
uploaded through the web editor, so after rebuilding a clip drag it into a
comment box on GitHub and put the attachment URL it gives into the READMEs.
"""
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "demos"
RATE = 48000
WIDTH, HEIGHT, BARS = 1280, 720, 140
LEFT, RIGHT, MID, REACH = 80, 1200, 476, 150
FADE = 1.5
COLORS = ((0x22, 0xd3, 0xee), (0xa7, 0x8b, 0xfa), (0xf4, 0x72, 0xb6))
FONTS = ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "C:/Windows/Fonts/arialbd.ttf")

# slug, title, caption, source WAV, start second, length in seconds (None plays to the end)
DEMOS = (
    ("tidebell", "Tidebell", "village, field, dungeon and battle themes",
     "tidebell/output/00-tour.wav", 0, None),
    ("black-gate", "The Black Gate", "boss battle for SATB choir and orchestra",
     "examples/choir/output/v3/black-gate-boss.wav", 0, 45),
    ("window-seat", "Window Seat", "one piano phrase, revised",
     "examples/window_seat/output/window-seat.wav", 0, None),
    ("sfx-styles", "SFX styles", "six actions in cartoon, realistic and sci-fi",
     "examples/sfx_styles/output/compare.wav", 0, None),
    ("orbit7", "Orbit 7", "the same sci-fi gear in two treatments",
     "examples/orbit7/output/scenes.wav", 0, None),
    ("guitar", "Electric guitar session", "tapping, dive bombs and a full band",
     "output/guitar/tap_master.wav", 0, None),
)


def excerpt(path, start, length):
    with wave.open(str(path)) as wav:
        if wav.getframerate() != RATE or wav.getnchannels() != 2:
            raise ValueError(f"{path} must be 48 kHz stereo")
        width = wav.getsampwidth()
        raw = wav.readframes(wav.getnframes())
    if width == 2:
        pcm = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768
    elif width == 3:
        bytes3 = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
        pcm = ((bytes3[:, 0] | bytes3[:, 1] << 8 | bytes3[:, 2] << 16) << 8 >> 8) / 8388608
    else:
        raise ValueError(f"{path} must be 16 or 24 bit")
    pcm = pcm.reshape(-1, 2)[int(start * RATE):]
    if length is not None and len(pcm) > length * RATE:
        pcm = pcm[:int(length * RATE)].copy()
        fade = int(FADE * RATE)
        pcm[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return pcm


def font(size, bold=False):
    for path in FONTS:
        try:
            return ImageFont.truetype(path, size, index=1 if bold and path.endswith(".ttc") else 0)
        except OSError:
            continue
    return ImageFont.load_default(size)


def color(position):
    scaled = position * (len(COLORS) - 1)
    index = min(int(scaled), len(COLORS) - 2)
    mix = scaled - index
    return tuple(round(a + (b - a) * mix) for a, b in zip(COLORS[index], COLORS[index + 1]))


def card(pcm, title, caption):
    image = Image.new("RGB", (WIDTH, HEIGHT), (0x0b, 0x10, 0x20))
    draw = ImageDraw.Draw(image)
    draw.text((LEFT, 84), title, font=font(92, bold=True), fill=(0xf8, 0xfa, 0xfc))
    seconds = len(pcm) / RATE
    draw.text((LEFT, 206), f"{caption}  ·  {int(seconds // 60)}:{int(seconds % 60):02}",
              font=font(40), fill=(0x94, 0xa3, 0xb8))
    mono = pcm.mean(axis=1)
    rms = np.array([np.sqrt(np.mean(chunk ** 2)) for chunk in np.array_split(mono, BARS)])
    level = (rms / max(rms.max(), 1e-9)) ** 0.8
    step = (RIGHT - LEFT) / BARS
    for index, value in enumerate(level):
        half = max(2, value * REACH)
        x = LEFT + index * step
        draw.rounded_rectangle((x, MID - half, x + step * 0.56, MID + half), radius=3, fill=color(index / BARS))
    return image


def build(slug, title, caption, source, start, length):
    pcm = excerpt(ROOT / source, start, length)
    seconds = len(pcm) / RATE
    with tempfile.TemporaryDirectory() as folder:
        still, audio = Path(folder) / "card.png", Path(folder) / "audio.wav"
        card(pcm, title, caption).save(still)
        with wave.open(str(audio), "wb") as wav:
            wav.setnchannels(2)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            wav.writeframes(np.rint(np.clip(pcm, -1, 1) * 32767).astype("<i2").tobytes())
        head = f"color=c=white@0.85:s=4x{REACH * 2 + 24}:r=20"
        move = f"[0:v][1:v]overlay=x='{LEFT}+{RIGHT - LEFT}*t/{seconds:.3f}':y={MID - REACH - 12}:shortest=0[v]"
        subprocess.run(
            ["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "20", "-i", str(still),
             "-f", "lavfi", "-i", head, "-i", str(audio), "-filter_complex", move, "-map", "[v]", "-map", "2:a",
             "-t", f"{seconds:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "30", "-tune", "stillimage",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
             str(OUT / f"{slug}.mp4")], check=True)
    print(slug, f"{seconds:.1f} s", f"{(OUT / f'{slug}.mp4').stat().st_size / 1e6:.2f} MB", flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for demo in DEMOS:
        build(*demo)


if __name__ == "__main__":
    main()
