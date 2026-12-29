**English** · [한국어](README.md)

# Orbit 7 · the realistic revision, heard from inside the helmet

A station recovery worker operates a wrist terminal and loads a battery. When a security drone appears, they fire a coilgun twice. They take one hit on the shield and return fire. Each scene is 6.6 seconds long, with the same input timing and the same station ambience.

**Where the audio is**: the scene comparison of the first version plays on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen). The files under `output/` are made by rendering and are not kept in the repository, so this page gives their paths instead of links. The first command in [Mix and editing](#mix-and-editing) makes them.

- `output/Orbit7-Helmet.html`: the new comparison player
- `output/helmet/scene.wav`: the realistic revision
- `output/helmet/before-after.wav`: first realistic version → revision
- `output/helmet/scenes.wav`: cartoon → realistic revision
- `output/helmet/timeline.json`: the input timing
- `output/cabin.wav`: the station ambience

## Differences to listen for

When the two treatments of the first version used the same electronic signals, the feedback was that the difference was small. The realistic revision places the listener inside the helmet. Use **실사 초판 → 수정판** (first realistic version → revision) in the player to hear how the mechanical movement and the space have changed. **무전 끔 → 켬** (radio off → on) compares it with the version that has the receiver turned off, `output/helmet/scene-muted.wav`. The output scale of the mechanical sounds stays the same between the two.

The files for A are in `output/cartoon/` and those for B in `output/helmet/`. The file name is the same in both, and `scene.wav` is the whole scene.

| Action | A · cartoon | B · realistic revision |
| --- | --- | --- |
| Move `move.wav` | A sensor droplet | A contact that catches softly on the left wrist |
| Select `confirm.wav` | A sound that bounces up twice | A switch catches and a radio channel opens |
| Cancel `cancel.wav` | A note that slides down | Friction between parts and a closing contact |
| Load the battery `pickup.wav` | A magnet and a sparkle | Rail friction, then a latch, then a short reception tone |
| Fire the coilgun `attack.wav` | A shot that stretches and springs back | A short discharge and wall reflections, then the metal returning into place |
| Shield hit `hurt.wav` | A membrane that ripples | An impact from the left, then an alarm that enters the helmet |

In the player, an action on the left plays one pair, a waveform plays once, and a column title plays the whole scene. The WAV that compares the actions, `output/helmet/compare.wav`, leaves out the ambience and moves to the next action every 2.2 seconds. Press the ☆ of an action to hear your own combination. Actions you have not chosen play as A in the preview only. Download your choices and notes with **청취 기록 저장** (save listening record) before you close the page. They link to the IDs in the [record of drafts](context.json) (in Korean) and are not sent anywhere automatically.

## Mix and editing

- **body** holds the materials and impacts, made from foley recordings and noise. `output/credits.txt` lists the sources. The wrist button is on the left and the gun on the right. The coilgun discharges at about 43 ms. Reflections 38 ms apart and room reverb were added.
- **radio** holds the connection noise and the short status signals of the equipment. It sits in the center and goes through a 410 Hz high-pass filter and a 3010 Hz low-pass filter, then light saturation. This signal is not sent to the station reverb. No spoken dialogue or BGM is used.
- The output is 48 kHz, 16-bit stereo. Silence was added after each file of the first version and the revision to bring it to 1.2 seconds, and their loudness was compared with FFmpeg ebur128. Measurements of short sound effects are only a reference, and repeated input was also checked by ear.

Run the first command from the repository root to make the audio, the scores, the comparison player and a ZIP. To leave the originals untouched, copy `output/helmet/` with its subfolders before you edit. The second command makes the realistic firing sound again.

```sh
python3 -m examples.orbit7.render
python3 -m synthdive render examples/orbit7/output/helmet/attack.json -o output/coilgun.wav
```

A mix score reads the two WAVs in `stems/` below its own folder. The source scores of each material are next to them. To adjust only the radio, change `level_db` in `parts.radio.effects.chain` of the mix score. The final peak is normalized to `peak_db`, so to keep the original level, match the scale of the whole mix as well.

First version, for reference: `output/Orbit7.html` is the comparison player, `output/compare.wav` compares the actions and `output/scenes.wav` compares the scenes.
