# Installing SynthDive

This file is written for a coding agent that has been asked to install SynthDive, for example with the prompt "Read this file and follow it to install SynthDive." Follow the steps in order, run the checks, and finish with the report in step 6. A person can follow the same steps by hand.

SynthDive is an offline game audio renderer. Installing it needs no account, no API key and no network access after the download.

## What you need

- Python 3.10 or later
- git
- About 3 GB of free disk space. The instrument recordings come with the repository, so the download is about 1.5 GB.

FFmpeg is needed only for `synthdive record` (microphone recording), and LilyPond only for PDF output from `synthdive engrave`. Do not install either unless the user asks for those features.

## Steps

### 1. Check the tools

```sh
python3 --version
git --version
```

If Python is older than 3.10 or missing, stop and tell the user. Do not install or upgrade a system Python without asking.

### 2. Choose where to install

Use the folder the user named. If they named none, use `~/synthdive`. The rest of this file writes that folder as `~/synthdive`.

If the folder already holds a SynthDive clone, do not clone again. Update it with `git -C ~/synthdive pull --ff-only` and continue from step 4. If the folder exists and holds something else, stop and ask the user for another location. Never delete a folder you did not create in this run.

### 3. Download

```sh
git clone --depth 1 https://github.com/zaffre001/synthdive.git ~/synthdive
```

The download is about 1.5 GB and can take several minutes. To install a specific release, add `--branch` with its tag, for example `--branch v0.1.0`.

### 4. Install into a virtual environment

```sh
cd ~/synthdive
python3 -m venv .venv
.venv/bin/python -m pip install -e .
```

On Windows, use `.venv\Scripts\python` in place of `.venv/bin/python`, and `.venv\Scripts\synthdive` in place of `.venv/bin/synthdive`.

The virtual environment keeps SynthDive and NumPy out of the system Python. Do not use `sudo`, and do not pass `--break-system-packages`.

### 5. Check that it works

```sh
.venv/bin/synthdive sfx pickup --seed 7 -o output/install-check.wav
```

The command prints one line of JSON. The install works if that line has a `"path"` ending in `install-check.wav` and a `"seconds"` value above 0, and the WAV file exists. If the command fails, it exits with code 1 and prints a JSON error on standard error. Report that error to the user instead of retrying with different options.

### 6. Report to the user

Tell the user:

- the folder SynthDive is installed in
- the command to run it: `~/synthdive/.venv/bin/synthdive`
- that the check in step 5 passed, with the path of the WAV it made
- that they can now ask for music or sound effects in plain words, for example "Write a 16-bar field BGM loop for a rainy harbor town with SynthDive"

## Using SynthDive after the install

Before the first composing task, read `~/synthdive/AGENTS.md` and `~/synthdive/docs/composition/README.md`. They hold the rules and the order of work for writing scores. These guides are written in Korean.

SynthDive can be used from any project folder. Run it by its full path and write the output into the project you are working on:

```sh
~/synthdive/.venv/bin/synthdive bgm trail --bars 8 -o audio/trail.wav --score-out audio/trail.json
~/synthdive/.venv/bin/synthdive list
```

`synthdive list` prints every voice, preset and articulation as JSON. The full manual is `~/synthdive/docs/reference.md`.

If the user wants later sessions to find SynthDive without being told again, offer to add one line to their project's agent instructions file, such as `AGENTS.md` or `CLAUDE.md`, and add it only if they agree:

```text
SynthDive is installed at ~/synthdive. Run it as ~/synthdive/.venv/bin/synthdive, and read ~/synthdive/AGENTS.md before writing music or sound effects.
```

## What not to do during the install

- Do not install the optional Splice skill. It is installed only when the user asks for it.
- Do not sign in to any service or ask the user for an API key. SynthDive needs neither.
- Do not change files outside the install folder, other than the output file from step 5.

## Updating and removing

To update, run `git -C ~/synthdive pull --ff-only`. The install is editable, so no reinstall is needed unless the update notes say so.

To remove SynthDive, delete the install folder. Nothing is installed outside it. Ask the user before deleting.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| `error: externally-managed-environment` from pip | Pip was run with the system Python. Use `.venv/bin/python -m pip` as in step 4. |
| `python3 -m venv` fails on Debian or Ubuntu | The `python3-venv` package is missing. Tell the user. Installing it needs their permission. |
| The clone stops partway | Delete the partial folder this run created, then run step 3 again. |
| `synthdive: command not found` | Run it by its full path, `~/synthdive/.venv/bin/synthdive`, or as `~/synthdive/.venv/bin/python -m synthdive`. |
