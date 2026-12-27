"""Draw docs/assets/social.png, the 1280x640 GitHub social preview, in the style of the README hero.

Run from the repository root: python3 -m tools.build_social
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tools.build_demos import color, font
from tools.build_hero import levels

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "social.png"
WIDTH, HEIGHT, SCALE, BARS = 1280, 640, 2, 120
LEFT, RIGHT, MID, REACH = 110, 1170, 418, 104
TOP, BOTTOM = (0x0b, 0x10, 0x20), (0x14, 0x10, 0x33)
TAGLINE = "A game audio engine that AI can operate directly, and a programmable DAW"
FOOTER = "synthdive bgm trail --bars 8  ·  19.2 s  ·  48 kHz stereo"
MONO = ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "C:/Windows/Fonts/consola.ttf")


def mono(size):
    for path in MONO:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return font(size)


def background():
    corners = Image.new("RGB", (2, 2))
    middle = tuple((a + b) // 2 for a, b in zip(TOP, BOTTOM))
    corners.putdata([TOP, middle, middle, BOTTOM])
    return corners.resize((WIDTH * SCALE, HEIGHT * SCALE), Image.Resampling.BILINEAR)


def centered(draw, y, text, face, fill):
    draw.text((WIDTH * SCALE / 2, y * SCALE), text, font=face, fill=fill, anchor="mm")


def main():
    image = background()
    draw = ImageDraw.Draw(image)
    centered(draw, 140, "SynthDive", font(132 * SCALE, bold=True), (0xf8, 0xfa, 0xfc))
    centered(draw, 244, TAGLINE, font(31 * SCALE), (0xcb, 0xd5, 0xe1))
    step = (RIGHT - LEFT) / BARS
    for index, level in enumerate(levels(BARS)):
        half = max(3.0, level * REACH)
        x = LEFT + index * step
        box = (x * SCALE, (MID - half) * SCALE, (x + step * 0.56) * SCALE, (MID + half) * SCALE)
        draw.rounded_rectangle(box, radius=step * 0.28 * SCALE, fill=color(index / BARS))
    centered(draw, 572, FOOTER, mono(23 * SCALE), (0x94, 0xa3, 0xb8))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).save(OUT, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
