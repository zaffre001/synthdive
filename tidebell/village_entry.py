"""Village → the original 〈한 발 먼저〉. Read both loops without re-rendering them."""
import argparse
import base64
import json
from pathlib import Path

import numpy as np

from synthdive.audio import RATE
from .compose import ROOT, Score, one_shot, read
from .battle_v2 import save_preview
from .battle_v3 import score_and_audio

# 6/8 dotted quarter = 4/4 half note. Times below are sample frames at 48 kHz.
PULSE = 45_000
LEAD = 3 * PULSE // 2
FADE_START = PULSE // 2 - round(.38 * RATE)
FADE_END = PULSE // 2 + round(.055 * RATE)
EDGE = round(.002 * RATE)


def pickup():
    """One quiet beat under the last village notes, then A7 leading to the two Ds."""
    s = Score(128, 4, 1, 305, .25, 1.26, -6.7)
    s.note("pizzicato", 1, "A2", .85, 85, .62, .04)
    s.note("strings", .024, "A2", 2.6, 84, .68, -.12, attack=.56, release=.17)
    s.note("strings", .1, "E3", 2.5, 84, .51, .18, attack=.61, release=.21)
    s.note("tidebell", 1, "A5", 1.4, 78, .32, .21)
    s.sing(1, "A3 E4 G4 C#5", "harp", 80, .72, .3, gate=.95, release=.28)
    s.sing(1, "- E4 G4 C#5", "spiccato", 84, .69, -.17, lead=.014, gate=.88, release=.12)
    s.sing(1, "- E4 G4 C#5", "strings", 86, .79, -.12, lead=.028, gate=.86, release=.11)
    s.drum(2, "low_tom", 80, .51, -.18)
    s.drum(2.5, "kick", 85, .56, duration=.39)
    # The last pluck still falls on a village eighth, before the change of subdivision.
    s.sing(0, "-:0.333333 E4:0.6667", "harp", 75, .58, .3, gate=.95, release=.42)
    s.note("strings", .1, "A3", 2.09, 76, .42, .2, attack=.53, release=.22)
    return one_shot(s, 3.5)


def passage(town, battle, entry, landing=8, after=16):
    """Listen from village bar one. The battle always starts from frame zero."""
    cut = landing * PULSE
    if cut < LEAD or cut > len(town) or not 0 < after * PULSE <= len(battle):
        raise ValueError("The requested excerpt is outside the source loops")
    mix = np.concatenate((town[:cut], battle[:after * PULSE])).astype(float)
    # Suppress only the edge of the loop's carried reverb when starting from silence.
    mix[cut:cut + EDGE] *= np.linspace(0, 1, EDGE)[:, None]
    if entry is None:
        mix[cut - EDGE:cut] *= np.linspace(1, 0, EDGE)[:, None]
    else:
        start = cut - LEAD
        fade = np.linspace(0, np.pi/2, FADE_END - FADE_START)
        mix[start + FADE_START:start + FADE_END] *= np.cos(fade[:, None]) ** 2
        mix[start + FADE_END:cut] = 0
        overlap = mix[start:start + len(entry)]
        overlap += entry[:len(overlap)]
    return mix


def preview(mix):
    mix[:EDGE] *= np.linspace(0, 1, EDGE)[:, None]
    mix[-RATE//3:] *= np.linspace(1, 0, RATE//3)[:, None]
    return mix


def player(out, paths):
    template = Path(__file__).with_name("village_entry.html").read_text(encoding="utf8")
    # Reuse the same harbour illustration as the earlier village player.
    art = Path(__file__).with_name("crossfade.html").read_text(encoding="utf8")
    template = template.replace("{{HARBOUR}}", art[art.index("<svg "):art.index("</svg>")+6])
    timing = dict(pulse=PULSE/RATE, lead=LEAD/RATE, fadeStart=FADE_START/RATE,
                  fadeEnd=FADE_END/RATE, edge=EDGE/RATE)
    template = template.replace("{{TIMING}}", json.dumps(timing))
    credits = ROOT.parent / "synthdive/banks/CREDITS.txt"
    template = template.replace("{{CREDITS}}", credits.read_text(encoding="utf8"))
    for tag, path in zip(("VILLAGE", "BATTLE", "ENTRY"), paths, strict=True):
        template = template.replace("{{"+tag+"}}", base64.b64encode(path.read_bytes()).decode())
    (out/"Tidebell-entry.html").write_text(template, encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Root containing the two original loops")
    root = parser.parse_args().out
    out = root / "skirmish/output"
    town_path = root / "village/output/01-village.wav"
    battle_path = out / "05-skirmish.wav"
    entry_path = out / "05-village-entry.wav"
    town, battle = read(town_path), read(battle_path)
    if town.shape != battle.shape or town.shape != (64 * PULSE, 2):
        raise ValueError("Expected two 32-bar original loops at 48 kHz")
    score_and_audio(pickup(), entry_path)
    entry = read(entry_path)
    save_preview(out / "05-village-to-skirmish.wav", preview(passage(town, battle, entry)))
    save_preview(out / "05-village-entry-ab.wav", np.concatenate([
        preview(passage(town, battle, take, after=8)) for take in (None, entry)]))
    player(out, (town_path, battle_path, entry_path))


if __name__ == "__main__":
    main()
