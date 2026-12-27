<p align="center">
  <img src="docs/assets/hero.svg" alt="SynthDive — waveform of the rendered trail preset" width="100%">
</p>

<p align="center">
  <b>English</b> ·
  <a href="README.ko.md">한국어</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<h3 align="center">A game audio engine that AI can operate directly, and a programmable DAW</h3>

<p align="center">
  Write notes and timbres as JSON and get a WAV back.<br>
  No GUI, no API key, no network.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="Dependencies: NumPy only" src="docs/assets/badges/deps.svg">
  <img alt="Offline rendering" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#listen">Listen</a> ·
  <a href="#sound-in-30-seconds">Quick start</a> ·
  <a href="#hand-it-to-your-agent">Hand it to your agent</a> ·
  <a href="#whats-inside">Built-in sounds</a> ·
  <a href="#codex-and-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">Reference</a>
</p>

---

## Listen

Every clip was rendered by SynthDive from a score in this repository. Press play and turn the sound on. GitHub starts its players muted.

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>Tidebell</b><br>
Village, field, dungeon and battle themes for one game. <a href="tidebell/README.md">Docs</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>The Black Gate</b><br>
A boss battle for SATB choir and orchestra. <a href="examples/choir/BATTLE.md">Docs</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>Window Seat</b><br>
One piano phrase, revised as melody and as harmony. <a href="examples/window_seat/score.py">Score</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>SFX styles</b><br>
Six actions in cartoon, realistic and sci-fi. <a href="examples/sfx_styles/README.md">Docs</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>Orbit 7</b><br>
The same sci-fi equipment in two treatments. <a href="examples/orbit7/README.md">Docs</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>Electric guitar session</b><br>
Tapping, dive bombs and a full band. <a href="examples/guitar">Scores and TAB</a>
    </td>
  </tr>
</table>

Recordings used in these clips are credited in [CREDITS.md](docs/assets/demos/CREDITS.md).

## Why SynthDive

Coding agents read and write text. A DAW is driven with a mouse, and a generative audio model gives you a result you cannot edit note by note. SynthDive treats a whole piece as one text score, so an agent can write it, check the result in numbers instead of by ear, change a single note in bar three and render again.

| | GUI DAW | Generative audio model | SynthDive |
| --- | :---: | :---: | :---: |
| Operated directly by an agent | Hard | Prompt only | Score JSON and CLI |
| Change one note | Yes | Regenerate | Yes |
| Same input, same output | Depends on the project | Not guaranteed | Fixed down to the seed |
| Track changes in git | Binary project file | Prompt only | Score diff |
| Source attribution | Tracked by hand | Per the service's terms | Detected on every render |
| Where it runs | Desktop app | Cloud | Local, offline |

## Sound in 30 seconds

You need Python 3.10 or later. The repository is about 1.4 GB because of the built-in recordings.

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

Render one sound effect and eight bars of background music.

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

Each command returns one line of JSON. An agent uses it to check the length, level, loop boundary and whether attribution is required. Only some of the fields are shown here.

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

Edit the score saved by `--score-out` and render it again. Only what you changed sounds different.

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

## Hand it to your agent

Open the repository in any agent that can use a shell, such as Codex or Claude Code, and ask. The agent reads [AGENTS.md](AGENTS.md) and the [composition guide](docs/composition/README.md), then writes the score itself.

```text
Read AGENTS.md in this repository and work with SynthDive.
Write a 16-bar field BGM loop for a rainy harbor town, and three
sound effects (item pickup, menu select, cancel) built from the same materials.
Keep the scores and a record of your decisions under audio/.
```

What is there for agents:

- **Composition guides**: [writing melodies and chord progressions directly](docs/composition/melody.md), [musical conventions by scene](docs/composition/scenes.md), and the [per-project audio guide](docs/composition/project-audio.md)
- **Feedback records**: a [procedure](docs/composition/feedback.md) for keeping what was heard and changed next to the score, so the next task can build on it
- **Machine-readable output**: one line of JSON on stdout on success, and exit code 1 with a JSON error on stderr on failure
- **Catalog**: `synthdive list` returns the voices, presets, articulations, ranges and sources as JSON

The guides and the reference are currently written in Korean.

## A score is the project file

A score is an array of events. You can render one straight from standard input.

```sh
synthdive render - -o output/spark.wav <<'JSON'
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice": "triangle", "pitch": 320, "end_pitch": 960, "duration": 0.12},
    {"voice": "bell", "at": 0.08, "pitch": "E6", "duration": 0.42, "gain": 0.45, "pan": 0.2}
  ]
}
JSON
```

In Python, load a preset and change only the events you want.

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

What you used to do in a DAW happens inside the same score.

| In a DAW | In SynthDive |
| --- | --- |
| Layering instruments on a track, keyboard splits | Layers, note ranges and velocity ranges in [part presets](docs/reference.md#파트-프리셋) |
| Insert effects | [Part effects](docs/reference.md#파트-이펙트) and 14 guitar pedals |
| Slicing, tuning and time-stretching samples | The `classic`, `loop` and `stretch` modes of the [WAV sampler](docs/reference.md#wav-샘플러) |
| Fitting a loop to the song's key and BPM | `synthdive sample loop.wav --key Am --bpm 100` |
| Recording from a microphone | `synthdive record --seconds 3` (needs FFmpeg) |
| Master level | `peak_db`, `soft_clip`, `room` |

## What's inside

Counts are from `synthdive list`. Everything works right after installation.

| Voices | BGM presets | SFX presets | Foley recordings | Built-in parts |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **30** | **122** | **46** | **18** |

<details>
<summary><b>Browse instruments and articulations</b></summary>

| Group | Contents |
| --- | --- |
| Electric guitar | Picking, ghost notes, power chords, bends, palm mutes, tremolo picking, slides, pinch harmonics, two-hand tapping, whammy bar and dive bombs, a [full band session](docs/reference.md#일렉기타-풀밴드-세션-재현) |
| Bass | Finger, pick, slap, pop, ghost notes, hammer-ons, pull-offs |
| Strings | Legato, staccato, tremolo, vibrato, pizzicato, spiccato, solo and section |
| Winds | Brass and woodwinds, legato, flutter tonguing |
| Keys and mallets | Piano pedal, release and glissando; harp glissando, arpeggio and harmonics; marimba rolls and dead strokes |
| Choir and vocals | SATB choir by voice part (pp, messa di voce, forte), vowel variants, vocal chops |
| FM synths | Yamaha DX7 bass, electric piano and brass; TX81Z bass and drums; a Lately Bass recreation |
| Percussion | A 19-piece drum kit, timpani, concert bass drum, conga, bongo, cajon, timbales, tambourine, shaker, wind chimes |
| Foley | 46 [everyday recordings](docs/reference.md#생활-녹음-foley) such as doors, switches, keys and drawers, plus wind and waves made from noise |
| SFX styles | The same action in three textures: cartoon, realistic and sci-fi |

Usage and demo commands for each instrument are in the [reference](docs/reference.md).

</details>

## Codex and OpenAI Sound

In Codex with Sound connected, SynthDive turns generated recordings into a playable instrument. Ask in plain words.

```text
Generate a kalimba E4 with OpenAI Sound, soft, medium and hard, twice each, and play it with SynthDive.
```

The agent plans the takes, generates each one with Sound, and builds a sampler score from the saved WAVs.

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# Codex generates each take in the plan with Sound and saves the WAVs
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

- **Multisampling**: velocity layers, round robin and articulations, each from its own generated take. SynthDive measures the pitch of every take, corrects tuning and level, rejects silent, unstable or duplicate takes, and assigns the rest across the keyboard.
- **Melody seeds**: pull the notes and timing out of a short generated solo, then carry the theme to other instruments. See the [hilltop station example](examples/sound_seed/README.md).
- **Requirements**: Sound is a Codex feature and needs an OpenAI account and plan. The `synthdive sound` commands run offline. They write the requests and read the saved WAV files, and never connect to Sound themselves.
- **Rights**: generated audio is subject to OpenAI's terms. SynthDive does not determine the [license of files you load yourself](docs/reference.md#음원-라이선스와-크레딧).

The full procedure is in [Making game music with OpenAI Sound and SynthDive](docs/composition/openai-sound.md) and the [kalimba, palm-muted guitar and pizzicato cello examples](examples/sound_layers/README.md).

There is also an optional Codex skill that registers and verifies Splice Sounds samples per project.

```sh
synthdive skill install splice
```

## License and credits

- **Code and docs**: [MIT](LICENSE)
- **Output**: the WAVs you render and the scores you write are yours. You can ship them in a commercial game.
- **Built-in recordings**: under their original authors' CC0 or CC BY licenses. None carries a non-commercial, share-alike or no-derivatives condition.

A render that uses a CC BY recording reports `attribution_required` as `true` and writes a `.credits.txt` with the attribution text next to the WAV. `synthdive credits` combines the credits of many files. All sources are listed in [CREDITS.txt](synthdive/banks/CREDITS.txt).

## Docs

| Document | Contents |
| --- | --- |
| [Reference](docs/reference.md) | Every voice, articulation, preset, the sampler and the score rules |
| [Composition guide](docs/composition/README.md) | The order of work when an agent is asked for a piece |
| [AGENTS.md](AGENTS.md) | The rules an agent follows in this repository |

```sh
python3 -m unittest discover -s tests
```
