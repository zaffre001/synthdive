**English** · [한국어](TONES.md)

# The Black Gate V4 · four choir tones

The existing choir was left as it is, and separate recordings were added: very soft singing, singing that swells and fades within one note, and strong singing. Compared with V3, the pitches, rhythm, instrumentation and sense of space are the same. Only the combination of singers, the way of singing and the volume of each part change.

The files under `output/v4/` and the `Choir-Tones.zip` and `Black-Gate-V4.zip` mentioned below are made by rendering and are not kept in the repository. Make them from the repository root with `python3 -m examples.choir.tones`.

## Choosing a choir tone and listening

Extract all of `Choir-Tones.zip` and open `output/v4/Choir.html` (in Korean). Choose **짧게** (short) or **길게** (long), then press a vowel of one part. When you change the tone at the top, you hear the syllable you chose last again in the new tone. Press the mixed choir and the four parts sing a D minor chord. The save button at the bottom saves the WAV you just heard.

In `voices.wav`, four combinations sing the same phrase. Each whole phrase of "wa → o → a → u" was set to a perceived loudness of −15.3 LUFS. The dynamics within the vowels were kept.

| Start | Tone | Singers per part | Character |
| --- | --- | --- | --- |
| 0 s | Original mixed choir | 6 | The syllables and thickness of the original The Black Gate |
| 8 s | Pianissimo · pp | 3 | Soft vowels and gentle onsets |
| 16 s | Messa di voce | 2 | Two voices that swell and fade while holding one note |
| 24 s | Forte | 5–6 | Strong onsets and clear high notes |

Under `output/v4/vowels/` there are 40 files in the original tone and 120 in the new tones. Each tone combines short and long singing, bass, tenor, alto, soprano and mixed choir, and four vowels. The peak of each WAV is −3 dBFS, and only the mixed WAVs have reverb. The JSON with the same name as a file is an editable score.

## Using them in a performance

`black-gate-boss.wav` in `Black-Gate-V4.zip` is for listening, 106.5 s long. At about 51 s, soft high voices enter below the solo violin. From about 59 s, the high parts swell and fade. At about 79 s, forte sings the call and answer of the opening again.

`black-gate-loop.wav` is for games, 56 bars of 4/4 at 136 BPM. Loop all 4,743,529 frames at 48 kHz. The five WAVs in `stems` (choir, strings, brass, timpani and other percussion) add up in their original balance when each starts at the same time at 0 dB. Playing them together with the full mix makes it louder.

In SynthDive, add `_pp`, `_messa` or `_forte` to the `voice` of any of the four parts. The tone of existing scores does not change. The same part, tone, reference note and syllable alternates between two performances. Apart from the difference in tone between ways of singing, adjust the volume with `velocity` and `gain`.

```json
{
  "kind": "sfx", "length": 4, "room": 0.17,
  "events": [
    {"voice": "choir_alto_pp", "pitch": "F4", "articulation": "u", "duration": 2.6, "velocity": 77},
    {"voice": "choir_soprano_messa", "pitch": "A4", "articulation": "a", "duration": 2.6, "velocity": 96}
  ]
}
```

From the repository root, the commands below let you hear the choir or make the two bundles again. The last command writes WAVs, JSON, the player and the archives to V4 only.

```sh
python3 -m synthdive sfx choir_pp -o output/soft.wav
python3 -m synthdive sfx choir_soprano_messa -o output/swell.wav
python3 -m synthdive sfx choir_forte -o output/strong.wav
python3 -m examples.choir.tones
```

## Originals and sources

The recordings are other ways of singing by the same 20 singers from [VocalSet by Julia Wilkins, Prem Seetharaman, Alison Wahl and Bryan Pardo](https://doi.org/10.5281/zenodo.1442513). 123 of the 132 newly downloaded files and 48 that were already there go into the three tones. For each part and range, the stretches where the three vowels hold a steady pitch were chosen and placed at a playback speed and gain fixed for each singer. "Wa" joins the u, o and a of the same singers.

A separate `VocalSet-132.zip` collects the newly downloaded files without any processing. `index.csv` lists for each file whether it was used, its length, the link to the original and its SHA-256. Each original is a 44.1 kHz mono WAV in which one person sings the same vowel over several ranges. To play the syllables right away, the 48 kHz stereo files in `Choir-Tones.zip` are the better choice.

The license is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When you distribute it, for example in a game, include the sources, licenses and changes (`output/v4/CREDITS.txt`). Some recordings in the orchestral version, such as the legato notes of the brass, have their own sources and licenses listed there.
