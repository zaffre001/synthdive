"""썰물의 종 · Six actions. Build the game WAVs, SynthDive scores and audition files."""
import argparse
import base64
import html
import json
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.foley import hit
from .battle_v2 import save_preview
from .compose import ROOT, Score, read


def f(clip, at, duration, gain, **kw):
    return dict(voice="foley", clip=clip, at=at, duration=duration, gain=gain, **kw)


def n(voice, at, pitch, duration, gain, **kw):
    return dict(voice=voice, at=at, pitch=pitch, duration=duration, gain=gain, **kw)


def shot(length, peak, events, room=.075, decay=.36, seed=211):
    return dict(kind="sfx", length=length, seed=seed, peak_db=peak, room=room,
                reverb_seconds=decay, events=events)


def button(speed=1):
    # Every control starts with the same varnished wood.
    return f("wood_tap", 0, .058, .51, start=hit("wood_tap"), rate=1.33*speed,
             highpass=260, lowpass=5600, decay=.036, release=.015)


def move(i):
    speed = (1, 1.055, .954)[i]
    return shot(.14, -11.3, [
        button(speed),
        f("key_press", .001, .032, .22, rate=1.41*speed, highpass=1800, decay=.015),
        n("marimba", .002, "A5", .036, .87, velocity=69+2*i, release=.046),
        n("pluck", .001, 875*speed, .044, .062, end_pitch=953*speed),
    ], .048, .23)


def confirm():
    return shot(.395, -7.6, [
        button(),
        f("switch_on", .001, .047, .29, rate=1.28, highpass=1050, decay=.018),
        n("marimba", .002, "D5", .098, .94, velocity=81, release=.095),
        n("acoustic_guitar", .004, "D4", .103, .60, velocity=82, release=.063, pan=-.12),
        n("harp", .057, "A5", .137, .91, velocity=82, release=.116, pan=.1),
        n("marimba", .061, "A4", .101, .67, velocity=75, release=.113),
        n("pluck", .059, "A5", .131, .098, attack=.001),
    ], .105, .42)


def cancel():
    return shot(.339, -7.65, [
        button(.82),
        f("paper", 0, .095, .70, start=.412, rate=1.25, highpass=1400,
          lowpass=6700, lowpass_end=1500, attack=.007, release=.04),
        n("marimba", .002, "A4", .050, .89, velocity=78, release=.035),
        n("pluck", 0, 457, .079, .095, end_pitch=320),
        f("door_knock", .076, .073, .5, start=.209, rate=1.33, highpass=180, lowpass=1800),
        n("pizzicato", .064, "D3", .102, .81, velocity=82, release=.085),
        n("marimba", .073, "D4", .091, .85, velocity=83, release=.09),
    ], .062, .31)


def item():
    # Keep the metal contact and the first two notes from the pickup study.
    part = Score(96, 3, 1, 17, 0, 1, -6).data["parts"]["tidebell"]
    part["layers"][0]["release"] = .225
    score = shot(.825, -5.6, [
        f("coin", 0, .102, .46, start=hit("coin"), rate=1.13, highpass=700, release=.021),
        f("keys", .049, .095, .19, start=.777, rate=1.32, highpass=3600, release=.041),
        dict(part="tidebell", at=.017, pitch="A5", duration=.128, gain=.75, velocity=81),
        dict(part="tidebell", at=.112, pitch="D6", duration=.228, gain=.99, velocity=84),
        n("bell", .133, "A6", .368, .034, attack=.008, pan=.16),
        n("sine", .173, "D7", .255, .018, attack=.024, pan=-.15),
        n("bell", .179, "A6", .478, .108, attack=.006, pan=-.12),
        n("bell", .237, "D7", .508, .080, attack=.009, pan=.22),
        n("harp", .184, "A5", .128, .42, velocity=70, release=.35),
    ], .19, .73)
    score["parts"] = {"tidebell": part}
    return score


def attack(i):
    # A short cut through the air. No contact sound is baked into a swing.
    speed = (1., 1.13, .91)[i]
    side = (-.34, .32, -.25)[i]
    return shot(.58, -4.3, [
        f("match", 0, .06, .18, rate=1.10*speed, highpass=550, pan=side, release=.045),
        f("paper", .005, .091, .73, start=.4, rate=1.36*speed, highpass=520,
          lowpass=6000, attack=.01, release=.043, pan=side),
        # Air rises in front of the blade, then the low component passes across the centre.
        f("pink_noise", 0, .09/speed, 1.84, start=1+i, highpass=110, lowpass=430,
          lowpass_end=1270, resonance=.32, attack=.081/speed, release=.085, pan=side),
        f("pink_noise", .022/speed, .107/speed, 2.19, start=3.5+i, highpass=275,
          highpass_end=85, lowpass=840, lowpass_end=295, resonance=.44,
          attack=.073/speed, release=.141, pan=-side*.45),
        f("white_noise", .019/speed, .077/speed, .35, start=2+i, highpass=2700,
          lowpass=6600, lowpass_end=2700, resonance=.18, attack=.069/speed,
          release=.152, pan=-side),
        f("seashore", .025, .11/speed, .29, start=2.72+.1*i, rate=1.6*speed,
          highpass=260, lowpass=3800, lowpass_end=1200, attack=.051, release=.132, pan=-side),
        f("keys", .037/speed, .13, .59, start=.762, rate=.73*speed,
          highpass=2450, lowpass=9900, attack=.025, release=.087, pan=-side),
        f("coin", .071/speed, .115, .20, start=.211, rate=.68*speed,
          highpass=1200, attack=.021, release=.041, pan=-side),
        n("sine", .034/speed, 375*speed, .14/speed, .072, end_pitch=143*speed, attack=.054),
        n("bell", .091, 2410*speed, .393, .044, end_pitch=2240*speed, attack=.012, pan=-side),
        n("sine", .098, 3860*speed, .144, .01, end_pitch=3650*speed, attack=.01, pan=-side),
        f("pink_noise", .026, .085, .72, start=.27+i, highpass=330, lowpass=1230,
          lowpass_end=530, attack=.058, release=.099),
    ], .17, .57, 251+i)


def hurt(i):
    # A close, immediate impact followed by a few loose pieces of bronze.
    speed = (1., .905, 1.075)[i]
    return shot(.635, -4.4, [
        f("door_knock", 0, .091, 1.21, start=.21, rate=.83*speed, highpass=130, release=.05),
        f("wood_tap", .001, .096, .77, rate=.62*speed, lowpass=5100),
        f("footstep", .001, .108, 1.16, rate=.89*speed, lowpass=1600, release=.081),
        f("door_latch", .002, .091, .99, start=.187, rate=.68*speed, highpass=750, release=.05),
        f("paper", .003, .116, 1.03, start=.51, rate=.81*speed, highpass=1200, release=.05),
        f("pebble", .027, .117, 1.16, start=.073, rate=.81*speed, highpass=400,
          lowpass=6000, decay=.095, release=.075, pan=.145),
        f("keys", .064, .118, .68, start=(.765, 1.37, 1.48)[i], rate=.71*speed,
          highpass=2300, attack=.012, release=.099, pan=-.19),
        n("kick", 0, 50, .328, .54),
        n("sine", .002, 234*speed, .111, .24, end_pitch=69*speed, attack=.003),
        n("noise", 0, 6900, .13, .22, attack=.001),
        n("spiccato", .009, "D2", .135, 1.29, velocity=101, release=.155),
        n("spiccato", .013, "A2", .103, .86, velocity=98, release=.13),
        f("match", .004, .13, .41, rate=.55, release=.028),
        f("wood_creak", .009, .163, .91, start=.348, rate=.71, highpass=460, release=.076),
        f("pebble", .055, .139, .61, start=.062, rate=.55, highpass=470, release=.079, pan=.23),
        f("keys", .104, .123, .77, start=1.484, highpass=2300, rate=.78, release=.066, pan=-.17),
    ], .18, .53, 281+i)


def scores():
    return {"move": [move(i) for i in range(3)], "confirm": [confirm()],
            "cancel": [cancel()], "item": [item()], "attack": [attack(i) for i in range(3)],
            "hurt": [hurt(i) for i in range(3)]}


def build(out):
    out.mkdir(exist_ok=True, parents=True)
    assets = {}
    for action, versions in scores().items():
        assets[action] = []
        for i, score in enumerate(versions):
            stem = action if len(versions) == 1 else f"{action}-{i+1:02}"
            wav = out/(stem+".wav")
            report = render(score, wav)
            print(stem, report["seconds"], report["peak_dbfs"], report["rms_dbfs"])
            wav.with_suffix(".json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
            assets[action].append(wav)
    return assets


SOLO = [
    (.25, "move"), (.43, "move"), (.61, "move"), (1.36, "confirm"),
    (2.32, "cancel"), (3.32, "item"), (4.69, "attack"), (5.36, "attack"),
    (6.04, "attack"), (7.02, "hurt"), (7.72, "hurt"), (8.46, "hurt"),
]
# All times refer to the existing 31.875 s round trip, including both transitions.
PLAY = [
    (.78, "move"), (1.02, "move"), (1.24, "move"), (1.83, "confirm"),
    (2.78, "cancel"), (3.48, "move"), (3.65, "move"), (4.09, "confirm"),
    (5.09, "item"), (8.12, "attack"), (9.03, "attack"), (9.72, "hurt"),
    (11.08, "attack"), (11.47, "attack"), (12.28, "hurt"), (13.62, "item"),
    (15.28, "attack"), (15.48, "hurt"), (16.9, "attack"), (17.57, "attack"),
    (18.63, "hurt"), (19.79, "attack"), (20.37, "attack"), (21.02, "attack"),
    (25.01, "item"), (26.81, "move"), (26.98, "move"), (27.15, "move"),
    (27.75, "confirm"), (29.18, "cancel"),
]
SCENES = {
    "마을": "village/output/01-village.wav",
    "필드": "field/output/02-field.wav",
    "던전": "dungeon/output/03-dungeon.wav",
    "일반 전투": "skirmish/output/05-skirmish.wav",
    "보스전": "battle/output/04-battle-v03.wav",
}


def mix_preview(path, assets, cues, bed):
    """Use the same round-robin order and gains as the audition pad."""
    mix = bed.astype(float) * .7
    indexes = dict.fromkeys(assets, 0)
    for time, action in cues:
        files = assets[action]
        fx = read(files[indexes[action] % len(files)])
        indexes[action] += 1
        first = round(time*RATE)
        mix[first:first+len(fx)] += fx
    save_preview(path, mix * .84)


def player(out, assets, music):
    def encode(b):
        return base64.b64encode(b).decode("ascii")

    template = (ROOT/"sfx.html").read_text(encoding="utf8")
    art = (ROOT/"crossfade.html").read_text(encoding="utf8")
    template = template.replace("{{HARBOUR}}", art[art.index("<svg "):art.index("</svg>")+6])
    data = {k: [encode(p.read_bytes()) for p in files] for k, files in assets.items()}
    sources = {}
    for name, path in music.items():
        if shutil.which("ffmpeg"):
            # Only the optional backing tracks in the HTML use a lossy preview.
            # A seekable output lets the encoder record padding for gapless playback.
            with TemporaryDirectory() as tmp:
                mp3 = Path(tmp)/"preview.mp3"
                subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                                "-b:a", "192k", str(mp3)], check=True)
                raw = mp3.read_bytes()
        else:
            raw = path.read_bytes()
        sources[name] = encode(raw)
    credits = ROOT.parent/"synthdive/banks"
    catalog = json.loads((credits/"foley.json").read_text())
    used = sorted({e["clip"] for versions in scores().values() for s in versions
                   for e in s["events"] if e.get("clip") in catalog})
    notes = (credits/"CREDITS.txt").read_text()+"\n"
    for key in used:
        clip = catalog[key]
        notes += f"{clip['title']} · {clip['author']} · {clip['license']} · {clip['source']}\n"
    (out/"credits.txt").write_text(notes, encoding="utf8")
    page = template.replace("{{CREDITS}}", html.escape(notes))
    page = page.replace("{{CLIPS}}", json.dumps(data)).replace("{{MUSIC}}", json.dumps(sources))
    (out/"Tidebell-SFX.html").write_text(page, encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Root of Tidebell renders")
    root = parser.parse_args().out
    out = root/"sfx/output"
    assets = build(out)
    mix_preview(out/"01-actions.wav", assets, SOLO, np.zeros((round(9.5*RATE), 2)))
    story = root/"skirmish/output/05-village-roundtrip-v01.wav"
    if story.is_file():
        mix_preview(out/"02-in-game.wav", assets, PLAY, read(story))
    player(out, assets, {k: root/v for k, v in SCENES.items() if (root/v).is_file()})


if __name__ == "__main__":
    main()
