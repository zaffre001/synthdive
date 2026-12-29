**English** · [한국어](README.md)

# Writing different loops with the same piano

Run `python3 -m examples.sketch.render` from the repository root, and scores and WAVs appear in `output/` of this folder. They are not kept in the repository, so paths are given below instead of links. Each of the four files is 8 bars of 4/4 at 96 BPM, one loop of 20 seconds. In this example only, the integrated loudness was set to about −16.2 LUFS.

First listen to A (`output/A.wav`), B (`output/B.wav`) and C (`output/C.wav`) at the same volume. When a loop ends and goes back to the first bar, which rhythm of the phrase you just heard can you recall? Then check in D (`output/D.wav`) how far you can still hear the same phrase.

| Score | Starting point | Where to listen again |
| --- | --- | --- |
| A<br>`output/A.json` | The existing piano piece `nocturne`, set to the same tempo. | Follow the low note of each bar and the left hand that rises and falls above it. |
| B<br>`output/B.json` | `sketch`, seed 7 | In bars 1–2 the bass stays on C while only the chords above it change. In bar 5 the first phrase returns. The D♭ at the end falls to the C of the next loop. |
| C<br>`output/C.json` | `sketch`, seed 22 | In the first bar the accompaniment starts first. In the second half of bar 4, the D of the B♭ major chord falls to D♭. In the last two bars, the chords last 3, 3 and 2 beats. |
| D<br>`output/D.json` | [An arrangement edited by hand](render.py), based on B | The melody of the first two bars was kept. In bar 5, the bass falls from E♭ to D under the same rhythm. In bar 6, the bass answers where the main melody leaves a gap. |

A is an existing piece, for comparison. Which version the user had heard before was not confirmed. B and C change the melody and the accompaniment together, so do not read either one as what decided a preference. Continue from the [record of versions and listening](context.json) (in Korean).

## Change one motif and listen again

`sketch` makes the first phrase by choosing a short rhythm and a contour separately. It combines progressions for each phrase from four harmonic designs, and adjusts the melody to the neighboring pitches and the chord. Short non-chord tones move by one or two semitones into a chord tone. When it chooses the last note, it also considers the distance back to the first. The same seed and length give the same score.

This example empties the first beat of bar 5 in B. The bass and chords stay as they are, and you hear the difference when the melody enters late in the same place.

```sh
python3 - <<'PY'
import json
from pathlib import Path
from synthdive import preset, render

score = preset("sketch", seed=7, bars=8)
melody = [e for e in score["events"] if e["part"] == "melody"]
render(dict(score, events=melody), "output/solo.wav")
score["events"] = [e for e in score["events"]
                   if e["part"] != "melody" or not 16 <= e["at"] < 17]
render(score, "output/space.wav")
Path("output/space.json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
PY
```

`melody`, `chords` and `bass` are independent parts. To give one to another instrument, check `layers` and the range of that part. The solo WAV is normalized separately from the full mix, so use the original score when you put them back together. To move away from the existing progression, rewrite the bass and inner voices by hand, following [comparing melodies and progressions](../../docs/composition/README.en.md#melody).
