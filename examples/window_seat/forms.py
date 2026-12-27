"""New piano loops for Window Seat. Run with python3 -m examples.window_seat.forms."""
import json
from pathlib import Path

from synthdive import render


OUT = Path(__file__).with_name("output") / "forms"


def piano(meter, bpm, right, left, *, release, room, decay, roll):
    """Each pair of rows is one bar. Positions and lengths use the written beat unit."""
    numerator, denominator = meter
    unit = 4 / denominator
    events = []
    for bar, hands in enumerate(zip(right, left, strict=True)):
        for hand, row in zip(("right", "left"), hands):
            for start, length, keys, touch in row:
                for finger, pitch in enumerate(keys.split()):
                    lag = roll * finger * bpm / 60
                    events.append(dict(part=hand, pitch=pitch, velocity=touch-finger,
                                       at=round((bar*numerator + start)*unit + lag, 4),
                                       duration=round(length*unit - lag, 4)))
    parts = {hand: dict(layers=[dict(voice="piano", pan=pan, release=release)])
             for hand, pan in (("right", .11), ("left", -.13))}
    return dict(kind="bgm", length=len(right)*numerator*unit, bpm=bpm, parts=parts,
                room=room, reverb_seconds=decay, events=sorted(events, key=lambda e: e["at"]))


def empty_chair():
    """빈 의자. 4/4. The tune begins below the chords and changes hands in bar four."""
    left = (
        ((0, 2.18, "F3", 62), (2.26, .61, "Eb3", 59), (3.04, .9, "Ab2", 58)),
        ((.04, 2.29, "Bb2", 61), (2.54, 1.21, "C3", 56)),
        ((.05, 1.78, "Db3", 61), (2.03, .7, "Ab3", 64), (2.83, .9, "F3", 61)),
        ((0, 3.36, "Bb2 F3", 52),),
        ((.02, 1.81, "Ab2 Eb3", 51), (2.04, 1.82, "Gb2 Db3", 54)),
        ((0, 3.55, "E2 B2", 55), (1.49, 1.75, "G#3", 51)),
        ((0, 1.89, "Eb2 Bb2", 53), (2.06, 1.65, "Ab2 Eb3", 52)),
        ((0, 1.67, "Ab3", 65), (1.8, .63, "Gb3", 62), (2.55, 1.84, "Db3", 63)),
        ((.67, 1.78, "Eb3", 60), (2.56, .56, "C3", 55), (3.29, .62, "Db3", 57)),
    )
    right = (
        ((.86, 2.92, "Ab3 Db4 Eb4", 50),),
        ((.52, 1.84, "Gb3 Db4 F4", 53), (2.64, 1.16, "Gb3 Bb3 Eb4", 49)),
        ((.14, 2.43, "C4 Eb4 F4", 51), (3.04, .81, "A3 C4 Eb4", 52)),
        ((.12, 2.53, "F4", 65), (.6, 2.42, "Ab3 Db4", 49),
         (2.81, .43, "Eb4", 60), (3.31, 1.53, "Db4", 62)),
        ((.18, 1.57, "Gb3 Bb3", 50), (1.05, .76, "C4", 59),
         (2.1, 1.67, "Bb3 F4", 55), (2.68, 1.26, "Ab4", 67)),
        ((.09, 1.29, "C#5", 69), (1.52, .44, "B4", 61),
         (2.07, 1.43, "G#4", 63), (2.31, 1.15, "B3 F#4", 49)),
        ((.1, 1.16, "Gb4", 63), (.15, 1.7, "Db4", 48), (1.48, .44, "F4", 59),
         (2.18, 1.53, "Gb3 Bb3 Db4", 54)),
        ((.72, 1.57, "Bb3 Db4 F4", 50), (2.65, 1.51, "Gb3 Bb3 Eb4", 47)),
        ((.8, 2.66, "Ab3 C4 F4", 48),),
    )
    return piano((4, 4), 54, right, left, release=.95, room=.29, decay=2.6, roll=.028)


def escapement():
    """태엽시계. 5/8. Build up the upper ostinato, stop it, then dismantle it."""
    tick = ((0, .45, "B5", 59), (1.98, .48, "E5", 52), (3.01, .85, "F#5", 60))
    echo = ((0, .4, "A5", 57), (2, .42, "F#5", 52), (3.02, .74, "D5", 58))
    right = (
        tick, echo,
        tick, echo,
        ((0, .43, "B5", 59), (1.98, .42, "E5", 53), (3.03, .72, "F#5", 61),
         (4.1, .42, "G5", 53)),
        ((0, .76, "A5", 60), (1.97, .37, "F#5", 53), (3, 1.62, "D5", 59)),
        ((0, .58, "G5", 62), (1.03, .53, "B5", 57), (2, 1.73, "D6", 59), (4, .39, "B5", 51)),
        ((0, .89, "A5", 61), (2.02, .56, "G5", 59), (3.08, .34, "F#5", 52), (4.04, .44, "E5", 55)),
        ((0, .51, "F#5", 60), (1, .42, "G5", 54), (2, 1.86, "B5", 63)),
        ((0, .45, "F#5", 56), (2.04, 2.42, "C#5 E5", 54)),
        (), ((3.02, .34, "F#4", 49), (4, .47, "B4", 53)),
        ((0, .46, "B5", 60), (1, .39, "B4", 48), (1.97, .46, "E5", 54),
         (3.02, .63, "F#5", 60), (4, .52, "B4", 49)),
        ((0, .51, "A5", 58), (1, .45, "A4", 48), (2.01, .4, "F#5", 54),
         (3.02, .82, "D5", 60), (4.06, .45, "A4", 51)),
        ((0, .48, "G5", 58), (1.99, .43, "D5", 51), (3, .84, "E5", 59)),
        ((0, .6, "F#5", 59), (1.98, .42, "C#5", 51), (3, .64, "B4", 56)),
        ((0, .42, "E5", 56), (3, .64, "F#5", 58)),
        ((0, .38, "A5", 52), (3.03, .7, "D5", 53)),
    )
    left = (
        (), ((4.04, .68, "B3", 50),),
        ((0, 2.35, "E3", 57), (1.03, 1.62, "B3 G4", 49), (3, 1.38, "D4", 53)),
        ((0, 2.67, "B2", 55), (1.09, 1.57, "F#3", 50), (3.02, 1.73, "A3", 56)),
        ((0, 1.89, "C3", 57), (2, .77, "B3", 54), (3.06, 1.59, "E4", 56)),
        ((0, 2.58, "D3", 55), (1, .82, "A3", 52), (3, 1.81, "F#4", 56)),
        ((0, 1.69, "G3", 58), (2, 2.5, "B3 E4", 53)),
        ((0, 1.65, "A3", 55), (2.01, 1.77, "C#4 E4", 52)),
        ((0, 1.62, "B3", 57), (2, 2.42, "D4 F#4", 54)),
        ((0, 1.55, "A3", 54), (2, 2.65, "G3", 54)),
        ((.04, 2.12, "F#3", 55), (3, 1.39, "A3", 54)),
        ((.01, 1.69, "C#4", 54), (2.02, 2.2, "D4", 56)),
        ((0, 2.7, "C3", 58), (3, 1.26, "G3 E4", 52)),
        ((0, 2.61, "D3", 55), (3, 1.36, "A3 F#4", 51)),
        ((0, 2.55, "A2", 56), (3, 1.64, "G3 B3", 54)),
        ((0, 2.48, "B2", 58), (3, 1.62, "F#3 A3", 53)),
        ((0, 2.53, "E3", 55), (3.06, .71, "B3", 48)),
        ((0, 1.4, "D4", 51),),
    )
    return piano((5, 8), 100, right, left, release=.21, room=.19, decay=1.32, roll=.009)


def last_waltz():
    """불 꺼진 극장의 왈츠. Eight bars in F, eight in the parallel minor, a varied return."""
    # The turn begins on C. Its pickup lives in the final beat of the file.
    turn = ((.04, 1.39, "C5", 70), (1.53, .41, "Bb4", 62),
            (2, .44, "A4", 64), (2.51, .39, "Bb4", 60))
    theme = (
        turn,
        ((.02, .82, "G4", 66), (1.01, .43, "Bb4", 60), (1.53, .4, "C5", 64),
         (2, .44, "D5", 66), (2.5, .44, "E5", 67)),
        ((.07, 2.28, "F5", 73), (2.51, .41, "D5", 61)),
        ((.04, 1.83, "C#5", 68), (2, .42, "D5", 62), (2.51, .39, "E5", 64)),
        ((.03, 1.32, "A4", 66), (1.54, .41, "F4", 61), (2.04, .85, "D4", 61)),
        ((.03, .92, "G4", 64), (1, .39, "A4", 61), (1.53, .44, "B4", 63),
         (2, .45, "E5", 68), (2.54, 1.43, "D5", 65)),
        ((1.12, .7, "Bb4", 65), (2.05, .85, "G4", 60)),
        ((.07, 1.4, "E4", 61), (2.3, .26, "G4", 58), (2.61, .3, "E4", 57)),
    )
    # The offbeat chords disappear. A slower line in the left hand
    # threads through the rolling eighths, then the dance pauses for a bar.
    middle = (
        ((0, .89, "F4", 64), (1.03, .44, "Ab4", 59), (1.54, .43, "C5", 64),
         (2.06, .38, "Ab4", 60), (2.52, .4, "F4", 57)),
        ((0, .47, "Db4", 59), (.51, .48, "F4", 62), (1, .47, "Bb4", 65),
         (1.53, .42, "C5", 64), (2.01, .44, "Bb4", 61), (2.54, .4, "F4", 59)),
        ((0, .47, "Eb4", 61), (.51, .46, "G4", 62), (1, .47, "Bb4", 64),
         (1.53, .43, "Db5", 67), (2.01, .44, "Bb4", 61), (2.53, .4, "G4", 59)),
        ((.04, 1.46, "C5", 70), (1.6, .36, "Bb4", 61), (2.02, .79, "Ab4", 63)),
        ((0, .46, "Ab4", 60), (.51, .46, "C5", 63), (1, .47, "Eb5", 66),
         (1.52, .42, "F5", 68), (2.02, .43, "Eb5", 62), (2.55, .41, "C5", 60)),
        ((.03, 1.33, "Db5", 65), (1.54, .42, "Bb4", 61), (2.01, .43, "G4", 62), (2.53, .41, "F4", 60)),
        ((.04, 1.84, "Db4", 63), (2.11, .74, "C4", 59)),
        ((2, .41, "G4", 59), (2.55, .39, "Bb4", 64)),
    )
    reprise = (
        turn,
        ((.04, .86, "A4", 66), (1, .45, "C5", 61), (1.5, .43, "D5", 64),
         (2, .44, "E5", 66), (2.53, .41, "F#5", 67)),
        ((.07, 2.76, "G5", 72),),
        ((.09, 1.31, "F5", 68), (1.5, .4, "Eb5", 62), (2.04, .86, "D5", 64)),
        ((.04, 1.34, "C5", 67), (1.54, .41, "A4", 60), (2.04, .86, "F4", 63)),
        ((.03, .9, "Bb4", 65), (1.08, .82, "A4", 61), (2.06, .91, "G4", 62)),
        ((.12, 2.44, "F4", 62),),
        ((.04, 1.52, "E4", 59), (2.03, .43, "G4", 60), (2.52, .43, "Bb4", 62)),
    )

    def dance(low, second, third, weight=55):
        return ((0, 1.37, low, weight+3), (.95, .78, second, weight-3), (2.04, .61, third, weight-6))

    left = (
        dance("F2", "A3 C4", "A3 C4"), dance("E2", "G3 Bb3", "Bb3 C4", 53),
        ((0, 1.55, "D3", 57), (.95, 1.19, "F3 A3 C4", 50)),
        dance("C#3", "E3 G3 A3", "G3 A3", 52),
        dance("D3", "F3 A3", "F3 A3", 54), dance("B2", "F3 G3", "F3 B3", 53),
        dance("C3", "F3 Bb3", "F3 D4", 52), ((0, 2.38, "C3 G3 Bb3", 49),),
        ((0, 2.78, "F3 Ab3", 55),),
        ((.02, 2.79, "Bb2 F3", 54),),
        ((0, 2.73, "Eb3 G3", 54),),
        ((.01, 2.82, "Ab2 Eb3", 55), (1.02, 1.74, "G3", 50)),
        ((.01, 2.68, "Db3 F3", 55),),
        ((0, 2.54, "G2 F3", 54), (1.02, 1.48, "Bb3", 50)),
        ((0, 2.87, "C3 G3 Bb3", 52),),
        ((.08, 1.26, "E3 Bb3", 47),),
        dance("F2", "A3 C4", "A3 C4"), dance("F#2", "A3 C4", "A3 D4", 54),
        ((0, 1.72, "G2", 58), (.97, 1.45, "Bb3 D4", 50), (2.07, .51, "F4", 44)),
        dance("Eb3", "G3 Bb3", "G3 Bb3", 53),
        dance("C3", "F3 A3", "F3 C4", 53), dance("Bb2", "D3 F3", "E3 C4", 52),
        ((0, 2.56, "A2 F3", 51), (.97, .83, "C4", 50), (2, .68, "A3", 48)),
        ((0, 1.83, "C3 G3 Bb3", 51),),
    )
    return piano((3, 4), 135, theme+middle+reprise, left, release=.47, room=.21, decay=1.8, roll=.011)


def save(title, piece, peak_db):
    piece = dict(piece, peak_db=peak_db)
    result = render(piece, OUT/f"{title}.wav", cc0_only=True)
    (OUT/f"{title}.json").write_text(json.dumps(piece, indent=2)+"\n", encoding="utf8")
    print(title, result["seconds"], result["rms_dbfs"], result["boundary_delta"])


if __name__ == "__main__":
    # Match the integrated levels of these performances at about -16.5 LUFS.
    save("empty-chair", empty_chair(), -1.1)
    save("escapement", escapement(), -1.7)
    save("last-waltz", last_waltz(), -3.0)
