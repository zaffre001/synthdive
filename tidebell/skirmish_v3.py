"""한 발 먼저 v03 · one lead, one pulse and a melody-free handoff."""
import argparse
import base64
import json
from pathlib import Path

import numpy as np

from synthdive.audio import RATE, export
from synthdive.engine import mix_project
from .compose import ROOT, Score, bars, call, line, move, read
from .skirmish_v2 import A, B, C, RETURN, BAR, CHANGES, SHAPES
from .battle_v2 import excerpt, save_preview
from .skirmish import listening_edits

# Only one phrase at a time. Keep the v02 hook and the overall 8+8+8+8
# contour. In bars 8, 17 and 28 the bell has the entire melody to itself.
BELL_BARS = {7, 16, 27}
SIGNAL = call(.5, 1, .5, 1, 1)
LEAD = {"lead", "tidebell"}
# Open harmony below the melody. Avoid the high C# rubbing against D5
# in the opening. Use the home major triad for the end of each cadence.
BED = {
    "D":    ("D3", "F#3", "A3"),
    "G":    ("D3", "G3", "B3"),
    "D/F#": ("D3", "F#3", "A3"),
    "A":    ("E3", "A3", "C#4"),
    "Bm":   ("D3", "F#3", "B3"),
    "Em":   ("E3", "G3", "B3"),
    "A7":   ("E3", "G3", "C#4"),
    "G/B":  ("D3", "G3", "B3"),
    "F#m":  ("C#3", "F#3", "A3"),
    "F#7":  ("E3", "F#3", "A#3"),
    "Gm6":  ("E3", "G3", "Bb3"),
}


def palette(s):
    s.data["parts"].update({
        # One centered attack, no delayed repeat. A quiet piano hammer adds
        # definition to the clean electric guitar, never a second line.
        "lead": dict(layers=[
            dict(voice="electric_guitar", gain=.94, drive=.27, release=.082),
            dict(voice="piano", gain=.46, release=.085),
            dict(voice="pluck", gain=.035, attack=.006)],
            effects=dict(highpass=265, lowpass=5200, reverb_send=.96)),
        "bed": dict(layers=[
            dict(voice="pad", gain=.068),
            dict(voice="strings", gain=.47, attack=.16, release=.18)],
            effects=dict(highpass=145, lowpass=1580, chorus=.34, reverb_send=1.2)),
        "stride": dict(layers=[
            dict(voice="finger_bass", gain=.88, release=.058),
            dict(voice="bass", gain=.254, attack=.022),
            dict(voice="electric_guitar", gain=.82, octave=1, drive=.62,
                 articulation="palm_mute", pan=.18, release=.058),
            dict(voice="electric_guitar", gain=.57, octave=1, drive=.52,
                 pan=-.18, release=.072),
            dict(voice="strings", gain=.26, octave=1, pan=.12, articulation="staccato")],
            effects=dict(lowpass=1550, reverb_send=.13)),
    })
    # Damp the wooden attack before the next note, keep the game's bell color.
    for layer in s.data["parts"]["tidebell"]["layers"]:
        if layer["voice"] in ("harp", "marimba"):
            layer["release"] = .105


def tune(s, i, phrase):
    b = 4*i
    bell = i in BELL_BARS
    if bell:
        phrase = SIGNAL
    # Each note has its own space, even at the closest eighth-note spacing.
    for offset, pitch, size in line(phrase):
        if bell:
            s.note("tidebell", b+offset, move(pitch, 12), size-.11, 76, .49, 0)
        else:
            strong = offset == 0 or size >= 1
            s.note("lead", b+offset, pitch, size-.07 if size >= 1 else .40,
                   91 if strong else 84, .99 if strong else .93)
    return {at for at, _, _ in line(phrase)}


def groove(s, i, attacks):
    b = 4*i
    chord = CHANGES[i]
    root = "D2" if chord == "D" and i % 8 == 7 else SHAPES[chord].split()[0]
    thin = 16 <= i < 20
    # Slow, continuous support. No plucked chord or doubled village tune.
    for p, pan in zip(BED[chord], (-.42, .41, -.16)):
        s.note("bed", b, p, 3.84, 67, .74 if thin else .89, pan)
    end = i % 8 == 7
    # Main attacks are on 1 and 3. A pickup only fits when the lead isn't
    # attacking. The bass and the kick always play the exact same rhythm.
    feet = [0, 2]
    if thin:
        feet = [0] if i == 16 else [0, 2]
    elif end:
        feet = [0, 2] if i in BELL_BARS else [0, 2, 3.5]
    elif i not in BELL_BARS:
        for offset in (1.5, 3.5):
            if offset not in attacks:
                feet.append(offset)
    feet.sort()
    for j, beat in enumerate(feet):
        pickup = beat % 1 != 0
        level = .76 if pickup else .81 if thin else 1 if beat == 0 else .93
        space = (feet[j+1] if j+1 < len(feet) else 4) - beat
        length = min(space-.1, 1.28 if thin else .34 if pickup else .83)
        s.note("stride", b+beat, root, length, 94 if not pickup else 78, level)
        s.note("kick", b+beat, 50, .83 if not pickup else .47, None, .47*level)
        s.drum(b+beat, "kick", 96, .76*level, duration=.44)
    if i in (0, 2, 4, 8, 10, 12, 14, 20, 22, 24, 26, 28, 30):
        # Give the downbeat weight without another midrange chord hit.
        s.drum(b, "low_tom", 84, .5, .21, duration=.53)
    if not thin and i not in BELL_BARS:
        # Backbeat palm hits stay out of the way of fresh lead notes.
        for off in (1, 3):
            if (end and off == 3) or off in attacks:
                continue
            s.note("electric_guitar", b+off, move(root, 12), .32, 88, .63, .19,
                   articulation="palm_mute", drive=.48, release=.043)
        if i % 8 == 0:
            s.drum(b, "open_close_hat", 80, .37, .26, duration=.56)
    # A single dry snare on two and four, with no flams or displaced accents.
    if not thin:
        for off in (1, 3):
            if end and off == 3:
                continue
            s.drum(b+off, "snare", 90, .46 if off in attacks else .58, -.13, duration=.36)
    elif i != 16:
        s.drum(b+2, "rimshot", 76, .38, -.12, duration=.31)
    if i not in BELL_BARS:
        for off in (.5, 1.5, 2.5, 3.5):
            if off in feet or (end and off >= 2):
                continue
            gain = .043 if off in attacks or thin else .106
            s.note("hat", b+off, 6200, .135, None, gain, .34)
        if end:
            if 2.5 not in attacks:
                s.drum(b+2.5, "high_tom", 78, .49, .17, duration=.57)
            s.drum(b+3, "low_tom", 86, .59, -.19, duration=.74)


def skirmish_v3():
    s = Score(128, 4, 32, 89, .16, 1.21, -1.2)
    palette(s)
    music = bars(A + B + C + RETURN, 4)
    for i, phrase in enumerate(music):
        groove(s, i, tune(s, i, phrase))
    # Keep the natural velocity variation but remove per-layer timing jitter.
    for event in s.data["events"]:
        event["at"] = round(2*event["at"])/2
    return s.data


def render_tracks(score, out):
    """Render the loop and two separable stems at the very same gain."""
    out.mkdir(parents=True, exist_ok=True)
    full = out/"05-skirmish-v03.wav"
    lead = out/"05-skirmish-v03-lead.wav"
    backing = out/"05-skirmish-v03-backing.wav"
    mix = mix_project(score)
    export(mix, full, score["peak_db"])
    full.with_suffix(".json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
    scale = (32767 * 10**(score["peak_db"]/20)) / np.abs(mix).max()
    del mix
    # Render the single deterministic lead group, then take the residual in
    # PCM. The two stems sum to the exported game loop, including the tails.
    solo = [e for e in score["events"] if e.get("part") in LEAD]
    melody = np.rint(mix_project(dict(score, events=solo))*scale)
    save_preview(lead, melody)
    save_preview(backing, read(full)-melody)
    return full, backing, lead


def levels(x):
    """Switch via the rhythm stem, never through a duet of the two tunes."""
    angle = np.minimum(1, 2*x)*np.pi/2
    return np.cos(angle), np.sin(angle), np.sin(np.maximum(0, 2*x-1)*np.pi/2)


def round_trip(paths):
    tracks = [read(path) for path in paths]
    if any(track.shape != (32*BAR, 2) for track in tracks):
        raise ValueError("All three tracks must run for 32 bars at 48 kHz")
    bar = np.arange(16*BAR)/BAR
    phase = np.clip(bar-4, 0, 1) - np.clip((bar-11)/2, 0, 1)
    weights = levels(phase**2*(3-2*phase))
    demo = sum(track[:len(bar)]*w[:, None] for track, w in zip(tracks, weights, strict=True))
    demo[-RATE//2:] *= np.linspace(1, 0, RATE//2)[:, None]
    return demo


def player(out, paths):
    template = Path(__file__).with_name("crossfade.html").read_text(encoding="utf8")
    template = template.replace("<!-- optional-lead -->",
                                '<script id="lead-data" type="application/octet-stream">{{LEAD_WAV}}</script>')
    for token, path in zip(("VILLAGE_WAV", "BATTLE_WAV", "LEAD_WAV"), paths, strict=True):
        template = template.replace("{{"+token+"}}", base64.b64encode(path.read_bytes()).decode())
    (out/"Tidebell-live-v03.html").write_text(template, encoding="utf8")


def previews(root, new, backing, lead):
    out = new.parent
    village = root / "village/output/01-village.wav"
    if village.exists():
        sources = (village, backing, lead)
        save_preview(out/"05-village-roundtrip-v03.wav", round_trip(sources))
        player(out, sources)
    previous = out/"05-skirmish-v02.wav"
    if previous.exists():
        # First eight bars of each edition. Match the excerpt loudness after fades.
        save_preview(out/"05-skirmish-compare-v03.wav", np.concatenate([
            excerpt(previous, 0, 15, 0), excerpt(new, 0, 15, 0)]))
    field = root / "field/output/02-field.wav"
    boss = root / "battle/output/04-battle-v03.wav"
    if field.exists():
        save_preview(out/"05-field-to-skirmish-v03.wav", np.concatenate([
            excerpt(field, 16, 8, fade_out=.18), excerpt(new, 0, 15, fade_out=.21),
            excerpt(field, 24, 8, fade_out=.42)]))
    if boss.exists():
        save_preview(out/"05-skirmish-and-boss-v03.wav", np.concatenate([
            excerpt(new, 0, 12, 0), excerpt(boss, 0, 12, -.2)]))
    if all(path.is_file() for path in (village, field, boss, root/"battle/output/04-entry-v03.wav",
                                        root/"output/coda.wav", root/"dungeon/output/03-dungeon.wav")):
        listening_edits(root, new, boss, suffix="-v03")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT, help="Base directory of Tidebell renders")
    root = parser.parse_args().out
    paths = render_tracks(skirmish_v3(), root / "skirmish/output")
    print(*paths, sep="\n")
    previews(root, *paths)


if __name__ == "__main__":
    main()
