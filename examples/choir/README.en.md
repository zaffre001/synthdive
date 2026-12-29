**English** · [한국어](README.md)

# The Black Gate · wa, o, a and u in four voice parts

- [Comparing the V4 tones and how to play them](TONES.en.md): the same phrase four times, `output/v4/voices.wav`, and the orchestral version with the new tones, `output/v4/black-gate-boss.wav`
- [The V3 orchestral version for a boss battle and how to loop it](BATTLE.en.md): the complete version for listening, `output/v3/black-gate-boss.wav`, and the loop for games, `output/v3/black-gate-loop.wav`

The files under `output/` are made by rendering and are not kept in the repository, so this page gives their paths from this folder instead of links. From the repository root, `python3 -m examples.choir.render` makes `v2`, `python3 -m examples.choir.render_battle` makes `v3` and `python3 -m examples.choir.tones` makes `v4`. The first 45 seconds of the complete V3 version play on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen).

## Unaccompanied choir

- 23-second battle example: `output/v2/black-gate.wav`
- 20-second syllable comparison: `output/v2/sections.wav`
- Offline player: `output/v2/SynthDive-Choir.html` (in Korean)
- WAVs and scores in one bundle: `output/v2/SynthDive-Choir.zip`

The battle example is an unaccompanied choir at 136 BPM. At first, short clipped low notes interlock with high answers. At about 7.5 s the sound gets quieter on "u", and from 11 s the range widens. It plays once, through the reverb of the last chord.

The revised version layers six voices on each part. The playback speed and volume are set only once per note, which keeps the singers' own dynamics and vibrato. The battle example turns soft clipping off and raises the central note of the basses to D3. D2 is added quietly in four places. Breaths come only between phrases, as separate events. To put them in a score yourself, leave out the pitch, as in `{"voice": "choir_breath", "at": 0, "gain": 0.11}`.

In the syllable comparison, each part sings **wa → o → a → u** on the same note.

| Start | Part | `voice` in the score | Playing range | Sample note | Keys in the player |
| --- | --- | --- | --- | --- | --- |
| 0 s | Bass | `choir_bass` | D2–A3 | D3 | Z X C V |
| 5 s | Tenor | `choir_tenor` | C3–A4 | A3 | A S D F |
| 10 s | Alto | `choir_alto` | F3–D5 | F4 | Q W E R |
| 15 s | Soprano | `choir_soprano` | C4–A5 | A4 | 1 2 3 4 |

## Choosing the sound you want

- The HTML provided separately has the sounds embedded. The player in the ZIP reads the WAVs next to it, so extract the whole folder before you open it. Choose **짧게** (short) or **길게** (long) and press a syllable, and you can hear different parts together. The mixed choir sings four notes as a D minor chord. Esc stops everything, and you can save the WAV you chose last.
- `output/v2/short` and `output/v2/long` in the ZIP each have 20 WAVs and JSON scores of the same name. `long/bass-wa.wav`, for example, is a low "wa", and `short/choir-o.wav` is the mixed choir on "o". The files of the single parts have no reverb, and the mixed files do. Each WAV was matched by peak on its own, so refer to the mixed scores for the balance of the choir.
- Short syllables are 0.32 s and long ones 3 s. With the decay and reverb, the WAVs are 0.58 s and 3.6 s for single parts, and 2.45 s and 5.2 s for the mixed choir. All WAVs are 48 kHz, 16-bit stereo.
- `articulation` is `wa`, `o`, `a` (the default) or `u`. Notes that fall on the same reference note of the same part and vowel alternate between two takes. With a long `duration`, the opening of the syllable sounds only once and the vowel after it carries on. To layer one note over several octaves, write `"part": "choir_octaves"` instead of `voice` and choose the highest note from F4–A5.

## Making them again

Run these from the root of the SynthDive repository. Copy the generated files before you edit a score, because the full render command replaces files of the same name in the output folder.

```sh
python3 -m examples.choir.render
python3 -m synthdive render examples/choir/output/v2/black-gate.json -o output/black-gate.wav
python3 -m synthdive sfx choir_vowels -o output/sections.wav --seed 7
python3 -m synthdive sfx choir_satb -o output/mixed.wav
```

[Working record](context.json) (in Korean) · [Code that generates the battle example score](score.py)

## Credits

When you distribute the result, include the authors, sources, licenses and changes in `output/v2/CREDITS.txt`. The vowels and breaths were chosen from 93 recordings of [VocalSet v1.2](https://zenodo.org/records/1442513) by Julia Wilkins, Prem Seetharaman, Alison Wahl and Bryan Pardo, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The vowels of 20 singers were processed to fit pitch and length, and layered. The alto part uses mezzo-soprano, countertenor and soprano recordings together, and some singers take part in two voice parts. "Wa" was edited so that it runs from "u" briefly through "o" to "a".
