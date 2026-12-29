**English** · [한국어](BATTLE.md)

# The Black Gate · orchestral version for a boss battle

The starting point is the first phrase of The Black Gate, an existing piece for unaccompanied choir. The request was for the grand and tragic mood of "Crow Cruach (God of Death)" (크로우 크루아흐 (죽음의 신)) from Nexon's *Vindictus* (*마비노기 영웅전*). With that in mind, a separate melody and arrangement were written. The score and audio of the reference were not used.

**Where the audio is**: the first 45 seconds play on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen). The files under `output/v3/` are made by rendering and are not kept in the repository, so this page gives their paths instead of links. The command in [Mix and score](#mix-and-score) makes them.

## Playing it in battle

| File | Length | Use |
| --- | --- | --- |
| `black-gate-boss.wav` | 1 minute 46.50 seconds | A complete performance for listening. The timpani enter first and the last chorus closes in D minor. |
| `black-gate-loop.wav` | 1 minute 38.82 seconds | A 56-bar battle theme. The game loops the entire file. |

Both files are 48 kHz, stereo, 16-bit PCM. In the game file, the resonance of the last bar carries on into the first. Turn on looping for the entire range in the game. The start frame is 0 and the end frame is 4,743,529, with the end value excluded. The tempo is 136 BPM in quarter notes, in 4/4, and the first strong beat comes about 79 ms after the start of the file. If you align to frame 0, the early attacks of each part are preserved too.

## Where to listen

| Bars | Start, listening version | Start, game version | What happens |
| --- | --- | --- | --- |
| 1–12 | 1.21 seconds | 0.08 seconds | The four voice parts answer each other over low strings and timpani. |
| 13–20 | 22.39 seconds | 21.26 seconds | The horn spreads the opening leap into a long melody, and the choir returns. |
| 21–28 | 36.51 seconds | 35.37 seconds | The male voices and low brass drive forward, dividing eight beats into 3+3+2. |
| 29–36 | 50.63 seconds | 49.49 seconds | The timpani step back, and a solo violin and cello trade the melody. |
| 37–44 | 64.74 seconds | 63.61 seconds | The brass climb over a bass that descends by semitones. |
| 45–56 | 78.86 seconds | 77.73 seconds | High strings and trumpet join the first chorus. The last A chord calls for the next first beat. |

## Mix and score

`output/v3/stems/` has five stereo WAVs as long as the game loop. `choir` is the choir and its breaths, `strings` the string section, `brass` the horn, trumpet, trombone and tuba, `timpani` the timpani, and `percussion` the bass drum and cymbals. Start the five files at the same moment and leave each track's fader at 0 dB to reproduce the full mix. Turn off normalization of individual files, and mute the file with the full mix. The shared reverb and the equalization are already applied to each part. No compressor or soft clipping was used.

Edit the whole arrangement in [battle.py](battle.py) and the original vocal phrases in [score.py](score.py). From the root of the SynthDive repository, the following command makes the scores, WAVs, stems and archive again. Output files with the same names are updated.

```sh
python3 -m examples.choir.render_battle
```

The two JSON scores open in SynthDive as they are. If you want to edit the JSON directly, copy it to another path first. Played with the default renderer, it sounds as it did before the final EQ and the adjustment of the stereo width of the low end. The code below also applies the [final mix](render_battle.py) to a copied loop score.

```python
import json
from pathlib import Path
from examples.choir.render_battle import build

build(json.loads(Path("edited-loop.json").read_text()), Path("output/edited"))
```

## Sources of the recordings

The singers' vowels and breaths are from VocalSet v1.2, the strings, brass and timpani from VSCO 2 CE, and the bass drum and cymbals from VCSL. The timpani crescendo rolls use a recording by hallkev, and the legato brass uses excerpts recorded by TaranP and MTG. When you distribute it in a game, include the authors, sources, licenses and edits in your audio credits. The render writes them to `output/v3/CREDITS.txt`.
