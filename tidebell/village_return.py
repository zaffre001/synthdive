"""One bar back to the harbour. Keep both loops and the outgoing encounter cue intact."""
import argparse
import base64
import json
from pathlib import Path

import numpy as np

from synthdive.audio import RATE
from .battle_v2 import save_preview
from .battle_v3 import score_and_audio
from .compose import ROOT, Score, one_shot, read
from .village_entry import EDGE, FADE_END, FADE_START, LEAD, PULSE, passage, preview

# The last beat of the battle and first beat of the resumed phrase are two pulses apart.
PRE = PULSE // 4
BAR = PULSE * 2
PHRASE = 4 * BAR
FADE = round(.150 * RATE)
BATTLE_TAIL = round(.0375 * RATE)
TOWN_ATTACK = round(.025 * RATE)
FLUTE_BARS = (5, 17)


def release(flute):
    """Rest on an open fifth. The guitar introduces F sharp as the 6/8 returns."""
    s = Score(96, 3, 1, 419, .32, 1.43, -6.3)
    t = .375  # A battle eighth of lead time in village quarters.
    s.note("strings", .01, "A2", 1.75, 76, .5, -.1, attack=.26, release=.33)
    s.note("strings", .02, "D4", 1.69, 74, .43, .13, attack=.22, release=.42)
    s.note("strings", t, "D2", 1.28, 83, .49, -.1, release=.38)
    s.note("spiccato", t, "D3", .55, 91, .74, -.16, late=-.01, release=.24)
    s.note("pizzicato", t, "D2", 1, 86, .72, .08)
    s.note("piano", t, "D3", 1.62, 81, .6, -.2, release=.32)
    s.drum(t, "low_tom", 82, .59, -.16)
    s.note("acoustic_guitar", t+.01, "A3", 1.59, 76, .59, -.31)
    s.note("acoustic_guitar", t+.51, "D4", .99, 72, .54, -.3)
    s.note("acoustic_guitar", t+.54, "F#4", .99, 73, .55, -.3)
    s.note("pizzicato", t+1.5, "A2", .67, 77, .62, .06)
    s.note("acoustic_guitar", t+1.51, "A3", 1.18, 74, .58, -.29)
    s.sing(t, "- F#3:2.1", "strings", 72, .36, .26, attack=.21, release=.31)
    s.note("tidebell", t, "D5", 1.55, 76, .59, .16)
    s.sing(t, "D5:1.22", "strings", 80, .45, -.18, gate=.83, release=.26)
    s.sing(t, "-:1.5 D4 F#4 A4", "harp", 76, .79, .32, gate=.99, release=.44)
    if flute:
        s.sing(t, "-:1.5 F#4 A4 C#5", "flute", 80, .83, -.14, gate=.84, release=.205)
    else:
        s.sing(t, "-:1.5 D4 F#4 A4", "clarinet", 80, .85, .18, gate=.86, release=.23)
    return one_shot(s, 4.5)


def destination(departure):
    """Remember the village clock at the first battle downbeat, even across a loop."""
    mark = ((departure + PHRASE - 1) // PHRASE * PHRASE) % (32 * BAR)
    return mark, "flute" if mark // BAR + 1 in FLUTE_BARS else "clarinet"


def loop_slice(track, start, size):
    return np.take(track, np.arange(start, start + size), axis=0, mode="wrap")


def homeward(town, battle, bridges, departure, ending, before=4*BAR, after=4*BAR):
    """Frame positions are on the village and battle clocks respectively."""
    mark, wind = destination(departure)
    if bridges is None:
        mix = np.concatenate((loop_slice(battle, ending-before, before),
                              loop_slice(town, mark, after))).astype(float)
        mix[before-EDGE:before] *= np.linspace(1, 0, EDGE)[:, None]
        mix[before:before+EDGE] *= np.linspace(0, 1, EDGE)[:, None]
        return mix
    cue = bridges[wind]
    mix = np.zeros((before + BAR + after, 2))
    leave = mix[:before+BATTLE_TAIL]
    leave[:] = loop_slice(battle, ending-before, len(leave))
    leave[before-FADE:] *= np.cos(np.linspace(0, np.pi/2, FADE+BATTLE_TAIL)[:, None])**2
    resume = mix[before+BAR-FADE:]
    resume[:] = loop_slice(town, mark-FADE, len(resume))
    resume[:FADE+TOWN_ATTACK] *= np.sin(np.linspace(0, np.pi/2, FADE+TOWN_ATTACK)[:, None])**2
    mix[before-PRE:before-PRE+len(cue)] += cue
    return mix


def player(out, files):
    page = (ROOT/"village_return.html").read_text(encoding="utf8")
    # Use the existing illustration and deck styling without changing the entry player.
    art = (ROOT/"crossfade.html").read_text(encoding="utf8")
    styles = (ROOT/"village_entry.html").read_text(encoding="utf8")
    page = page.replace("{{HARBOUR}}", art[art.index("<svg "):art.index("</svg>")+6])
    page = page.replace("{{STYLE}}", styles.split("<style>")[1].split("</style>")[0])
    page = page.replace("{{CREDITS}}", (ROOT.parent/"synthdive/banks/CREDITS.txt").read_text())
    timings = dict(pulse=PULSE, lead=LEAD, fadeStart=FADE_START, fadeEnd=FADE_END,
                   pre=PRE, tail=BATTLE_TAIL, rise=TOWN_ATTACK, fade=FADE, edge=EDGE)
    config = {k: v / RATE for k, v in timings.items()}
    config.update(fluteBars=FLUTE_BARS)
    page = page.replace("{{TIMING}}", json.dumps(config))
    for key, path in files.items():
        page = page.replace("{{"+key+"}}", base64.b64encode(path.read_bytes()).decode())
    (out/"Tidebell-roundtrip.html").write_text(page, encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Root with original loops and entry")
    root = parser.parse_args().out
    out = root/"skirmish/output"
    files = dict(town=root/"village/output/01-village.wav", battle=out/"05-skirmish.wav",
                 entry=out/"05-village-entry.wav")
    town, battle, entry = (read(path) for path in files.values())
    if town.shape != battle.shape or town.shape != (32*BAR, 2) or len(entry) != round(3.5*RATE):
        raise ValueError("Expected the original village, skirmish and entry WAVs")
    bridges = {}
    for wind in ("clarinet", "flute"):
        files[wind] = out/f"05-return-{wind}.wav"
        score_and_audio(release(wind == "flute"), files[wind])
        bridges[wind] = read(files[wind])

    # First four village bars → eight battle bars → one release bar → village bars 5–8.
    there = passage(town, battle, entry, landing=8, after=8)
    back = homeward(town, battle, bridges, 4*BAR, 8*BAR)
    direct = homeward(town, battle, None, 4*BAR, 8*BAR)
    save_preview(out/"05-village-roundtrip-v01.wav", preview(np.concatenate([there, back])))
    save_preview(out/"05-skirmish-to-village.wav", preview(back.copy()))
    save_preview(out/"05-return-ab.wav", np.concatenate([preview(direct), preview(back)]))
    player(out, files)


if __name__ == "__main__":
    main()
