"""Regenerate the three piano studies and the arrangement with python3 -m examples.sketch.render."""
import json
from pathlib import Path

from synthdive import preset, render

OUT = Path(__file__).with_name("output")


def arrange(score):
    """Retain the opening of B. Leave space for a bass answer on its return."""
    parts = {
        "melody": dict(layers=[dict(voice="vibraphone", gain=.68, pan=.15, release=.38),
                               dict(voice="dx7_epiano_bright_hexter", gain=.65, pan=-.09, release=.29)],
                       effects=dict(delay=.75, delay_mix=.16, delay_feedback=.23, reverb_send=1.25)),
        "chords": dict(layers=[dict(voice="dx7_epiano_1_hexter", gain=.64, pan=-.21, release=.4)],
                       effects=dict(chorus=.32, highpass=126, lowpass=4400)),
        "bass": dict(layers=[dict(voice="finger_bass", gain=1.2, release=.1)],
                     effects=dict(reverb_send=.1)),
    }
    events = [e for e in score["events"] if e["part"] == "melody"
              and (e["at"] < 8 or 16 <= e["at"] < 19.75 or e["at"] >= 24)]

    # Delay the answer, reach a single high C, then pass the line down.
    for at, pitch, length, velocity in (
        (8.55, "Eb5", .37, 76), (9.28, "G5", .2, 70), (9.53, "Ab5", .61, 86),
        (10.55, "C6", 1.28, 81), (12.29, "A5", .19, 67), (12.55, "F5", .74, 83),
        (13.78, "D5", 1.15, 76), (15.55, "Bb4", .27, 62),
        (21.55, "G4", .22, 65), (21.82, "A4", .38, 75), (22.53, "D5", 1.2, 81),
    ):
        events.append(dict(part="melody", at=at, pitch=pitch, duration=length, velocity=velocity))

    # Let the upper chord tones swell in the gaps between phrases.
    for at, notes, length in ((8, "C4 Eb4 G4", 3.71), (11.77, "A3 D4 F4", 3.07),
                              (26.25, "Bb3 D4 F4", 3.65), (30, "Ab3 C4 Eb4", 1.61)):
        for i, pitch in enumerate(notes.split()):
            events.append(dict(voice="pad", pitch=pitch, at=at, duration=length,
                               gain=.052, pan=(i-1)*.65))

    # A pedal on C at first. Reharmonize the same figure over Eb, D and A.
    for at, notes, length in (
        (.03, "Eb3 Bb3 D4 G4", 1.22), (1.79, "G3 Bb3 D4", .35),
        (3.77, "F3 A3 D4 G4", 1.58), (6.55, "F3 A3 D4", .36),
        (8, "G3 C4 Eb4 Bb4", 2.25), (10.8, "C4 Eb4 G4", .46),
        (11.77, "F3 A3 C4 D4", 1.65), (14.54, "A3 C4 D4", .32),
        (16, "G3 Bb3 D4 F4", 1.36), (18.26, "F3 Bb3 D4", .54),
        (19.78, "F3 A3 C4 G4", 1.8), (23.54, "F3 Bb3 D4", .24),
        (24.55, "F3 Bb3 D4 G4", .88), (26.25, "F3 Bb3 D4", .52),
        (28.04, "G3 Bb3 D4 F4", 1.54), (30, "F3 Ab3 C4 Eb4", 1.37),
    ):
        for i, pitch in enumerate(notes.split()):
            events.append(dict(part="chords", at=round(at+.011*i, 3), pitch=pitch,
                               duration=length, velocity=79-3*i))

    for bar, (line, kicks) in enumerate((
        ([(0, "C2", 1.28), (1.55, "G2", .33), (2.78, "Bb1", .2)], (0, 1.55, 2.78)),
        ([(0, "C2", .85), (1.77, "C3", .26), (2.55, "G2", .75)], (0, 2.55)),
        ([(0, "Ab1", 1.87), (2.55, "Eb2", .34), (3.55, "A1", .35)], (0, 1.78, 2.55)),
        ([(0, "Bb1", 1.4), (1.78, "F2", .55), (2.55, "D2", .84)], (0, 2.55)),
        ([(0, "Eb2", 1.4), (2.25, "D2", .92)], (0, 2.25)),
        ([(0, "A1", .8), (1.05, "E2", .2), (1.33, "F2", .4), (2, "G2", .31),
          (2.55, "A2", .34), (3.28, "Bb2", .45)], (0, 1.33, 2.55)),
        ([(0, "C2", 1.36), (1.78, "G2", .46), (2.55, "Bb1", .57)], (0, 1.78, 2.55)),
        ([(0, "C2", 1.49), (2, "Db2", 1.34)], (0, 2)),
    )):
        for beat, pitch, length in line:
            events.append(dict(part="bass", pitch=pitch, at=4*bar+beat, duration=length,
                               velocity=94 if beat == 0 else 83))
        hats = (0, .55, 1, 1.55, 2, 2.55, 3, 3.55) if bar != 4 else (.55, 1.55, 2.55, 3.55)
        for piece, beats, level in (("kick", kicks, 1.1), ("cross_stick", (1.03, 3.03), .50),
                                    ("closed_hat", hats, .29)):
            for beat in beats:
                if bar in (3, 7) and beat >= 3:
                    continue
                velocity = 90 if beat < 1.5 else 81
                if piece == "closed_hat":
                    velocity = 60 if beat % 1 else 73
                events.append(dict(voice="drums", at=4*bar+beat, piece=piece, gain=level,
                                   pan=.3 if piece == "closed_hat" else 0, velocity=velocity))
    return dict(score, parts=parts, events=sorted(events, key=lambda e: e["at"]),
                room=.14, reverb_seconds=1.35, soft_clip=.78)


def main():
    a = preset("nocturne", bpm=96)
    b = preset("sketch", seed=7)
    c = preset("sketch", seed=22)
    # Match these particular renders to C (about -16.2 LUFS, FFmpeg ebur128).
    for label, score, peak in (("A", a, -2.1), ("B", b, -1.9), ("C", c, -1), ("D", arrange(b), -2.1)):
        score = dict(score, peak_db=peak)
        report = render(score, OUT/f"{label}.wav", cc0_only=True)
        (OUT/f"{label}.json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
        print(label, report["seconds"], report["rms_dbfs"], report["boundary_delta"])


if __name__ == "__main__":
    main()
