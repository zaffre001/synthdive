# Installing SynthDive

This file is written for a coding agent that has been asked to install SynthDive, for example with the prompt "Read this file and follow it to install SynthDive." Follow the steps in order, run the checks, and finish with the report in step 6. A person can follow the same steps by hand.

SynthDive is an offline game audio renderer. Installing it needs no account, no API key and no network access after the download.

## What you need

- Python 3.10 or later
- git
- About 3 GB of free disk space. The instrument recordings come with the repository, so the download is about 1.5 GB. If that is too much, see "A smaller install from PyPI" below.

FFmpeg is needed only for `synthdive record` (microphone recording), and LilyPond only for PDF output from `synthdive engrave`. Do not install either unless the user asks for those features.

## Steps

### 1. Check the tools

```sh
python3 --version
git --version
df -h ~
```

If Python is older than 3.10 or missing, stop and tell the user. Do not install or upgrade a system Python without asking. If less than 3 GB of disk is free, tell the user before downloading. `df -h ~` reports the disk that holds the home folder. If the user named a folder elsewhere, pass the nearest parent folder that already exists in place of `~`, because `df` fails on a path that does not exist.

### 2. Choose where to install

Use the folder the user named. If they named none, use `~/synthdive`. The rest of this file writes that folder as `~/synthdive`.

If the folder already holds a SynthDive clone, do not clone again. Update it with the commands under "Updating and removing", then continue from step 4. Step 4 is safe to run again, and it makes sure the virtual environment exists. If the folder exists and holds something else, stop and ask the user for another location. Never delete a folder you did not create in this run.

### 3. Download

```sh
git clone --depth 1 https://github.com/zaffre001/synthdive.git ~/synthdive
```

This installs the latest version on the `main` branch, which is what to use when the user did not name a version. The download is about 1.5 GB and can take several minutes. `git clone` creates the folder, and its parent folders, if they do not exist.

If the user asked for a specific release, clone its tag instead:

```sh
git clone --depth 1 --branch v0.1.0 https://github.com/zaffre001/synthdive.git ~/synthdive
```

Cloning a tag prints a notice about a "detached HEAD". That is expected.

### 4. Install into a virtual environment

```sh
python3 -m venv ~/synthdive/.venv
~/synthdive/.venv/bin/python -m pip install -e ~/synthdive
```

The install worked if the output has a line that starts with `Successfully installed` and names `synthdive`. That line is not always the last one. Pip may print a setuptools warning that begins "Please be careful with folders in your working directory", and a notice that a newer pip is available. Both are harmless, and pip does not need upgrading.

On Windows, use `.venv\Scripts\python` in place of `.venv/bin/python`, and `.venv\Scripts\synthdive` in place of `.venv/bin/synthdive`.

The virtual environment keeps SynthDive and NumPy out of the system Python. Do not use `sudo`, and do not pass `--break-system-packages`.

### 5. Check that it works

```sh
~/synthdive/.venv/bin/synthdive sfx pickup --seed 7 -o ~/synthdive/output/install-check.wav
```

The command prints one line of JSON. The install works if that line has a `"path"` ending in `install-check.wav` and a `"seconds"` value above 0, and the WAV file exists. If the command fails, it exits with code 1 and prints a JSON error on standard error. Report that error to the user instead of retrying with different options.

### 6. Report to the user

Tell the user:

- the folder SynthDive is installed in
- the command to run it: `~/synthdive/.venv/bin/synthdive`
- that the check in step 5 passed, with the path of the WAV it made
- that they can now ask for music or sound effects in plain words, for example "Write a 16-bar field BGM loop for a rainy harbor town with SynthDive"

## A smaller install from PyPI

Use this section in place of steps 2 to 5 when the user asks for a small install, asks for `pip`, or has less than 3 GB of free disk. It installs the engine alone, which is under 1 MB, and downloads instrument recordings only when a render needs them. The guides and examples are not installed, so read them on GitHub.

```sh
python3 -m venv ~/synthdive/.venv
~/synthdive/.venv/bin/python -m pip install synthdive
~/synthdive/.venv/bin/synthdive sfx confirm -o ~/synthdive/output/install-check.wav
```

The last command is the check. It uses a synthesized voice, so it needs no recordings. Read its output as in step 5. If the user named another folder, use it in place of `~/synthdive`. If `~/synthdive` already holds a clone, SynthDive is installed with every recording, so do not install it again.

A render that needs recordings that are not installed exits with code 1 and names the command to run. There are two ways to get them:

```sh
~/synthdive/.venv/bin/synthdive bgm trail --bars 8 --fetch -o audio/trail.wav
~/synthdive/.venv/bin/synthdive banks install --all
```

- `--fetch` on `sfx`, `bgm`, `render` or `daw` downloads only the recordings that render needs. It prints the size of each download on standard error.
- `banks install --all` downloads every recording, about 1.5 GB. Ask the user first. `synthdive banks status` lists what is missing.

The recordings go into `~/.synthdive/banks`. That folder is outside the install folder, so name it in your report. Each file is checked against its checksum.

In step 6, also tell the user that this is the small install and that recordings are downloaded when a render needs them. Wherever this file names a guide under `~/synthdive`, such as `~/synthdive/AGENTS.md`, read the same path at `https://raw.githubusercontent.com/zaffre001/synthdive/main/` instead, for example `https://raw.githubusercontent.com/zaffre001/synthdive/main/AGENTS.md`.

To update this install, run `~/synthdive/.venv/bin/python -m pip install --upgrade synthdive`. The `Version` line of `~/synthdive/.venv/bin/python -m pip show synthdive` names the installed version. To remove it, delete `~/synthdive` and `~/.synthdive`, and ask the user before deleting.

## Using SynthDive after the install

Before the first composing task, read `~/synthdive/AGENTS.md` and `~/synthdive/docs/composition/README.md`. They hold the rules and the order of work for writing scores. These guides are written in Korean. `~/synthdive/AGENTS.en.md` and `~/synthdive/docs/composition/README.en.md` are English editions with the same content.

SynthDive can be used from any project folder. Run it by its full path and write the output into the project you are working on:

```sh
~/synthdive/.venv/bin/synthdive bgm trail --bars 8 -o audio/trail.wav --score-out audio/trail.json
~/synthdive/.venv/bin/synthdive list
```

`synthdive list` prints every voice, preset and articulation as JSON. The full manual is `~/synthdive/docs/reference.md`, in Korean, with an English edition in `~/synthdive/docs/reference.en.md`.

If the user wants later sessions to find SynthDive without being told again, offer to add one line to their project's agent instructions file, such as `AGENTS.md` or `CLAUDE.md`, and add it only if they agree:

```text
SynthDive is installed at ~/synthdive. Run it as ~/synthdive/.venv/bin/synthdive, and read ~/synthdive/AGENTS.md before writing music or sound effects.
```

## What not to do during the install

- Do not install the optional skills (Splice, DAW export). Each is installed only when the user asks for it.
- Do not sign in to any service or ask the user for an API key. SynthDive needs neither.
- Do not change files outside the install folder. Pip's own cache and temporary files do not count.

## Updating and removing

Use this section when SynthDive is already installed from a clone and the user asks to update it. For an install from PyPI, see "A smaller install from PyPI" above. How to update depends on how SynthDive was cloned. `git -C ~/synthdive branch --show-current` prints `main` if `main` was installed, and prints nothing if a release was installed.

If `main` was installed, pull the latest version:

```sh
git -C ~/synthdive pull --ff-only
```

If a release was installed, `git pull` reports "Already up to date" and changes nothing. First list the release tags, newest first:

```sh
git -C ~/synthdive ls-remote --tags --refs --sort=-v:refname origin
```

The first line names the newest release, for example `refs/tags/v0.2.0`. If `git -C ~/synthdive describe --tags` already prints that tag, SynthDive is up to date. Otherwise fetch the tag and switch to it, replacing `v0.2.0` with the tag you want:

```sh
git -C ~/synthdive fetch --depth 1 origin tag v0.2.0
git -C ~/synthdive checkout v0.2.0
```

The install is editable, so an update needs no reinstall unless the release notes say so. After updating, run the check from step 5 again. Then tell the user which version is now installed, using the output of `git -C ~/synthdive describe --tags --always`, or that it was already up to date.

To remove SynthDive, delete the install folder. Nothing is installed outside it. Ask the user before deleting.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| `error: externally-managed-environment` from pip | Pip was run with the system Python. Use `.venv/bin/python -m pip` as in step 4. |
| `python3 -m venv` fails on Debian or Ubuntu | The `python3-venv` package is missing. Tell the user. Installing it needs their permission. |
| The clone stops partway | Delete the partial folder this run created, then run step 3 again. |
| `synthdive: command not found` | Run it by its full path, `~/synthdive/.venv/bin/synthdive`, or as `~/synthdive/.venv/bin/python -m synthdive`. |
