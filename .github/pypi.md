# SynthDive

**A game audio engine that AI can operate directly, and a programmable DAW.**

SynthDive renders a score written as JSON into a WAV file. An agent writes the notes, SynthDive plays them with recorded instruments and synthesized voices, and every command reports its result as one line of JSON. It runs on your own machine and needs no account or API key.

[Listen to the demos](https://zaffre001.github.io/synthdive/) · [Source](https://github.com/zaffre001/synthdive) · [Reference](https://github.com/zaffre001/synthdive/blob/main/docs/reference.en.md)

## Install

```sh
pip install synthdive
```

This installs the engine, which is under 1 MB. The synthesized voices work right away:

```sh
synthdive sfx confirm -o confirm.wav
```

The recorded instruments, such as the piano, strings, choir and drum kit, are 1.5 GB in 88 files, which is more than PyPI accepts. Download them once:

```sh
synthdive banks install --all
```

To download less, add `--fetch` to a render. It downloads only the banks that render needs:

```sh
synthdive bgm nocturne --fetch -o nocturne.wav
```

`synthdive banks status` lists what is missing. The banks go into `~/.synthdive/banks`. Set `SYNTHDIVE_BANKS` to keep them somewhere else.

## Use

```sh
synthdive list                               # every preset, voice and articulation, as JSON
synthdive sfx pickup --style cartoon -o pickup.wav
synthdive bgm trail --bars 8 --score-out trail.json -o trail.wav
synthdive render trail.json -o trail.wav     # edit the score, then render it again
```

A score is plain JSON, so an agent can write and change it directly:

```json
{"kind": "sfx", "length": 0.4, "events": [
  {"voice": "bell", "pitch": "E6", "duration": 0.12},
  {"voice": "bell", "pitch": "B6", "at": 0.08, "duration": 0.3}
]}
```

## With an agent

The [SynthDive skill](https://github.com/zaffre001/synthdive/tree/main/skills/synthdive) tells an agent when to use SynthDive and how to check a render. The [composition guides](https://github.com/zaffre001/synthdive/blob/main/docs/composition/README.en.md) are in the repository.

## License

MIT. Most recordings are CC0. A render that uses a recording that needs credit says so in its report and writes a `.credits.txt` file next to the WAV.
