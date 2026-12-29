**English** · [한국어](README.md)

# Tidebell · first draft of the sound effects

- Try them yourself: `output/Tidebell-SFX.html` (in Korean)
- Sound effects only: `output/01-actions.wav`
- Town → regular battle → town: `output/02-in-game.wav`

The files under `output/` are made by rendering and are not kept in the repository, so this page gives their paths from this folder instead of links. To have the background music as well, run the [commands in the Tidebell document](../README.en.md#render-it-again-and-edit-it) in order. The table below gives only the file names inside `output/`.

Open the listening page in a browser and press the buttons or the number keys 1–6. At first you hear only the sound effects. Start the BGM and switch between town, field, dungeon, regular battle and boss battle to hear the same sounds in each. The page works offline.

| Key | Game event | WAV | Length | When it plays |
| --- | --- | --- | ---: | --- |
| 1 | Moving in a menu | `move-01.wav` · `move-02.wav` · `move-03.wav` | 140 ms | When the cursor actually moves one step, a wooden button and a short marimba sound. |
| 2 | Confirm | `confirm.wav` | 395 ms | When the choice is accepted, a nylon guitar and harp go up from D to A. |
| 3 | Cancel | `cancel.wav` | 339 ms | When a window closes or you go back one step, a brush of paper is followed by a falling low string. |
| 4 | Getting an item | `item.wav` | 825 ms | When the item is confirmed, metal clinks and bells carry upward. |
| 5 | Attack | `attack-01.wav` · `attack-02.wav` · `attack-03.wav` | 580 ms | Play it as a melee weapon accelerates. The blade passes about 0.1 s later. It is heard even on a miss. |
| 6 | Getting hit | `hurt-01.wav` · `hurt-02.wav` · `hurt-03.wav` | 635 ms | Play it the moment the player takes damage. An impact and a short metallic sound follow. |

## Putting them in a game

- The 12 WAVs in the table are 48 kHz, 16-bit stereo one-shots. The JSON of the same name is a SynthDive score you can edit again. Use the [list of files by action](manifest.json) to connect the files in the game.
- For moving, attacking and getting hit, play one file from the set per event, in the order 01 → 02 → 03. Remember the order separately for each action. Do not let confirm and cancel overlap on the same input.
- For a chest where confirming and getting an item happen at once, test the item sound alone first. Keep the sound of hitting an enemy separate from the player getting hit. This hit sound was made for the player's side.
- In the listening example, the linear volume is 1.0 for the sound effects, 0.70 for the BGM and 0.84 after summing. The listening page adds compression on the final output for rapid presses. Set the number of simultaneous sounds and the dialogue volume in your own game separately.
- The player and the game WAVs share the original sound effects. Only the background music was compressed, for the listening page. Keep the sources of the recordings (`output/credits.txt`) with them.

## Listening example

The collection of sound effects follows the order of the table. In the round-trip example, you use a menu in town, a regular battle starts at 7.5 s and ends at 22.5 s, and the town piece continues from 24.375 s. An item is picked up at 13.62 s, overlapping the bell signal of the battle. An attack comes at 15.28 s and a hit 0.20 s later. Listen for whether you can recognize the actions even when several sounds overlap.

The [listening and change record](context.json) (in Korean) keeps this as a first draft that has not been chosen yet. In the SynthDive repository, run `python3 -m tidebell.sfx` from the root. Of the two previews, the round-trip example needs the existing round-trip WAV. The listening page includes the prepared BGM. If FFmpeg is there, only the BGM is compressed to MP3.
