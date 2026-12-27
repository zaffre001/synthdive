"""Window Seat. Two written melodies over two piano accompaniments in 6/8."""
import json
from pathlib import Path

from synthdive import render


# One row per bar. Each note gives its onset and length in eighths, pitch and touch.
FIRST_LINE = (
    ((0, 1, "A4", 68), (1, .9, "B4", 63), (2, 2.8, "F#5", 73), (5, .85, "E5", 67)),
    ((0, 2.7, "E5", 69), (3, .9, "C#5", 65), (4, 1.6, "A4", 61)),
    ((0, 1, "F#4", 63), (1, .9, "A4", 66), (2, 2.8, "D5", 71), (5, .85, "C#5", 64)),
    ((0, 2.7, "B4", 68), (3, .9, "A4", 63), (4, 1.6, "G4", 60)),
    ((0, 1, "A4", 68), (1, .9, "B4", 63), (2, 2.8, "F#5", 73), (5, .85, "E5", 67)),
    ((0, 2.7, "E5", 69), (3, 2.6, "D5", 65)),
    ((0, 1, "F#5", 73), (1, .9, "E5", 66), (2, 2.8, "D5", 68), (5, .85, "A4", 63)),
    ((0, 2.7, "B4", 69), (3, .9, "D5", 65), (4, 1.6, "B4", 62)),
    ((0, 1, "G4", 62), (1, .9, "B4", 64), (2, 2.8, "D5", 70), (5, .85, "B4", 65)),
    ((0, 2.7, "A4", 66), (3, .9, "G4", 61), (4, 1.6, "E4", 56)),
)

# Leave room before the leap. Play the E across the bar line just once.
CALL = ((1, .86, "A4", 65), (2, .87, "B4", 62), (3, 1.86, "F#5", 75), (5, 3.6, "E5", 67))
REVISED_LINE = (
    CALL,
    ((3.04, .94, "C#5", 64), (4.07, .43, "B4", 58), (4.54, .81, "A4", 60)),
    ((0, 1.45, "F#4", 62), (1.5, .45, "A4", 59), (2, 2.73, "D5", 71), (5, .92, "C#5", 62)),
    ((0, 3.65, "B4", 64),),
    CALL,
    ((3.05, 1.72, "D5", 63),),
    ((.09, 3.36, "A5", 70), (3.53, .43, "G5", 60), (4, .93, "F#5", 66), (5, .96, "E5", 62)),
    ((0, 2.5, "D5", 68), (3, 1.8, "B4", 62)),
    ((1, .95, "F#4", 60), (2, .93, "G4", 62), (3, 1.84, "D5", 69), (5, 3.33, "B4", 63)),
    ((3.04, .87, "A4", 62), (4, 1.17, "E4", 59)),
)

# Bass and three inner voices. Play the same accompaniment rhythm in both takes.
FIRST_CHORDS = (
    "D3 A3 D4 F#4", "A2 E3 A3 C#4", "B2 F#3 B3 D4", "G2 D3 G3 B3",
    "D3 A3 D4 F#4", "G2 D3 B3 D4", "D3 F#3 A3 D4", "B2 F#3 B3 D4",
    "E2 E3 G3 D4", "A2 E3 G3 C#4",
)
REVISED_CHORDS = (
    "D3 A3 C#4 F#4", "C#3 E3 A3 B3", "B2 F#3 A3 D4", "A2 G3 B3 D4",
    "B2 G3 B3 D4", "Bb2 G3 Bb3 D4", "A2 F#3 A3 D4", "G#2 E3 G#3 D4",
    "G2 E3 G3 D4", "A2 E3 G3 C#4",
)
INNER_ONSETS = (
    (1, 2, 3), (.07, 1, 3), (1, 3, 4), (1, 2, 3),
    (1, 2, 3), (.07, .13, 1), (1, 2, 3), (.07, .13, 1),
    (1, 2, 3), (.07, .13, 3),
)


def score(line, chords):
    events = []

    def note(part, at, length, pitch, velocity):
        # SynthDive measures beats in quarter notes even in compound meter.
        events.append(dict(part=part, at=round((6*bar+at)/2, 4), duration=round(length/2, 4),
                           pitch=pitch, velocity=velocity))

    for bar, (phrase, voicing, onsets) in enumerate(zip(line, chords, INNER_ONSETS, strict=True)):
        for event in phrase:
            note("melody", *event)
        bass, *inner = voicing.split()
        note("bass", 0, 5.66, bass, 60)
        for pitch, at, v in zip(inner, onsets, (52, 56, 51), strict=True):
            note("inner", at, 5.78-at, pitch, v)

    parts = {part: dict(layers=[dict(voice="piano", gain=gain, pan=pan, release=.55)])
             for part, gain, pan in (("melody", .91, .1), ("inner", .77, -.05), ("bass", .7, -.16))}
    return dict(kind="bgm", bpm=80, length=30, room=.24, reverb_seconds=1.95, parts=parts,
                events=sorted(events, key=lambda e: e["at"]))


def main():
    out = Path(__file__).with_name("output")
    # Match these four piano renders at approximately -16.5 LUFS.
    for label, line, chords, peak in (("first", FIRST_LINE, FIRST_CHORDS, -2.1),
                                      ("melody", REVISED_LINE, FIRST_CHORDS, -2),
                                      ("harmony", FIRST_LINE, REVISED_CHORDS, -2.9),
                                      ("window-seat", REVISED_LINE, REVISED_CHORDS, -2.1)):
        project = dict(score(line, chords), peak_db=peak)
        report = render(project, out/f"{label}.wav", cc0_only=True)
        (out/f"{label}.json").write_text(json.dumps(project, indent=2)+"\n", encoding="utf8")
        print(label, report["seconds"], report["rms_dbfs"], report["boundary_delta"])


if __name__ == "__main__":
    main()
