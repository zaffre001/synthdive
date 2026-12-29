---
name: synthdive
description: Make game music and sound effects as WAV files with SynthDive, a local and offline audio engine that renders JSON scores from the command line. Use when the user asks for background music, a loop, a jingle or stinger, UI or gameplay sound effects, or foley for a game or an app, or wants to change, analyze or re-render audio that was made with SynthDive, or to open a SynthDive score in a DAW. Do not use it for speech, for editing recorded songs, or when the user asks for a particular generative audio service.
license: MIT
---

# SynthDive

SynthDive renders a score written as JSON into a WAV file. You write the notes, SynthDive plays them with its built-in instrument recordings and synthesized voices, and every command reports its result as one line of JSON. It runs locally and needs no account or API key. An install from PyPI downloads instrument recordings when a render asks for them with `--fetch`, and a clone of the repository needs no network at all.

## 1. Find SynthDive

Look for it in this order and use the first one that works.

1. A path that the user or the project's `AGENTS.md` or `CLAUDE.md` names.
2. `~/synthdive/.venv/bin/synthdive`, which is where the install document puts it.
3. `synthdive` on `PATH`.

A path works if `<path> --help` exits with code 0. A missing file or an unknown command does not work.

If none of the three works and you find another copy of SynthDive on the machine, you may use it. Name its path in your final answer, because it can be a different version from the one the user expects.

If you find no copy, SynthDive is not installed. There are two ways to install it:

- The full install clones the repository. It downloads about 1.5 GB and uses about 3 GB of disk, because every instrument recording, the guides and the examples come with it.
- The small install takes the engine from PyPI, which is under 1 MB, and downloads recordings only when a render needs them.

Tell the user both, and that either installs into `~/synthdive` unless they name another folder. Ask which they want and whether SynthDive is already installed somewhere else. Install only if they agree. To install, read https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md and follow it. It covers both ways.

If you cannot ask the user, or they decline, and you make the sound with another tool, say so in your answer: that SynthDive is not installed, which tool you used, and that the result has no SynthDive score to edit.

Below, `synthdive` stands for the path you found, and `<root>` stands for the folder of the SynthDive checkout. For the default install `<root>` is `~/synthdive`.

An install from PyPI has no checkout. To tell which you have, run `pip show synthdive` with the Python that sits next to `synthdive`: a clone has an `Editable project location` line, which is `<root>`, and an install from PyPI has none. With an install from PyPI, read every file this skill names under `<root>` at `https://raw.githubusercontent.com/zaffre001/synthdive/main/` instead, for example `https://raw.githubusercontent.com/zaffre001/synthdive/main/AGENTS.md`. Links inside those files are relative to the same address.

## 2. Read the guides before you compose

Before the first composing task of a session, read `<root>/AGENTS.md` and `<root>/docs/composition/README.md`. They hold the rules and the order of work for writing scores, including the records to keep next to a score. Where this skill and those guides differ, follow the guides. These documents are written in Korean. English editions with the same content are next to them, as `<root>/AGENTS.en.md` and `<root>/docs/composition/README.en.md`.

`<root>/docs/reference.md` is the full manual in Korean, and `<root>/docs/reference.en.md` is the same manual in English. It is long, so search it for the section you need:

- `## 악보 규칙` (`## Score rules`) lists the fields that every score and event share. Fields that belong to one instrument are in that instrument's section.
- `## 파트 프리셋` (`## Part presets`), `## WAV 샘플러` (`## WAV sampler`) and `## 생활 녹음 (foley)` (`## Everyday recordings (foley)`) cover layered parts, the sampler and the foley recordings.
- `## 음원 라이선스와 크레딧` (`## Licenses and credits of the sounds`) covers attribution.
- The other sections each cover one instrument group and its articulations.

The guides write commands as `python3 -m synthdive`, run from the repository root. Use the `synthdive` path you found in its place, and stay in the user's project. When a guide tells you to copy a template from `<root>/docs/composition/`, copy it into the user's project and edit the copy. With an install from PyPI, download the template from the address above.

## 3. Make sound

Run SynthDive from the user's project and write the output there. The `audio/` paths below are placeholders, and section 5 says where the files go.

```sh
synthdive sfx pickup --seed 7 -o audio/pickup.wav
synthdive bgm trail --bars 8 -o audio/trail.wav --score-out audio/trail.json
synthdive render audio/trail.json -o audio/trail-v2.wav
synthdive analyze audio/trail.wav
```

- `sfx` renders a sound effect preset. `--style cartoon`, `realistic` or `sci-fi` changes the texture of `move`, `confirm`, `cancel`, `pickup`, `attack` and `hurt`.
- `bgm` renders a music preset. `--bpm`, `--bars` and `--seed` change it, and `--score-out` saves the score that was rendered.
- `render` renders a score file. Pass `-` to read the score from standard input.
- `analyze` measures a WAV and estimates its root pitch.
- `list` prints every voice, preset and articulation as JSON. The output is long, so read one key at a time:

```sh
synthdive list | python3 -c "import json, sys; print(json.load(sys.stdin)['bgm'])"
```

The main keys are `voices`, `bgm`, `sfx`, `foley`, `parts` and `midi_ranges`. Print `list(...)` of the whole object to see the rest, which hold the articulations of each instrument group.

A preset is a starting point. When the user asks for a new piece, write the score yourself as the composition guide describes: the actual notes of the melody, the bass and the chords. A score is JSON that lists which voice plays which note and when:

```json
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice": "triangle", "pitch": 320, "end_pitch": 960, "duration": 0.12},
    {"voice": "bell", "at": 0.08, "pitch": "E6", "duration": 0.42, "gain": 0.45, "pan": 0.2}
  ]
}
```

In an `sfx` score, `length`, `at` and `duration` are in seconds. In a `bgm` score they are in quarter-note beats, `bpm` is required, and a note that runs past the end is carried over to the start so that the loop joins.

To change a sound, edit its score and render it again. The same score and seed always give the same audio.

## 4. Check every render

A command that succeeds prints one line of JSON on standard output:

```json
{"path": "audio/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "audio/trail.json"}
```

The real line has more fields than this, `path` is absolute, and `score` appears only when `--score-out` was given. Read it after each render.

- `seconds`, `peak_dbfs` and `rms_dbfs` tell you whether the length and the level are what you intended.
- `boundary_delta` is the largest difference between the first and the last sample. A small value on a loop means the ends meet, but it cannot rule out a click by itself.
- `attribution_required` tells you whether a recording that needs credit was used.

A render that fails exits with code 1 and prints a JSON error on standard error. A wrong argument exits with code 2 and prints the usage.

If the error says that recordings are not installed, the copy came from PyPI. Run the same command again with `--fetch`. Once you know the install is from PyPI, add `--fetch` to every `sfx`, `bgm`, `render` and `daw` command from the start. It downloads only the recordings that render needs, and nothing when they are already there. The recordings go into `~/.synthdive/banks`, or into the folder that the environment variable `SYNTHDIVE_BANKS` names, and the size of each download is printed on standard error. Tell the user what was downloaded. `synthdive banks install --all` downloads every recording, about 1.5 GB, so ask the user first.

These numbers show that the file is well formed, not that it sounds right. You cannot listen to the result yourself. Where a guide asks for a listening check, record it as not done yet, tell the user what you did check, and ask them to listen.

## 5. Keep the work in the user's project

- Write the WAV files and the scores into the user's project, and not into `<root>`. Use the folder the user names. If they name none and the project has no rule of its own, use the layout that `<root>/docs/composition/feedback.md` recommends. That guide describes it for music. Give each sound effect a folder of its own beside the music folders. Keep one `audio-context.json` for the whole project in the folder that holds them, for example `music-context/audio-context.json` beside `music-context/coin-pickup/`.
- Keep each score next to its WAV. The score is the project file, and it is what the next change starts from.
- A draft is a render you make only to check something, such as one phrase before the arrangement. Render drafts into the same project folder, and not into a temporary folder. Before you finish, delete the drafts that are not a version in the records. Leave no file of your own outside the user's project. The recordings that `--fetch` downloads are not yours to move or delete: they belong to the install and stay where SynthDive puts them.
- When a record asks for the engine version, read it with `git -C <root> describe --tags --always`. With an install from PyPI, use the `Version` line of `pip show synthdive`, run with the Python that sits next to `synthdive`.
- Write the records in the language the user writes in.
- When `attribution_required` is true, SynthDive writes a `.credits.txt` file next to the WAV. Tell the user that the audio must ship with that credit. `synthdive credits audio -o audio/CREDITS.txt` combines the credits of a folder into one file. Add `--cc0-only` to a render to refuse recordings that need credit.

## 6. Hand a score to a DAW

When the user wants to carry on in a DAW, export the score with one command. Do not copy the notes out or write a converter.

```sh
synthdive daw audio/trail.json -o audio/trail-daw --daw ableton
```

- The folder holds a MIDI file with the tempo and time signature, one WAV stem per track, a reverb stem, the reference mix and `export.json`. Any DAW can open it.
- `--daw` takes `ableton`, `logic`, `garageband`, `fl_studio`, `reaper`, `cubase`, `studio_one`, `bitwig` or `pro_tools` and adds that DAW's import steps to the result as `import`. Leave it out when the user has not named a DAW.
- `--no-stems` writes only the MIDI file and the mix. Stems take about 17 MB per track for each minute.
- Tell the user the `folder`, the `import` steps, and the `tempo` and `time` to set by hand if the DAW does not read them from the MIDI file.
- Stems and MIDI tracks hold the same notes. Tell the user to play one or the other for each track.
- Pass on `audio_only` (tracks with no notes in the MIDI file), `soft_clip_on_mix_only`, `first_bar_at_beats` and `attribution_required` when the result has them.
- If a DAW connector with a file import tool is available, import the files with it. Do not enter the notes one by one.

If `synthdive daw --help` fails, the install is older than this command. Tell the user, and update it only if they agree. `## DAW로 내보내기` in the manual has the details.

## What not to do

- Do not install SynthDive, FFmpeg or LilyPond without the user's agreement. FFmpeg is needed only for `synthdive record`, and LilyPond only for PDF output from `synthdive engrave`.
- Do not run `synthdive skill install` unless the user asks for the Splice skill or the DAW export skill.
- Do not edit files inside `<root>`. To update or remove SynthDive, follow the "Updating and removing" section of the install document.
