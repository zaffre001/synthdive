**English** · [한국어](README.md)

# One action, three sounds

**Where the audio is**: all 15.9 seconds of the comparison play on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen). The files under `output/` are made by rendering and are not kept in the repository, so this page gives their paths instead of links. The last command in [Make it again](#make-it-again) makes them.

- `output/SynthDive-SFX.html`: the comparison player
- `output/compare.wav`: everything in a row, 15.9 seconds
- [Record of drafts and feedback](context.json) (in Korean)

In the player, press a **row name** to hear one action in the order cartoon → realistic → sci-fi. A **column name** plays the six actions as they would follow one another in one game. Press a waveform to hear only that sound and save it as a WAV. The player works offline in a browser, and its interface is in Korean.

| Action | Cartoon<br>`output/cartoon/preview.wav` | Realistic<br>`output/realistic/preview.wav` | Sci-fi<br>`output/sci-fi/preview.wav` |
| --- | --- | --- | --- |
| Menu move `move` | A small bouncing droplet | A shallow touch on a button | A short sensor signal |
| Select `confirm` | Two high hops | A latch catches after the press | Signals overlap and authenticate |
| Cancel `cancel` | Slides down and drops | Slides shut and stops | Cuts out twice as it descends |
| Item pickup `pickup` | A marimba rises and a bell lingers | Metal shakes inside a pocket | Reception completes after a scan |
| Attack `attack` | The body winds back and swings | A blade cuts the air as it passes | A coil charges and discharges |
| Hit `hurt` | A slap, then a wobble like a spring | The gear rattles after a dull impact | The shield breaks and the signal vanishes |

This comparison assumes three imaginary games. An attack is the action of using a weapon, and a hit is the moment the player takes damage. The realistic style reconstructs each situation from foley recordings and processed noise. No BGM from any particular game is mixed in.

## Make it again

Run these from the root of the SynthDive repository. The last command makes 18 WAVs with their JSON scores, a compilation for each style, the comparison player and a ZIP in this folder's `output/`. If you want to edit a score separately, copy it first.

```sh
python3 -m synthdive sfx attack --style cartoon --seed 7 -o output/swish.wav --score-out output/swish.json
python3 -m synthdive render output/swish.json -o output/replay.wav
python3 -m examples.sfx_styles.render
```

```python
from synthdive import preset, render

score = preset("attack", seed=7, style="sci-fi")
render(score, "output/blast.wav")
```

Each file is 48 kHz, 16-bit stereo. The sources of the recordings, `output/credits.txt`, and the `peak_db` value in each score come with them. When you use the sounds in an actual project, check them together with its BGM, repeated input and the timing of the character's movements.
