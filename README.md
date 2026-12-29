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
  The agent writes a score as JSON and SynthDive renders it to WAV.<br>
  It runs locally and offline, with no API key.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="Dependencies: NumPy only" src="docs/assets/badges/deps.svg">
  <img alt="Offline rendering" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#listen">Listen</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#hand-it-to-your-agent">Hand it to your agent</a> ·
  <a href="#built-in-sounds">Built-in sounds</a> ·
  <a href="#codex-and-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.en.md">Reference</a>
</p>

---

SynthDive is a DAW that AI uses. If you ask a coding agent for music with a prompt alone, you get low-quality audio. If you use a generative audio model, parts of the result drift off tempo and it is hard to fix individual notes. SynthDive was built to solve this problem. It is a game audio engine for agents and a programmable DAW, in which the agent writes the score itself, analyzes the result in numbers and changes only the part it wants.

## Listen

Start by listening to music and sound effects made with SynthDive. Every clip below was rendered as is from a score in this repository. GitHub starts its players muted, so turn the sound on after you press play.

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>Tidebell</b><br>
The village, field, dungeon and battle themes of one game, played in sequence. <a href="tidebell/README.en.md">Read the production notes</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>The Black Gate</b><br>
Boss battle music written for SATB choir and orchestra. <a href="examples/choir/BATTLE.en.md">Read the production notes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>Window Seat</b><br>
A piano piece finished by revising the melody and the harmony of one phrase separately. <a href="examples/window_seat/score.py">See the score</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>SFX styles</b><br>
The same six actions, each made in a cartoon, a realistic and a sci-fi texture. <a href="examples/sfx_styles/README.en.md">Read the production notes</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>Orbit 7</b><br>
The sounds of the same sci-fi equipment, made in two treatments for comparison. <a href="examples/orbit7/README.en.md">Read the production notes</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>Electric guitar session</b><br>
A guitar solo with tapping and whammy bar techniques, played over a full band. <a href="examples/guitar">See the scores and TAB</a>
    </td>
  </tr>
</table>

The sources of the recordings used in these clips are listed in [CREDITS.md](docs/assets/demos/CREDITS.md).

## How it differs from existing options

There are broadly three ways to make game audio with an agent. You can have it operate a GUI DAW, leave the work to a generative audio model, or have it write scores for SynthDive. The three differ as follows.

| | GUI DAW | Generative audio model | SynthDive |
| --- | :---: | :---: | :---: |
| How the agent works with it | Needs screen control | Prompt only | Score JSON and CLI |
| Changing a single note | Possible | Regenerates everything | Possible |
| Same input, same output | Depends on project settings | Not guaranteed | Always, for the same seed |
| Tracking changes in git | Project file is binary | Only the prompt remains | Shown as a score diff |
| Source attribution | Tracked by hand | Follows the service's terms | Detected on every render |
| Where it runs | Desktop app | Cloud | Local, offline |

## Quick start

The fastest way is to let your agent install it. Paste the line below into an agent that can run a shell, such as Codex or Claude Code.

```text
Read https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md and follow it to install SynthDive.
```

The agent follows [INSTALL.md](INSTALL.md). It clones the repository, installs it into a virtual environment, renders one sound effect to confirm the install, and then tells you where it is installed and how to use it.

To install it by hand, follow the steps below. SynthDive runs on Python 3.10 or later, and NumPy is the only package it needs. The instrument recordings come with it, so the download is about 1.5 GB and the install uses about 3 GB of disk. First, clone the repository and install it.

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

You can also install it from PyPI. That installs the engine alone, which is under 1 MB, and the synthesized voices work right away. The second command downloads the instrument recordings, about 1.5 GB. To download less, leave it out and add `--fetch` to a render, which downloads only the recordings that render needs.

```sh
pip install synthdive
synthdive banks install --all
```

The guides and examples are not part of the PyPI package. Read them in this repository.

Once it is installed, make one sound effect and eight bars of background music.

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

When a render finishes, SynthDive prints information about the result as one line of JSON. The agent reads this output to check that the length and level are right, that the loop joins smoothly and whether attribution is required. Below are the main fields from the output of the `trail` render.

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

With the `--score-out` option, the score used for the render is saved as a JSON file. If you change only the notes you want in that file and render it again, you get audio in which only those parts differ.

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

### Updating

To have your agent do it, paste this line.

```text
Read https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md and follow it to update SynthDive.
```

To update by hand, use the command that matches your install. If you cloned the repository, run this in its folder.

```sh
git pull --ff-only
```

If you installed from PyPI, run these. The second command downloads only the recordings that are missing or have changed. Leave it out if you render with `--fetch`.

```sh
pip install --upgrade synthdive
synthdive banks install --all
```

If you cloned a specific release tag, follow [Updating and removing](INSTALL.md#updating-and-removing).

## Hand it to your agent

SynthDive is made to be handed to an agent rather than driven by typing commands yourself. Open this repository in an agent that can run a shell, such as Codex or Claude Code, and describe the sound you want in words. For example:

```text
Read AGENTS.md in this repository and work with SynthDive.
Write a 16-bar field BGM loop that suits a rainy harbor town.
Also make one sound effect each for item pickup, menu select and cancel, in timbres that fit the BGM.
Keep the scores and your working notes in the audio/ folder.
```

The agent then reads [AGENTS.md](AGENTS.md) and the [composition guide](docs/composition/README.en.md) and writes the score itself. The material it needs for the work is included in the repository.

- **Composition guides**: these explain [how to write melodies and chord progressions directly](docs/composition/melody.en.md), the [musical conventions of each kind of scene](docs/composition/scenes.en.md), and [how to keep the sound of one game consistent](docs/composition/project-audio.en.md).
- **Feedback records**: when what was heard and changed is kept next to the score, the next task can pick up from it. The [feedback procedure](docs/composition/feedback.en.md) explains how to record it.
- **JSON output**: when a command succeeds it prints the result as one line of JSON on standard output, and when it fails it exits with code 1 and prints a JSON error on standard error. This lets the agent read the result right away and decide what to do next.
- **Catalog**: running `synthdive list` shows the available voices, presets, articulations, ranges and sources as JSON.

These guides, the [reference](docs/reference.en.md) and the OpenAI Sound guide with its examples are all in English. AGENTS.md, the file that agents load, is written in Korean and has an [English edition](AGENTS.en.md) with the same rules.

To let an agent find SynthDive by itself from any project, install the SynthDive skill. The skill tells the agent when to use SynthDive, where to find it and how to check a render. If SynthDive is not installed yet, the agent asks you before it installs it. The following command installs the skill into the agents you choose, such as Claude Code, Codex or Cursor.

```sh
npx skills add https://github.com/zaffre001/synthdive/tree/main/skills/synthdive
```

In Claude Code you can also install it as a plugin.

```text
/plugin marketplace add https://raw.githubusercontent.com/zaffre001/synthdive/main/.claude-plugin/marketplace.json
/plugin install synthdive@synthdive
```

Both ways download only the skill folder. The short form `zaffre001/synthdive` also works in either command, but it downloads the whole repository, which is about 1.5 GB.

## Working with scores

In SynthDive, the score is the project file. A score is JSON that lists, as events, which note to play in which voice and when. You can also pass one on standard input and render it straight away without creating a file, as below.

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

You can do the same work from Python. The following example loads the `pursuit` preset, halves only the hi-hat and renders the result.

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

Work that you would do with a mouse in a DAW is done in SynthDive with score fields or commands. Common tasks map as follows.

| Task in a DAW | How to do it in SynthDive |
| --- | --- |
| Layering several instruments on one track, or splitting the keyboard | Set a note range and a velocity range for each layer in a [part preset](docs/reference.en.md#part-presets) |
| Adding effects | Use [part effects](docs/reference.en.md#part-effects) and the 14 guitar pedals |
| Slicing, tuning and stretching a sample | Use the `classic`, `loop` and `stretch` modes of the [WAV sampler](docs/reference.en.md#wav-sampler) |
| Fitting a loop to the song's key and BPM | Run `synthdive sample loop.wav --key Am --bpm 100` |
| Recording from a microphone | Run `synthdive record --seconds 3`. This needs FFmpeg |
| Adjusting overall level and reverb | Change `peak_db`, `soft_clip` and `room` in the score |

A score can also be exported as staff notation for people to read. The `engrave` command turns the score JSON into [GNU LilyPond](https://lilypond.org) source and, if LilyPond is installed, into a PDF as well. Use it when you hand a score to players or want to review an arrangement by eye. The [reference](docs/reference.en.md#exporting-a-score-for-people-to-read) explains how to set the time signature, the key and section names.

```sh
synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
```

You can also carry on in a DAW. The `daw` command exports the score as a MIDI file, one WAV stem per track and a reference mix. Any DAW can open the folder. Name one of Ableton Live, Logic Pro, GarageBand, FL Studio, REAPER, Cubase, Studio One, Bitwig Studio or Pro Tools with `--daw` and the result also lists the steps to import it there. To have an agent do all of this with one command, install the Codex skill with `synthdive skill install daw`. See [Exporting to a DAW](docs/reference.en.md#exporting-to-a-daw) for details.

```sh
synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

## Built-in sounds

SynthDive comes with instrument recordings and synthesized voices, so you can write a piece right after installation without any other sound library. The counts below are from `synthdive list`.

| Voices | BGM presets | SFX presets | Foley recordings | Built-in parts |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **36** | **122** | **46** | **18** |

<details>
<summary><b>See all built-in instruments and articulations</b></summary>

| Group | Contents |
| --- | --- |
| Electric guitar | Picking, ghost notes, power chords, bends, palm mutes, tremolo picking, slides, pinch harmonics, two-hand tapping, whammy bar and dive bombs, a [full band session](docs/reference.en.md#rebuilding-the-full-band-electric-guitar-session) |
| Bass | Finger, pick, slap, pop, ghost notes, hammer-ons, pull-offs |
| Strings | Legato, staccato, tremolo, vibrato, pizzicato, spiccato, solo and section |
| Winds | Brass and woodwinds, legato, flutter tonguing |
| Keys and mallets | Piano pedal, release and glissando; harp glissando, arpeggio and harmonics; marimba rolls and dead strokes |
| Choir and vocals | SATB choir by voice part (pp, messa di voce, forte), vowel variants, vocal chops |
| FM synths | Yamaha DX7 bass, electric piano and brass; TX81Z bass and drums; a Lately Bass recreation |
| Percussion | A 19-piece drum kit, timpani, concert bass drum, conga, bongo, cajon, timbales, tambourine, shaker, wind chimes |
| Foley | 46 [everyday recordings](docs/reference.en.md#everyday-recordings-foley) such as doors, switches, keys and drawers, plus wind and waves made from noise |
| SFX styles | Presets that make the same action in three textures: cartoon, realistic and sci-fi |

How to use each instrument, with demo commands, is in the [reference](docs/reference.en.md).

</details>

## Codex and OpenAI Sound

When OpenAI Sound is connected to Codex, recordings generated with Sound can be made into an instrument that SynthDive plays. This is useful when you need an instrument that is not among the built-in sounds. Ask Codex like this.

```text
Generate a kalimba E4 with OpenAI Sound, soft, medium and hard, twice each, and play it with SynthDive.
```

The agent then works in three steps. It first plans which notes to generate and how many times, then generates the recordings one by one with Sound according to the plan, and finally analyzes the saved WAVs and turns them into a score that can be played.

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# At this step Codex generates each recording in the plan with Sound and saves it as WAV
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

Here is what you can do this way, and what to keep in mind.

- **Building a multisampled instrument**: if the same note is generated several times with different dynamics and articulations, the recording that matches the velocity is chosen during playback, and repeated notes alternate between recordings. SynthDive measures the pitch of each recording to correct its tuning and level, and leaves out recordings that are silent, unstable in pitch or duplicated.
- **Arranging a generated melody**: once the notes and rhythm are extracted from a short solo made by Sound, that melody can be arranged for other instruments. The [hilltop station example](examples/sound_seed/README.en.md) shows the process.
- **Account needed**: Sound is a Codex feature, so it needs an OpenAI account and plan. The `synthdive sound` commands themselves run offline. They only write the list of requests and read the saved WAVs, and never connect to Sound.
- **Terms of use**: audio generated with Sound must be used under OpenAI's terms. SynthDive identifies the sources of its built-in sounds only, so the [license of files you load yourself](docs/reference.en.md#licenses-and-credits-of-the-sounds) is yours to check.

The detailed procedure is in the guide [Making game music with OpenAI Sound and SynthDive](docs/composition/openai-sound.en.md), and you can follow along with the [kalimba, palm-muted guitar and pizzicato cello examples](examples/sound_layers/README.en.md).

If you use samples from Splice Sounds, you can also install a Codex skill that registers and verifies the samples and their license certificates for each project.

```sh
synthdive skill install splice
```

## License and credits

The code and documentation of SynthDive are released under the [MIT license](LICENSE). The following conditions apply to what you make and to the built-in sounds.

- **Your output**: the WAVs you render with SynthDive and the scores you write are yours. You may ship them in a commercial game.
- **Built-in sounds**: the built-in recordings are not under the MIT license. They follow the CC0 or CC BY license chosen by their original authors. No recording carries a non-commercial, share-alike or no-derivatives condition.

When you distribute audio that uses a CC BY recording, you must credit the source. On every render SynthDive checks whether a recording that needs credit was used and reports it as `attribution_required`, and when it is needed it writes a `.credits.txt` file with the attribution text next to the WAV. If you have many files, the `synthdive credits` command combines their attribution text into one. All sources of the built-in sounds are listed in [CREDITS.txt](synthdive/banks/CREDITS.txt).

## Docs

The documents below cover everything in more detail.

| Document | Contents |
| --- | --- |
| [Reference](docs/reference.en.md) | Explains every voice and articulation, the presets, the sampler and the score rules |
| [Composition guide](docs/composition/README.en.md) | Explains the order of work an agent follows when asked for a piece |
| [AGENTS.md](AGENTS.md) ([English edition](AGENTS.en.md)) | Holds the rules an agent must follow in this repository |

Run the tests with the following command.

```sh
python3 -m unittest discover -s tests
```
