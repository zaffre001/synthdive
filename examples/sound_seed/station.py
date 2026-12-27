"""Two original arrangements for the four-bar D-major sketch in motif.json."""
import argparse
import json
from pathlib import Path

from synthdive import render
from synthdive.parts import key, name

# Bass, fifth or inversion, two inner voices, colour note. The last two
# beats of each turnaround are left open for the first note of the loop.
VOICINGS = {
    "D": "D2 A2 F#3 A3 E4",
    "D/F#": "F#2 A2 D3 A3 E4",
    "Bm": "B1 F#2 D3 A3 F#4",
    "G": "G2 D3 F#3 B3 D4",
    "F#m": "F#2 C#3 E3 A3 C#4",
    "Em": "E2 B2 G3 B3 D4",
    "A": "A2 E3 G3 C#4 E4",
    "A/G": "G2 E3 A3 C#4 E4",
    "Asus": "A2 E3 G3 B3 D4",
    "F#sus": "F#2 C#3 E3 B3 C#4",
}
DAY = "D Bm G D/F# Bm F#m Em D/F# G A/G F#m Bm D Bm Em D".split()
NIGHT = "Bm G Em Bm G D/F# Em Bm G A/G F#m Bm G D/F# Em Bm".split()
SCALE = "D E F# G A B C#".split()


def third(pitch):
    degree = SCALE.index(pitch[:-1])
    return name(key(pitch) + (4 if degree in (0, 3, 4) else 3))


def compose(motif, night=False):
    """Start with the transcription, then vary the theme and write a contrasting middle."""
    if motif.get("kind") != "bgm" or motif["length"] != 16 or not motif["events"]:
        raise ValueError("This arrangement expects a four-bar theme in D major")
    if any(e["pitch"][:-1] not in SCALE or not 60 <= key(e["pitch"]) <= 71
           for e in motif["events"]):
        raise ValueError("Use D major notes within C#4–B4 for these voicings")
    events = []

    def play(voice, beat, pitch, duration, velocity, gain, pan, release=None):
        event = dict(at=round(beat, 4), voice=voice, pitch=pitch, duration=round(duration, 4),
                     velocity=velocity, gain=gain, pan=pan)
        if release is not None:
            event["release"] = release
        events.append(event)

    # The first statement keeps all 13 attacks. A second voice picks up the
    # melody a third higher. The return gives the end of the phrase more space.
    for e in motif["events"]:
        t, p, length, v = (e[k] for k in ("at", "pitch", "duration", "velocity"))
        higher = name(key(p) + 12)
        if night:
            play("piano", t, p, length + .15, v-18, .94, .07, 1.1)
            play("harp", 16+t, third(p), length+.12, v-13, .81, -.09, 1.2)
            play("piano", 48+t, higher, length+.2, v-21, .89, .09, 1.2)
        else:
            play("marimba", t, p, length, v, .91, .06)
            play("clarinet", 16+t, third(p), length*.95, v-12, .65, -.13, .21)
            play("marimba", 48+t, higher, length, v-4, .76, .06)
            if t in (0, 1.5, 4.5, 8, 9.5, 12):
                play("piano", 48+t+.015, p, length, v-9, .57, -.17)

    # A more lyrical answer, stretching the repeated notes and the upward leap.
    bridge = [
        (0, "B4", .9), (1.5, "B4", .45), (2, "A4", .49), (2.5, "D5", 1.22),
        (4, "C#5", 1.38), (5.5, "A4", .44), (6, "E4", 1.4),
        (8, "F#4", .8), (9, "A4", .43), (9.5, "C#5", .94), (10.5, "B4", .44),
        (11, "A4", .86), (12, "F#4", 1.64), (14, "E4", .49), (14.5, "D4", .77),
    ]
    for at, p, length in bridge:
        v = 78 if length > .7 else 70
        if night:
            play("clarinet", 32+at, p, length, v-9, .52, -.16, .33)
        else:
            play("flute", 32+at, p, length, v+4, .83, .09, .25)
            play("piano", 32+at+.018, p, length, v-6, .47, -.17)

    # Short replies in the original gaps. At night the replies are farther apart.
    for bar, line in [(1, "A4 B4 D5"), (3, "E5 C#5 A4"), (5, "C#5 E5 A4"),
                      (7, "D5 C#5 A4"), (13, "A4 F#4 E4")]:
        if night and bar in (3, 5):
            continue
        for j, p in enumerate(line.split()):
            at = bar*4 + (2.5, 3, 3.5)[j]
            play("piano" if night else "harp", at, p, .45, 59 if night else 74-j*3,
                 .53 if night else .68, .31, .8)

    for bar, chord in enumerate(NIGHT if night else DAY):
        t = bar * 4
        turn = bar in (3, 7, 15)
        section = bar // 4
        bass, fifth, mid, top, colour = VOICINGS[chord].split()
        target = "F#sus" if night else "Asus" if bar == 15 else "A"
        other = VOICINGS[target].split() if turn else [bass, fifth, mid, top, colour]
        if night:
            # Sparse left hand, wide-spaced arpeggios and a quiet string swell.
            play("piano", t, bass, 1.94 if turn else 3.7, 61, .6, -.12, .92)
            hand = "piano" if section == 1 else "harp"
            pattern = [(.52, fifth), (1.04, mid), (1.55, top)]
            if turn:
                play("piano", t+2, other[0], 1.81, 57, .55, -.12, .82)
                pattern += [(2.55, other[1]), (3.04, other[2])]
            else:
                pattern += [(2.53, colour), (3.03, top), (3.52, mid)]
            for j, (at, p) in enumerate(pattern):
                if (section == 0 and j > 3) or (bar in (7, 15) and j >= 4):
                    continue
                play(hand, t+at, p, min(1.63, 4-at), 57-j%3*3, .48, -.32, .72)
            if bar >= 2 and bar != 15:
                for j, p in enumerate((mid, top, colour)):
                    play("strings", t+.065, p, 1.78 if turn else 3.78,
                         47 if section != 2 else 55, .17, -.46+.4*j, .72)
        else:
            # A two-beat bass and light offbeats mirror a moving carriage.
            play("pizzicato", t, name(key(bass)+12), .84, 82, .68, -.12)
            play("finger_bass", t, bass, 1.32, 75, .52, -.04)
            step = other[0] if turn else fifth
            play("finger_bass", t+2, name(key(step)-12) if key(step) > 48 else step, .84, 68, .48, -.04)
            if bar % 4 != 3:
                play("pizzicato", t+2.52, name(key(fifth)+12), .38, 68, .53, -.18)
            for off, notes in [(.51, (mid, top, colour)), (2.53, other[2:])]:
                if section == 2 and off > 2:
                    continue
                for j, p in enumerate(notes):
                    play("acoustic_guitar", t+off+.023*j, p, .63, 68-j*2, .53, -.34)
            if section == 2:
                for j, p in enumerate((mid, top, colour)):
                    play("strings", t+.024, p, 3.72, 56, .19, -.32+.3*j, .67)
            if section in (1, 3):
                for j, p in enumerate((fifth, top, mid, other[3])):
                    play("piano", t+.03+j, p, .66, 57+j%2*4, .43, .24)
            if bar != 15:
                for j in range(8):
                    if section == 0 and j%2 == 0:
                        continue
                    events.append(dict(voice="shaker", at=t+j*.5+.012*(j%2), pan=.38,
                                       velocity=(72, 49, 58, 63)[j%4], gain=.31))
    events.sort(key=lambda e: e["at"])
    return dict(kind="bgm", bpm=80 if night else motif["bpm"], length=64, seed=17,
                room=.28 if night else .165, reverb_seconds=2.7 if night else 1.4,
                peak_db=-3.3 if night else -4.7, events=events)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motif", type=Path, default=Path(__file__).with_name("motif.json"))
    parser.add_argument("--output", type=Path, default=Path("output/sound-seed"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.motif.resolve() in {(args.output / f"{stem}.json").resolve() for stem in ("day", "night")}:
        parser.error("Choose a different output folder to keep the input theme")
    theme = json.loads(args.motif.read_text(encoding="utf-8"))
    for stem, score in [("motif", theme), ("day", compose(theme)), ("night", compose(theme, True))]:
        target = args.output / (stem+".json")
        if target.resolve() != args.motif.resolve():
            target.write_text(json.dumps(score, indent=2)+"\n", encoding="utf-8")
        print(render(score, target.with_suffix(".wav")))
