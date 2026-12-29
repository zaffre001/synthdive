**English** · [한국어](reference.md)

# SynthDive reference

[← README](../README.md)

The context records (`context.json`), the comparison players and the Word document linked from this page are in Korean. Paths under an `output/` folder are made by rendering and are not kept in the repository.

SynthDive is a local Python engine with which AI agents design sound effects and background music for games and render them to WAV. The agent turns a request in plain language into a preset or a JSON score, and the engine interprets the notes and synthesis parameters. The built-in sounds need no network, no API key and no external files. The [WAV sampler](#wav-sampler) lets you use local files and your own recordings as well.

If you were asked for game music, start with the [guide for composing agents](composition/README.en.md). [Musical conventions by scene and their basis](composition/scenes.en.md) has arrangements to try for fields, dungeons, battles and more, along with the exceptions. [Listening feedback and work records](composition/feedback.en.md) has examples and forms to carry into the next piece.

When you make several sounds for one game, see the [guide to the BGM and sound effects of one project](composition/project-audio.en.md). [The record of Tidebell](../tidebell/audio-context.json) keeps the adopted sounds, what the pieces share and the listening experiments for the effects apart from each other.

When you write a new piece, see [Writing melodies and chord progressions directly](composition/melody.en.md). [The score of Window Seat](../examples/window_seat/score.py) shows how the same four notes were written to sound different the first and the second time. You can listen separately to a version with only the melody revised and one with only the harmony revised.

## Quick start

With the [electric guitar production notes](SynthDive-Guitar.docx) and [Rebuilding the full-band electric guitar session](#rebuilding-the-full-band-electric-guitar-session) you can make the finished track with tapping and dive bombs. The [pedal and legato examples](#electric-guitar-pedals-and-legato) show how to change the tone and how to connect notes.

You need Python 3.10 or later and NumPy. Run the commands from the root of the repository. Once installed, you can type `synthdive` instead of `python3 -m synthdive`.

```sh
python3 -m pip install -e .
python3 -m synthdive list
python3 -m examples.window_seat.score
python3 -m synthdive bgm edm -o output/edm.wav --score-out output/edm.json
python3 -m synthdive bgm bastion -o output/bastion.wav
python3 -m synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
python3 -m synthdive bgm nocturne --bars 8 -o output/nocturne.wav --score-out output/nocturne.json
python3 -m synthdive bgm grove --bars 8 -o output/grove.wav
python3 -m synthdive sfx pickup --seed 7 -o output/item.wav --score-out output/item.json
python3 -m synthdive bgm drift --bars 4 --bpm 88 -o output/drift.wav --score-out output/drift.json
python3 -m synthdive render output/drift.json -o output/edit.wav
python3 -m synthdive engrave output/drift.json -o output/drift.ly
python3 -m unittest discover -s tests -v
```

- For a sound effect, choose one of choir_satb, choir_vowels, choir_pp, choir_messa, choir_forte, vocal_chop, choir, synth_vocal_chop, synth_choir, dx7_epianos, dx7_basses, dx7_bass, dx7_fx, dx7_epiano_1_hexter, dx7_epiano_bright_hexter, dx7_bass_1_hexter, dx7_brass_7_dexed, fm_basses, tx81z_bass, lately_bass_dexed, tx81z_init_ea1, tx81z_dirty_grand, tx81z_drums, tx81z_percussion, tx81z_fx, tx81z, tx81z_clavisynth, tx81z_fm_piano, tx81z_piano_1, vcsl_reeds, vcsl_flutes, vcsl_keys, vcsl_strings, vcsl_mbiras, vcsl_mallets, vcsl_drums, vcsl_effects, vsco_strings, vsco_winds, vsco_keys, vsco_bells, vsco_rhythm, vsco_effects, timbales, cowbell, claves, glockenspiel, wind_chimes, conga, quinto_techniques, bongo, cajon, tambourine, orchestral_triangle, shaker, timpani_techniques, concert_bass_drum, orchestral_cymbal, marimba_single_stroke, marimba_double_stroke, marimba_roll, marimba_dead_stroke, picking, guitar_ghost, power_chord, harp_glissando, harp_arpeggio, harp_harmonic, harp_mute, piano_sustain_pedal, piano_key_release, piano_pedal_noise, piano_glissando, wind_legato, wind_staccato, wind_vibrato, wind_flutter_tonguing, string_legato, string_staccato, string_tremolo, string_vibrato, snare_ghost, rimshot, flam, snare_roll, hi_hat, slap, pop, ghost_note, bend, palm_mute, tremolo_picking, long_slide, bass_slide, pinch, bass_pinch, pickup(collect), laser(fire), impact(collision), jump(jump), confirm(select). You can also choose click (a button click), toggle (press and release), latch (a door latch), gust (a gust of wind) and surf (waves), which layer processed everyday recordings and noise.
- For background music, choose one of sketch (a piano that generates a melody and a chord progression, 96 BPM), edm (vocal chops and choir, 128 BPM), future_bass (half-time drums, vocal chops and choir, 150 BPM), blue_hour (DX7 bass, electric piano and brass with TX81Z drums, 96 BPM), fm_drive (two FM bass sounds and TX81Z drums, 120 BPM), nightbus (TX81Z, tenor saxophone, vibraphone and percussion, 102 BPM), clocktower (a VSCO ensemble of strings, piccolo, keys and percussion, 114 BPM), lanterns (timbales, cowbell and claves with glockenspiel, wind chimes, harp and bass, 108 BPM), plaza (conga, bongo and cajon with marimba and bass, 104 BPM), boardwalk (hand percussion, marimba and pizzicato, 112 BPM), bastion (orchestral percussion and strings, 116 BPM), raindrops (solo marimba, 108 BPM), pick_solo (a lead guitar solo with a full band, 112 BPM), pick_band (double-tracked guitar, pick bass and drums, 112 BPM), pick_riff (solo electric guitar, 112 BPM), waterlily (solo harp, 86 BPM), piano_study (piano with pedal, 84 BPM), windswept (wind ensemble, 104 BPM), chamber (string ensemble, 92 BPM), backbeat (drums and slap bass, 106 BPM), pocket (slap bass, 106 BPM), overdrive (an electric guitar action loop, 116 BPM), afterglow (long reverb, 82 BPM), electric (electric guitar and bass, 94 BPM), legato (guitar and bass, 94 BPM), trail (strings and band, 100 BPM), nocturne (solo piano, 76 BPM), grove (piano, harp and marimba, 102 BPM), drift (synths for exploration, 88 BPM) and pursuit (synths for a chase, 132 BPM). For jazz, blues, pop and rock and for full-length arrangements, choose from the table below. Every preset is in 4/4.
- WAV files are 48 kHz, 16-bit stereo. For BGM, set the game to loop the whole file. No loop metadata is embedded. An existing file at the output path is overwritten.
- Notes and effects render on up to four threads, and the result is the same on any number of threads. To render several pieces at once or to save memory, set the environment variable `SYNTHDIVE_WORKERS=1`. Values from 1 to 64 are accepted.

### Recorded banks with an install from PyPI

If you installed from a clone of the repository, all the recorded banks are there and you can skip this section. An engine installed with `pip install synthdive` comes without the 88 recorded banks, which are 1.5 GB. The synthesized voices work right away. Recorded instruments such as the piano, strings, choir and drums need their banks downloaded.

```sh
synthdive banks status                        # which banks are missing, and their size
synthdive banks install --all                 # download everything
synthdive banks install piano strings         # pick banks by name
synthdive bgm nocturne --fetch -o nocturne.wav  # only the banks this render needs
```

If a bank is missing, the render ends with an error that names the command to run. Banks are kept in `~/.synthdive/banks`. To use another place, set the environment variable `SYNTHDIVE_BANKS` to a folder. A downloaded file is kept only after its checksum has been verified.

## Full-length pieces and short takes

The 35 BGM presets below produce the full piece when you leave out the number of bars. The separate piano sketch generator `sketch` is 8 bars by default and takes 1 to 32 bars. Build the comparison page in [listening section by section](../examples/song_form/README.en.md), and see the [composition guide](composition/README.en.md#form) for how to design transitions.

| Preset | Default bars | Form |
| --- | ---: | --- |
| `edm` | 48 | intro 4 → verse 8 → build 4 → drop 8 → bridge 8 → build 4 → varied drop 8 → link 4 |
| `future_bass` | 48 | verse 8 → build 4 → drop 8 → vocal afterglow 4 → bridge 8 → build 4 → varied drop 8 → link 4 |
| `bastion`, `chamber`, `windswept`, `clocktower` | 32 | theme → development → middle section → return, 8 bars each |
| `jazz` (132 BPM) | 32 | saxophone A → vibraphone A′ → muted trumpet B → tutti A″ |
| `blues` (96 BPM) | 36 | three 12-bar shuffles: guitar theme → piano solo → guitar and piano |
| `jpop` (120 BPM) | 40 | intro 4 → verse 8 → pre-chorus 4 → chorus 8 → bridge 8 → varied chorus 8 |
| `britpop` (90 BPM) | 40 | verse 8 → pre-chorus 4 → chorus 8 → middle section 8 → varied chorus 8 → link 4 |
| `jrock` (180 BPM) | 64 | intro 4 → verse 8 → pre-chorus 4 → chorus 8 → interlude 4 → verse 4 → pre-chorus 4 → chorus 8 → break 4 → guitar solo 4 → last chorus 8 → link 4 |
| `britrock` (128 BPM) | 40 | riff 4 → verse 8 → chorus 8 → break 4 → build 4 → varied chorus 8 → link 4 |
| `drift`, `waterlily`, `afterglow` | 32 | intro 4 → theme 8 → middle section 8 → return 8 → link 4 |
| `nocturne`, `grove`, `piano_study`, `legato`, `electric` | 32 | theme → variation → middle section → return, 8 bars each |
| `raindrops`, `boardwalk`, `plaza`, `lanterns`, `pocket`, `backbeat` | 32 | theme 8 → answer 4 → break 4 → bridge 8 → return 8 |
| `pursuit`, `fm_drive`, `overdrive`, `pick_riff`, `pick_band`, `pick_solo` | 32 | riff 8 → chorus 8 → break 4 → build 4 → return 8 |
| `nightbus`, `blue_hour` | 32 | theme → solo → bridge → varied theme, 8 bars each |
| `trail` | 32 | verse → chorus → bridge → varied verse, 8 bars each |

- `--bars` takes any length from 1 bar to the default in the table. Lengths of 1 to 11 bars are short takes. The earlier 8-bar takes of the 29 older presets are selected with `--bars 8` or `preset("edm", bars=8)`. J-pop, Britpop, J-rock and Britrock use [the chorus of each song](../examples/song_form/README.en.md#band) for the short take. The electric guitar uses the new default amp tone in short takes too. **From 12 bars up, the score differs from the earlier ones even at the same length.** JSON you saved before still plays as it was with `render`.
- From 12 bars up, phrases are trimmed section by section. A remainder shorter than four bars goes at the front. The blues places its theme and solo in units of 12 bars.
- The total length is limited to 120 seconds. If you give only a slow `--bpm`, the piece is shortened in steps of four bars until it fits. If you give the number of bars too, it is used as is, and going over the limit is an error.
- `bgm_forms` in the output of `list` gives the default bars per section, and `section_bars` from a `bgm` command that made a full or shortened arrangement gives the actual bars per section. `--score-out` saves a score in the usual format, in which you can edit the notes and parts directly.

## Licenses and credits of the sounds

Most of the built-in sounds are CC0 or free of conditions, so the result needs no notice at all. Only the articulations and voices below contain CC BY recordings, and a WAV that uses them needs attribution when you ship it in a game. No sound carries a non-commercial, share-alike or no-derivatives condition.

| Use that needs attribution | Source | License |
| --- | --- | --- |
| Single notes of `electric_guitar` other than picking, `palm_mute`, `bend` and `tremolo_picking`; `hammer_on`, `pull_off`, `slide` and `tap` on the guitar; `pull_off` on the bass | EG-IPT v1 | CC BY 4.0 |
| `hammer_on` on the bass | Project16 | CC BY 3.0 |
| `pinch_harmonic` on the bass | n_audioman | CC BY 4.0 |
| `legato` of `strings` | xserra, MTG Good-sounds | CC BY 4.0, 3.0 |
| `legato` of the winds; `flutter_tonguing` of horn, flute and oboe | MTG Good-sounds, TaranP, CBFdataset | CC BY 3.0, 4.0 |
| `key_release` of the piano and the key release sound of notes held with the pedal | Salamander Grand Piano v3 | CC BY 3.0 |
| Some takes of the harp `glissando`, and `arpeggio` without `pitches` | everythingsounds, designerschoice, dobroide | CC BY 4.0 |
| The choir by voice part and its breaths, `choir_satb` and the variants by vocal delivery | VocalSet | CC BY 4.0 |
| `heel`, `tip` and `flam` of the conga | ramjac | CC BY 4.0 |

Each render checks only the recordings it actually used.

- If `attribution_required` in the render report is `false`, there is nothing to credit.
- If it is `true`, `attributions` holds the text to show and `licenses` the licenses, and a `name.credits.txt` appears next to the WAV. Put the text of that file in the game's credits screen or an enclosed document. It names the author, the original address, the license and the fact that SynthDive edited the recording.
- If you render a sound that needs no attribution to the same path again, the earlier credits file that SynthDive made is deleted.
- If your project cannot carry credits, add `--cc0-only`. A score that uses a recording needing attribution is then refused with an error and no file is written. In Python it is `render(score, path, cc0_only=True)`.

```sh
python3 -m synthdive bgm overdrive --bars 4 -o output/overdrive.wav      # writes output/overdrive.credits.txt
python3 -m synthdive bgm pick_riff --bars 4 --cc0-only -o output/riff.wav
python3 -m synthdive render output/drift.json --cc0-only -o output/edit.wav
```

When you have made many sounds for one game, the `credits` command merges their credits into one. Give it a folder and it reads every `.credits.txt` below it, keeping each source once.

```sh
python3 -m synthdive credits output -o output/CREDITS-audio.txt
```

- `sources` in the JSON result lists, per source, the attribution text (`text`), the license and the WAV files that use the recording (`files`). With `-o` it writes a text file of the attribution texts alone.
- You can list `.credits.txt` files directly instead of a folder, or mix folders and files.
- A WAV without a credits file needs no attribution, so it does not appear in the list. WAVs rendered before this feature existed have no credits file. Render them again.
- If there is no source to credit, `attribution_required` is `false` and no file is written. A file at the same path that this command made earlier is deleted.

`attribution_sources` in the output of `python3 -m synthdive list` shows the license of each source and the articulations it covers. The check covers the built-in sounds. Check the license of files loaded through the [WAV sampler](#wav-sampler) yourself. All sources and edits are in [CREDITS.txt](../synthdive/banks/CREDITS.txt), and `credits` in the render report is its path.

## Vocal chops and choir for EDM and future bass

`edm` uses a kick on every beat and an offbeat bass at 128 BPM. `future_bass` uses a half-time snare at 150 BPM and synth chords that swell after the kick. In bars 4 and 8 of the drop the synth chords rest and the choir steps forward. To hear the vocals alone, put an instrument name from the table below after `sfx`. The recordings are included in the package.

```sh
python3 -m synthdive sfx vocal_chop -o examples/vocals/output/vocal_chop.wav --score-out examples/vocals/output/vocal_chop.json
python3 -m synthdive sfx choir -o examples/vocals/output/choir.wav --score-out examples/vocals/output/choir.json
python3 -m synthdive bgm edm --bars 8 -o examples/vocals/output/edm.wav --score-out examples/vocals/output/edm.json
python3 -m synthdive bgm future_bass --bars 8 -o examples/vocals/output/future_bass.wav --score-out examples/vocals/output/future_bass.json
```

| `voice` | `articulation` and supported range | Use |
| --- | --- | --- |
| `vocal_chop` | `da` (default) and `eh` C3–C6, `air` C4–C6, `ah` C2–C5 | A female voice on a syllable with a consonant, a short vowel and a light high note, and a male "ah". `ah` rotates through four recordings of the same note in order. |
| `choir` | `mixed` (default) C2–C6 | Each note layers six solo recordings from nearby ranges, spread left and right. At the low and high ends it uses several takes of one singer. For a chord, write several notes at the same `at`. |
| `synth_vocal_chop` | `ah` (default), `eh`, `ee`, `oh`, `oo`, `ya`, `hey`, `woah` C2–C7 | Synthesized by moving the resonant frequencies of the vowel. `end_pitch` slides the note. |
| `synth_choir` | `ah` (default), `eh`, `ee`, `oh`, `oo` C2–C6 | Synthesizes six voices whose pitch and vibrato differ slightly. |

`pitch` is a note name or Hz, and `velocity` is 1–127. Outside the recorded range, the nearest recording is transposed within the supported range. If you leave out `duration` in the recorded versions, the sound plays once. Even with a long duration, a chop stops at the end of the recording, and the choir sustains by repeating the middle of the note. The default `release` is 0.028 seconds for the chop and 0.48 seconds for the choir.

The two synthesized instruments need a `duration`. `formant_shift` keeps the pitch and moves only the resonances, by -12 to 12 semitones. Negative values make the voice thicker and positive values lighter. `breath` is the amount of breath noise, 0 to 1, 0.25 by default. Both fields can also be set in a part layer. The default `attack` is 0.004 seconds for the synthesized chop and 0.115 seconds for the synthesized choir.

```json
{
  "kind": "bgm", "bpm": 150, "length": 4, "room": 0.16,
  "events": [
    {"voice":"choir", "pitch":"G3",  "duration":3.7, "gain":0.4},
    {"voice":"choir", "pitch":"Bb3", "duration":3.7, "gain":0.4},
    {"voice":"choir", "pitch":"D4",  "duration":3.7, "gain":0.4},
    {"voice":"vocal_chop", "at":0.5,  "pitch":"Bb4", "duration":0.5, "articulation":"air"},
    {"voice":"vocal_chop", "at":1.25, "pitch":"G4",  "duration":0.2, "articulation":"da"},
    {"voice":"vocal_chop", "at":1.5,  "pitch":"G4",  "duration":0.2, "articulation":"eh"},
    {"voice":"synth_vocal_chop", "at":2.5, "pitch":"F4", "end_pitch":"G4", "duration":0.6,
     "articulation":"ya", "formant_shift":2, "breath":0.4}
  ]
}
```

In both BGM scores, `chops` runs the recorded chop through a ping-pong delay and `reply` answers with the synthesized chop. `voices` adds a synthesized "oh" to the recorded choir. To keep only the recordings, remove the notes whose `part` is `reply` from `events` and the `synth_choir` layer from `parts.voices.layers`. To use syllables you recorded yourself, `start`, `end` and `root` of the [WAV sampler](#wav-sampler) set the range and the original pitch.

The banks use the high-quality MP3 previews of [44 single notes sung by owstu](https://freesound.org/people/owstu/packs/28504/), and 92 short and 23 sustained notes from [the Hadzi-Fia tutorial by Karoryfer Samples](https://github.com/sfzinstruments/legato_vocal_tutorial). The recordings used from both are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). `vocal_takes` in the render report lets you look up [the source of each recording](../synthdive/banks/vocal.json). [How to rebuild the bank](../synthdive/banks/CREDITS.txt) · [Drafts and listening record](../examples/vocals/context.json)

## Mixed choir on wa, o, a and u

In [The Black Gate V4: tone comparison and boss battle score](../examples/choir/TONES.en.md) you can compare the original choir, pianissimo, messa di voce and forte. Add `_pp`, `_messa` or `_forte` to the names of the four voice parts. `choir_bass_forte`, for example, is a strong bass and `choir_alto_pp` a soft alto. The recorded ranges and singers of the new tones are in [choir_tones.json](../synthdive/banks/choir_tones.json).

[The Black Gate and its player by voice part](../examples/choir/README.en.md) has an unaccompanied boss battle example and short and long notes of the four voice parts. The first two commands compare the syllables and the chords, and the last one makes 40 separate WAVs, their scores and a player in `examples/choir/output/v2/`.

```sh
python3 -m synthdive sfx choir_vowels -o output/sections.wav
python3 -m synthdive sfx choir_satb -o output/choir.wav --score-out output/choir.json
python3 -m examples.choir.render
```

| Voice part | `voice`, or `sfx` on its own | Range |
| --- | --- | --- |
| Bass | `choir_bass` | D2–A3 |
| Tenor | `choir_tenor` | C3–A4 |
| Alto | `choir_alto` | F3–D5 |
| Soprano | `choir_soprano` | C4–A5 |

`articulation` is one of `wa`, `o`, `a` (the default) and `u`. With `choir_octaves` you write a soprano note in F4–A5, and the tenor and alto support it an octave below and the bass two octaves below.

```json
{
  "kind": "sfx", "length": 5, "room": 0.33, "reverb_seconds": 2.6,
  "events": [
    {"voice": "choir_bass", "pitch": "D3", "articulation": "o", "duration": 0.4},
    {"part": "choir_octaves", "pitch": "A4", "articulation": "wa", "at": 0.65, "duration": 2}
  ]
}
```

Each voice part layers six singers, and at each of five reference pitches two takes alternate. Breaths have no pitch and are placed separately with `{"voice": "choir_breath", "gain": 0.11}`. Long notes repeat only the vowel after the first syllable. The parts were made by transposing and layering individual vowel recordings from [VocalSet v1.2](https://zenodo.org/records/1442513), and "wa" joins "u", "o" and "a". Include the [CC BY 4.0 credits](../synthdive/banks/CREDITS.txt) when you distribute the result. `choir_takes` in the render result can be checked against the [list of source ranges](../synthdive/banks/choir.json).

## Sound effects by game style

You can [compare the same six actions in three styles](../examples/sfx_styles/README.en.md). Run the following from the root of the repository. The last line makes the offline comparison page `examples/sfx_styles/output/SynthDive-SFX.html` and the full set of sounds.

```sh
python3 -m synthdive sfx attack --style cartoon --seed 7 -o output/swing.wav
python3 -m synthdive sfx attack --style realistic --seed 7 -o output/blade.wav
python3 -m synthdive sfx attack --style sci-fi --seed 7 -o output/blast.wav
python3 -m examples.sfx_styles.render
```

`--style` applies to `move` (menu move), `confirm` (select), `cancel`, `pickup` (item pickup), `attack` and `hurt` (being hit). `confirm` and `pickup` give their original sound when you leave the style out. The other four actions need a style. `sfx_styles` in the output of `list` shows the combinations. In Python, `preset("attack", seed=7, style="sci-fi")` returns a score you can edit.

In [Orbit 7](../examples/orbit7/README.en.md) you can hear a cartoon and a realistic treatment of the same sci-fi equipment. Make the comparison page and the sounds with `python3 -m examples.orbit7.render`, then open `examples/orbit7/output/Orbit7-Helmet.html`.

## Yamaha DX7 basses and electric pianos

`dx7_epianos` plays the same key soft, medium and hard, then arpeggios and chords. E. Piano 1 comes at 0 seconds and a brighter variant at about 7 seconds. Both sounds are [recreations in Hexter by FreePats](https://freepats.zenvoid.org/ElectricPiano/synthesized-piano.html). We found no CC0 single notes of the electric piano from the hardware.

`dx7_basses` first plays [single notes that oceansonmars labels as DX7](https://freesound.org/people/oceansonmars/packs/39764/), then repeats the same riff at about 5.2 seconds with [a recreation of BASS 1 in Hexter](https://freepats.zenvoid.org/Synthesizer/synth-bass.html). `blue_hour` is a 96 BPM loop in which both electric pianos, the Freesound bass, short brass and TX81Z drums play together.

| voice, or sfx preset of its own | Source | Range or articulation | Samples |
| --- | --- | --- | ---: |
| `dx7_bass` | Freesound, DX7Bass | C1–G3 | 11 |
| `dx7_fx` | Freesound, processed DX7 recordings | [flange](https://freesound.org/people/9voltplasma/sounds/721535/), [echo](https://freesound.org/people/cottager/sounds/90059/) | 2 |
| `dx7_epiano_1_hexter` | Hexter, E. Piano 1 | E♭1–D7 | 36 |
| `dx7_epiano_bright_hexter` | Hexter, bright electric piano | D1–G7 | 12 |
| `dx7_bass_1_hexter` | Hexter, BASS 1 | E1–E6 | 9 |
| `dx7_brass_7_dexed` | [Dexed, BRASS 7](https://freepats.zenvoid.org/Synthesizer/synth-brass.html) | C2–E7 | 10 |

The originals of `dx7_bass` are recordings of every semitone from B♭1 to A♭2. The movement in the low notes is kept while the reference pitch is corrected, and notes outside the range use the nearest sample. The author does not name the patch number or the recording chain. `dx7_fx` is a set of fixed effects, so you choose them with `articulation` and no `pitch`.

`dx7_epiano_1_hexter` follows the original SFZ and picks a different recording for `velocity` 1–69, 70–109 and 110–127. Its default release is 0.4 seconds, and that of the bright electric piano is 1.9 seconds. The electric pianos and basses decay naturally for the length of the recording. With a long `duration` the brass repeats only the middle of the note, and once the key is released it decays over 0.2–0.5 seconds depending on the range. `release` sets this time directly.

```sh
python3 -m synthdive sfx dx7_epianos -o output/dx7_epianos.wav --score-out output/dx7_epianos.json
python3 -m synthdive sfx dx7_basses -o output/dx7_basses.wav --score-out output/dx7_basses.json
python3 -m synthdive bgm blue_hour --bars 8 -o output/blue_hour.wav --score-out output/blue_hour.json
```

```json
{
  "kind": "sfx", "length": 3,
  "events": [
    {"voice": "dx7_bass", "pitch": "C2", "duration": 0.64, "velocity": 98},
    {"voice": "dx7_epiano_1_hexter", "pitch": "E4", "duration": 0.8, "velocity": 64},
    {"voice": "dx7_epiano_1_hexter", "pitch": "G4", "at": 0.16, "duration": 0.64, "velocity": 85},
    {"voice": "dx7_epiano_bright_hexter", "pitch": "D5", "at": 0.5, "duration": 0.6, "velocity": 82}
  ]
}
```

`python3 -m synthdive list` shows the Freesound recordings under `dx7_patches` and the software recreations under `dx7_recreations`. The articulations and ranges are in `dx7_articulations` and `midi_ranges`. With `dx7_takes` from the render report you can find the original path and the production method in the [list of recordings](../synthdive/banks/dx7.json). To rebuild the bank, collect the originals as described in [CC0 sources and preparation](../synthdive/banks/CREDITS.txt) and run `python3 tools/build_dx7.py /path/to/source`.

## TX81Z basses and drums, and a recreation of Lately Bass

`fm_basses` plays the same phrase on two basses. **From 0.08 seconds** you hear `tx81z_bass`, which layers hardware recordings of the TX81Z and EA-1, and **from 4.58 seconds** `lately_bass_dexed` by FreePats. `fm_drive` is a 120 BPM game loop that lasts 8 seconds at 4 bars. The drums and chords stay the same and the bass changes every two bars.

```sh
python3 -m synthdive sfx fm_basses -o output/fm_basses.wav --score-out output/fm_basses.json
python3 -m synthdive sfx lately_bass_dexed -o output/lately_bass_dexed.wav
python3 -m synthdive sfx tx81z_bass -o output/tx81z_bass.wav
python3 -m synthdive bgm fm_drive --bars 4 -o output/fm_drive.wav --score-out output/fm_drive.json
```

| Field in the score | Name | Range or contents | Sounds |
| --- | --- | --- | --- |
| `part` | `tx81z_bass` | C1–C4 | A SynthDive bass that gives the two hardware sounds below a short release |
| `voice` | `tx81z_init_ea1` | C1–C6, 40 | [Innit FM-Analog Combo](https://freesound.org/people/Anillogic/packs/7676/), chorus and distortion |
| `voice` | `tx81z_dirty_grand` | C1–C5, 33 | [Dirty Grand Piano](https://freesound.org/people/Anillogic/packs/7674/), FM piano and an analog oscillator |
| `voice` | `tx81z_drums` | 23 | 3 kicks, 9 snares, 2 hi-hats, 9 toms |
| `voice` | `tx81z_percussion` | 16 | Agogo, timbales, gong, timpani, tubular bells and others |
| `voice` | `tx81z_fx` | 15 | Alarm, helicopter, racing car, space communication and others |
| `voice` | `lately_bass_dexed` | A0–G7, 11 | [Recreation in Dexed by Yingchun Soul and FreePats](https://freepats.zenvoid.org/Synthesizer/synth-bass.html) |

The two hardware sounds are single notes that Anillogic recorded into an MPC with the TX81Z running through a Korg EA-1. The high-quality MP3 previews on Freesound were used. When a key has several recordings, they play in order. [The drums and effects by Frequency 303](https://www.frequency303.com/samples/tx81z-drums/) were recorded from bank D of the TX81Z and extra patches. `lately_bass_dexed` is Lately Bass recreated in software. It follows the key ranges of the original SFZ, decays without looping, and has a default release of 0.2 seconds.

```json
{
  "kind": "sfx", "length": 2.5,
  "events": [
    {"part": "tx81z_bass", "pitch": "E1", "duration": 0.38, "velocity": 100},
    {"voice": "tx81z_drums", "articulation": "kick_compressed"},
    {"voice": "tx81z_drums", "articulation": "snare_1_low", "at": 0.5},
    {"voice": "lately_bass_dexed", "pitch": "E1", "at": 1, "duration": 0.38, "velocity": 100},
    {"voice": "tx81z_percussion", "articulation": "agogo_c", "at": 1.5}
  ]
}
```

Put any name from these tables after the `sfx` command to hear its own demo. Choose drums, percussion and effects with `articulation` and no `pitch`. A long effect plays to the end if you leave out `duration` and give the project enough length. Check `fm_articulations` and `midi_ranges` in `python3 -m synthdive list`. `tx81z_patches` shows only the three VCSL patches and the five hardware recordings.

`fm_takes` in the render report holds keys of the [list of FM recordings](../synthdive/banks/fm.json). To rebuild the bank, collect the originals as described in [CC0 sources and preparation](../synthdive/banks/CREDITS.txt) and run `python3 tools/build_fm.py /path/to/source`.

## VCSL instruments and the TX81Z

CC0 recordings from the [Versilian Community Sample Library](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409) add 46 voices. There are 114 combinations of instrument and articulation. The 1,599 single notes and playing gestures are connected to 369 separate release recordings.

### Comparing three TX81Z sounds

The `tx81z` demo plays the same note three times, soft, medium and hard, then a short melody and chords. The three sounds start at about 0, 5 and 10 seconds. Use a `voice` from the table as the name of a sound effect preset to hear one sound at a time.

| Original patch | voice | Actual range | Recordings | Default release |
| --- | --- | --- | ---: | ---: |
| Clavisynth | `tx81z_clavisynth` | C2–C8 | 57 | 0.065 s |
| FM Piano | `tx81z_fm_piano` | C0–C7 | 66 | 0.84 s |
| Piano 1 | `tx81z_piano_1` | C1–C8 | 65 | 0.48 s |

These are three published user patches recorded from the hardware, from [the TX81Z folder of VCSL](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409/Electrophones/TX81Z). The engine keeps the range and harmonics of the recordings and fills the semitones in between from the nearest reference note. `velocity` switches recordings at 1–53, 54–94 and 95–127, and the volume also changes within each range. The original `C0_vl1` of Piano 1 has the same waveform as `C7_vl3` of FM Piano and was left out. A soft hit on reference note C1 uses the medium recording of C1 at a low volume.

```sh
python3 -m synthdive sfx tx81z -o output/tx81z.wav --score-out output/tx81z.json
python3 -m synthdive sfx tx81z_fm_piano -o output/tx81z_fm_piano.wav
python3 -m synthdive bgm nightbus --bars 8 -o output/nightbus.wav --score-out output/nightbus.json
```

`nightbus` opens with an 8-bar theme at 102 BPM. Clavisynth plays a short bass, FM Piano the chords, and Piano 1 and the tenor saxophone take turns with the melody. Set `part` to `tx81z_split` and C2–B2 plays Clavisynth, while on C3–C7 the two pianos sound together, placed left and right.

```json
{
  "kind": "sfx", "length": 3.1,
  "events": [
    {"part": "tx81z_split", "pitch": "D2", "duration": 0.36, "velocity": 97},
    {"part": "tx81z_split", "pitch": "F4", "at": 0.28, "duration": 0.83, "velocity": 76},
    {"part": "tx81z_split", "pitch": "A4", "at": 0.34, "duration": 0.77, "velocity": 72},
    {"voice": "tx81z_piano_1", "pitch": "E5", "at": 0.91, "duration": 1.1, "release": 0.8}
  ]
}
```

### Demos by instrument family

Run them like `python3 -m synthdive sfx vcsl_reeds -o output/vcsl_reeds.wav`. Each row lists the sounds in the order they appear in the demo.

| Preset | Instruments | Recordings |
| --- | --- | ---: |
| `vcsl_reeds` | Tenor saxophone, saxello, harmonicas in C and F and chromatic | 269 |
| `vcsl_flutes` | Soprano, alto, tenor and bass recorders, small and regular ocarinas | 185 |
| `vcsl_keys` | English, Flemish, French and Italian harpsichords, Yamaha upright, Renaissance organ | 324 |
| `vcsl_strings` | Folk harp, strumstick, psaltery, single notes and glissandos of the dan tranh | 256 |
| `vcsl_mbiras` | Kenyan and Tanzanian kalimbas, mbiras in the Mavembe and Nyamaropa tunings, nyunga nyunga | 103 |
| `vcsl_mallets` | Balafon, vibraphone, hand chimes, tubular glockenspiel, wine glasses, Nepalese hand bells | 161 |
| `vcsl_drums` | Frame drum, darbuka, rope snare, wood blocks, hand claps | 90 |
| `vcsl_effects` | Didgeridoo, ocean drum, ball whistle, train whistle, siren whistle | 23 |

Look up voice names, articulations and the range of each articulation in `tx81z_patches`, `vcsl_articulations` and `articulation_midi_ranges` of `python3 -m synthdive list`. The first articulation is the default. `tenor_sax`, for example, supports `sustain`, `vibrato` and `staccato`, and `vibraphone` supports `soft`, `hard` and `bowed`. Leave out `pitch` for fixed gestures such as `dan_tranh_gliss`.

Without `duration`, a sound plays for the length stored in the bank. With `duration`, `release` sets the length of the ring in seconds. Long sustained wind notes are extended by crossfading the middle of the note. The harmonicas, ocarinas, harpsichords, Yamaha upright and wine glasses play their release recording at the end of a note when there is a matching one. The Yamaha upright is the existing Upright No. 1, edited again from VCSL.

Look up `vcsl_takes` from the render report in the [list of recordings](../synthdive/banks/vcsl.json) to see the original file path, reference note, strength and tuning. To rebuild the bank, prepare the VCSL version named in [sources and edits](../synthdive/banks/CREDITS.txt) and run `python3 tools/build_vcsl.py /path/to/VCSL` where FFmpeg is installed.

## More instruments from VSCO 2 CE

1,207 recorded WAVs were chosen from [VSCO 2 Community Edition by Versilian Studios](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) and arranged into 30 voices and 77 articulations. The `VSCO 1 Percussion` folder of the same repository is included. The new banks are about 278 MB in total and work offline once installed.

### Listening to the demos

| Sound effect preset | Playing order | Recordings |
| --- | --- | ---: |
| `vsco_strings` | Solo violin, violin, viola and cello sections, solo double bass | 744 |
| `vsco_winds` | Piccolo, muted horn, trumpet with straight and harmon mutes | 59 |
| `vsco_keys` | Two upright pianos, two registrations and the pedalboard of a pipe organ | 211 |
| `vsco_bells` | Xylophone, tubular bells, finger cymbals, bell tree, sleigh bells, agogo | 45 |
| `vsco_rhythm` | Tenor drum, large drum, log drum, guiro, maracas, cabasa | 115 |
| `vsco_effects` | Slapstick, vibraslap, flexatone, ratchet, anvil, brake drum, gong | 33 |

```sh
python3 -m synthdive bgm clocktower --bars 8 -o output/clocktower.wav --score-out output/clocktower.json
python3 -m synthdive sfx vsco_strings -o output/vsco_strings.wav
python3 -m synthdive sfx vsco_winds -o output/vsco_winds.wav
python3 -m synthdive sfx vsco_keys -o output/vsco_keys.wav
python3 -m synthdive sfx vsco_bells -o output/vsco_bells.wav
python3 -m synthdive sfx vsco_rhythm -o output/vsco_rhythm.wav
python3 -m synthdive sfx vsco_effects -o output/vsco_effects.wav
```

### Pitched instruments

Write `voice` and `pitch` together and choose the articulation with `articulation`. The first articulation in each row is the default. The ranges below are what the engine accepts.

| Instrument | Range | Articulations |
| --- | --- | --- |
| Solo violin `solo_violin` | G3–C7 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| Violin section `violin_section` | G3–D6 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| Viola section `viola_section` | C3–D6 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| Cello section `cello_section` | C2–F5 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| Solo double bass `solo_contrabass` | E1–B3, vibrato from F#1 | `sustain`, `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| Piccolo `piccolo` | G5–G7, staccato A#5–A#7 | `sustain`, `staccato` |
| Muted horn `muted_horn` | A#2–F5 | `mute` |
| Muted trumpet `muted_trumpet` | A#3–A5 | `straight`, `harmon` |
| Pipe organ `pipe_organ` | manuals C2–C7, pedals C2–F#4 | `quiet`, `full`, `pedal_quiet`, `pedal_full` |
| Upright Nr. 1 `upright_piano` | C1–G7 | `hit` |
| Upright Player `player_piano` | A0–C8 | `hit` |
| Xylophone `xylophone` | G4–C8 | `hit` |
| Tubular bells `tubular_bells` | C5–F6 | `hit` |

- The strings use separate performances for solo and section. `sustain` is the double bass bowed without vibrato, and `vibrato` is bowed with vibrato. Within the range of each voice, the nearest recording is found and tuned to the note.
- You can compare the same key on the two pianos. Both change recordings by strength at `velocity` 54 and 95. The pedal and separate key release events are supported by the existing `piano` voice.
- On the organ, the articulation selects the keyboard and the registration. `pedal_quiet` and `pedal_full` are the low keys played with the feet. They can be layered with the manuals as separate events.

### Percussion without a pitch

| Instrument | Articulations |
| --- | --- |
| Finger cymbals `finger_cymbals`, anvil `anvil`, vibraslap `vibraslap` | `hit` |
| Brake drum `brake_drum`, slapstick `slapstick` | `hammer` and `snap` respectively |
| Gong `gong` | `hit`, `scrape` |
| Bell tree `bell_tree` | `stroke`, `scrape`, `metal`, `wood` |
| Sleigh bells `sleigh_bells` | `hit`, `jingle`, `shake` |
| Agogo `agogo` | `bell_1`, `bell_2`, `bell_3` |
| Flexatone `flexatone` | `shake`, `fast`, `long`, `slap` |
| Tenor drum `tenor_drum`, log drum `log_drum` | `low`, `high` |
| Large drum `large_drum` | `mallet`, `hand`, `sticks`, `brush`, `rimshot` |
| Guiro `guiro` | `scrape`, `fast`, `slow`, `hit`, `short`, `long` |
| Ratchet `ratchet` | `crank`, `fast`, `slow` |
| Maracas `maracas` | `hit`, `shake` |
| Cabasa `cabasa` | `shake`, `roll` |

### Playing and sources

`velocity` is 1–127. When a note and strength have several takes, they alternate in time order. `duration` is in seconds in a sound effect and in quarter notes in BGM. When it is set, `release` gives the longest ring left behind, in seconds. When it is left out, the recorded range in the bank plays. Pizzicato and struck sounds play only once even with a long duration. Bowed sustains and tremolo, wind sustains and the organ hold a long note and then join the part of that take where the player ends the note.

```json
{
  "kind": "bgm", "bpm": 114, "length": 4,
  "events": [
    {"voice":"solo_contrabass","pitch":"D2","articulation":"pizzicato","at":0},
    {"voice":"solo_violin","pitch":"A4","articulation":"vibrato","at":0,"duration":1.5},
    {"voice":"viola_section","pitch":"F4","articulation":"spiccato","at":0.5},
    {"voice":"log_drum","articulation":"high","at":1,"velocity":70},
    {"voice":"solo_violin","pitch":"D5","at":1.5,"duration":1.8},
    {"voice":"xylophone","pitch":"F5","at":2,"velocity":65},
    {"voice":"piccolo","pitch":"D6","articulation":"staccato","at":3,"velocity":68}
  ]
}
```

`vsco_articulations` and `articulation_midi_ranges` in the output of `python3 -m synthdive list` show the articulations and ranges. Look up `vsco_takes` from the render report in the [list of recordings](../synthdive/banks/vsco.json) to see the original path, reference note, strength, correction and length. `offset` and `release_offset` are positions after the original was converted to 32 kHz, and `gate` is the point in the bank where the sustain ends and the ending of the note begins.

To rebuild the bank, prepare the CC0 originals named in [sources and edits](../synthdive/banks/CREDITS.txt) with their folder structure intact and run `python3 tools/build_vsco.py /path/to/VSCO-2-CE` where FFmpeg is installed.

## Timbales, cowbell, claves, glockenspiel and wind chimes

Choose the instrument with `voice` and the articulation with `articulation`. The first articulation of each instrument is the default. `bright_percussion_articulations` in the output of `python3 -m synthdive list` lists all 42 articulations.

| Instrument | Recorded ranges | Articulations |
| --- | ---: | --- |
| Timbales `timbales` | 16 | High and low drum `high` and `low`, rimshot on the high drum `high_rimshot`, short hits `high_short` and `low_short`, accent `accent`, `ruff` with light strokes before a strong hit, and `double` with two hits |
| Cowbell `cowbell` | 29 | Plain hit `hit`, open and muted `open` and `muted`, low bell `low_open` and `low_muted`, double `double`, drumstick `drumstick`, plastic bundle stick `blastick`, and `stopped`, hits at several points with the ring blocked |
| Claves `claves` | 18 | Plain and bright hit `hit` and `bright`, low and high `low` and `high`, `side` with the long sides struck together, and `bounce` |
| Glockenspiel `glockenspiel` | 53 | Regular single notes `hit`, plastic mallet `plastic_mallet`, glissando up and down `glissando_up` and `glissando_down`, fast `fast_glissando_up` and `fast_glissando_down`, slow `slow_glissando_up` and `slow_glissando_down`, and pentatonic scales `pentatonic_up` and `pentatonic_down` |
| Wind chimes `wind_chimes` | 9 | Up and down `up` and `down`, fast up `fast_up`, slow up and down `slow_up` and `slow_down`, irregular shaking `random`, 36-bar chimes with a long ring `long_up` and `long_down`, and an aluminum wind bell `aluminum` |

**Pitch and strength**

- Only single notes of the glockenspiel take a `pitch`. `hit` covers G5–C8 (MIDI 79–108) and `plastic_mallet` C6–G7 (84–103). Write the note that will actually be heard. The original files label octaves differently, so the fundamental of each bar was measured and tuned. The plastic mallet is a recording of a vintage toy glockenspiel, so the instrument itself differs from the regular single notes.
- Stronger recordings start at `velocity` 58 and 96 for the glockenspiel `hit`, at 44, 76 and 104 for the cowbell `hit`, and at 58 and 94 for the claves `hit` and `bright`. When an articulation and strength have several recordings, they alternate in time order.
- `high`, `low` and `high_rimshot` of the timbales are articulations the player named. The other five were sorted from 50 hits without a description by comparing pitch, decay and spacing and by listening. The ruff and the double use the performance exactly as it was recorded in one go.

**Sweeps and rings**

Without `duration`, the speed and ring of the recording are kept. When you set a length for a glockenspiel glissando or a directional wind chime sweep, only the swept part is stretched or shortened, with the pitch kept. After the last hit, the fading part of the same recording is joined on. Plain hits, `random` and `aluminum` play at the recorded speed up to the given length and then decay.

`duration` is in seconds in a sound effect and in quarter notes in BGM. `release` is the longest ring left after it, 0–12 seconds. The defaults are 1.1 seconds for the timbales, 0.85 for the cowbell, 0.35 for the claves, 3.5 for the glockenspiel and 10 for the wind chimes. To hear the whole ring of the 36-bar chimes, set the effect's `length` to 34 seconds or more and leave out `duration` and `release`.

```json
{
  "kind": "bgm", "bpm": 108, "length": 4,
  "events": [
    {"voice":"timbales","articulation":"low","at":0},
    {"voice":"claves","articulation":"side","at":0},
    {"voice":"glockenspiel","pitch":"E6","at":0.25,"velocity":75},
    {"voice":"cowbell","articulation":"low_muted","at":0.5},
    {"voice":"claves","at":1.5},
    {"voice":"glockenspiel","articulation":"plastic_mallet","pitch":"G6","at":2},
    {"voice":"wind_chimes","articulation":"fast_up","at":2.5,"duration":1.5,"release":1.1,"gain":0.35},
    {"voice":"claves","at":3},
    {"voice":"timbales","articulation":"ruff","at":3.25}
  ]
}
```

```sh
python3 -m synthdive sfx timbales -o output/timbales.wav
python3 -m synthdive sfx cowbell -o output/cowbell.wav
python3 -m synthdive sfx claves -o output/claves.wav
python3 -m synthdive sfx glockenspiel -o output/glockenspiel.wav
python3 -m synthdive sfx wind_chimes -o output/wind_chimes.wav
python3 -m synthdive bgm lanterns --bars 4 -o output/lanterns.wav --score-out output/lanterns.json
```

**Sources of the recordings**

All 125 recorded ranges of the five instruments are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). They come from 66 WAVs of [VCSL](https://versilian-studios.com/vcsl/) and [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), and 59 ranges cut from 34 Freesound recordings. With the keys in `percussion_takes` of the render report you can find the original and the edit positions in the [list of recordings](../synthdive/banks/bright_percussion.json). `offset` is where the cut starts in the original, `frames` its length, and `sweep_end` the point inside the cut where the ring begins. The unit is a frame at 32 kHz.

To rebuild the bank, collect the WAVs from the [sources](../synthdive/banks/CREDITS.txt) and the Freesound HQ previews (`<ID>.mp3`) and run `python3 tools/build_bright_percussion.py /path/to/takes` where FFmpeg is installed.

## Conga, bongo and cajon

Play them with `voice` and `articulation`, without `pitch`. The first articulation in each row below is the default. The full list is in `hand_drum_articulations` of `python3 -m synthdive list`.

| Instrument | Recorded ranges | Articulations |
| --- | ---: | --- |
| Conga `conga` | 51 | Open, muted, tap and slap `open`, `muted`, `tap` and `slap`; the high quinto `quinto_open`, `quinto_muted`, `quinto_tap` and `quinto_slap`; the low tumba `tumba_open`, `tumba_muted` and `tumba_tap`; hits on the low drum resting on the floor or lifted, and its slap `low_open`, `low_lifted` and `low_slap`; heel of the hand, fingertips and flam on the quinto `heel`, `tip` and `flam` |
| Bongo `bongo` | 38 | Open on the high and low drum `high_open` and `low_open`, muted `high_muted` and `low_muted`, sustained roll `high_roll` and `low_roll`, slap `open_slap` and `closed_slap`, `manoteo` alternating thumb and fingertips, four-finger roll `high_finger_roll` and `low_finger_roll` |
| Cajon `cajon` | 24 | Bass, short bass and bright tone `bass`, `short_bass` and `tone`; two dull hits `thump` and `thud`; snare and rimshot `snare` and `rimshot`; `slap` and `kick`, which stress the snare and the bass respectively |

**Strength and repetition**

When an articulation and strength have several recordings, they alternate in order. Within `velocity` 1–127, the recording for the next strength is chosen from the values below.

- Open conga and quinto: 58 and 94. Muted: 80. Open tumba: 43, 73 and 103. Muted: 58 and 94.
- Open and muted on both bongo drums, and `bass`, `short_bass` and `tone` of the cajon: 58 and 94. Sustained roll of the bongo: 88.

**Playing length**

Without `duration`, the timing of the recording is kept. When set, it is in seconds in a sound effect and in quarter notes in BGM. `release` is the longest ring left after `duration`, in seconds. The defaults are 0.75 for the conga, 0.6 for the bongo and 0.5 for the cajon.

- The sustained roll of the bongo keeps the strokes going for the given length and joins the ending where the original performance dies away.
- The manoteo and the four-finger roll space the two or four strokes in the recording evenly. The pitch and relative strength of each stroke are kept. Each stroke needs at least 20 ms. On the last beat of the example below, four fingers fall a sixteenth note apart.

```json
{
  "kind": "bgm", "bpm": 104, "length": 4,
  "events": [
    {"voice":"cajon","articulation":"bass","at":0,"velocity":100},
    {"voice":"conga","articulation":"muted","at":0.5,"velocity":72},
    {"voice":"cajon","articulation":"snare","at":1},
    {"voice":"conga","articulation":"open","at":1.5,"velocity":98},
    {"voice":"bongo","articulation":"manoteo","at":2,"duration":0.75},
    {"voice":"conga","articulation":"tumba_open","at":2.75},
    {"voice":"bongo","articulation":"high_finger_roll","at":3,"duration":1}
  ]
}
```

```sh
python3 -m synthdive sfx conga -o output/conga.wav
python3 -m synthdive sfx bongo -o output/bongo.wav
python3 -m synthdive sfx cajon -o output/cajon.wav
python3 -m synthdive sfx quinto_techniques -o output/quinto_techniques.wav
python3 -m synthdive bgm plaza --bars 4 -o output/plaza.wav --score-out output/plaza.json
```

**Sources and attribution**

Of the 113 ranges in the [list of recordings](../synthdive/banks/hand_drums.json), 108 are CC0. They are 86 WAVs of [VCSL](https://versilian-studios.com/vcsl/) and [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), and 22 ranges cut from Freesound recordings by [Sassaby](https://freesound.org/people/Sassaby/packs/28352/), [KJose](https://freesound.org/people/KJose/packs/33631/), [segaface](https://freesound.org/people/segaface/packs/12574/) and [bikesnbassboi](https://freesound.org/people/bikesnbassboi/sounds/517522/). VCSL does not say where hit1, 2 and 3 of the cajon were struck, so they were sorted by tone and decay into `tone`, `short_bass` and `bass`. The bongo slaps by KJose were also separated into open and closed by listening to the ring of each hit within one file and comparing lengths.

The 5 recordings of `heel`, `tip` and `flam` on the conga are [Natal Quinto by ramjac](https://freesound.org/people/ramjac/packs/1302/), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). When you distribute a result that uses them, put the source and changes given in `percussion_attributions` of the render report in your credits. Among the demos, only `quinto_techniques` uses these recordings.

The keys in `percussion_takes` let you find the originals in the list of recordings. `offset` is where the cut starts in the original, `frames` its length, `onsets` the start of each stroke, and `end` the point where a roll passes into its ending. The unit is a frame at 32 kHz. To rebuild the bank, collect the WAVs from the [sources](../synthdive/banks/CREDITS.txt) and the Freesound HQ previews (`<ID>.mp3`) and run `python3 tools/build_hand_drums.py /path/to/takes` where FFmpeg is installed.

## Tambourine, triangle and shaker

The three instruments are played without `pitch`. Choose the instrument with `voice` and the articulation with `articulation`. `hand_percussion_articulations` in the output of `python3 -m synthdive list` shows the articulations of each instrument.

| Instrument and default articulation | Recordings | Articulations |
| --- | ---: | --- |
| `tambourine` · `hit` | 18 | Hit `hit`, shake `shake`, down and up `down` and `up`, regular, slow and fast roll `roll`, `slow_roll` and `fast_roll`, crescendo `crescendo` |
| `orchestral_triangle` · `open` | 13 | Open hit `open`, short ring `damped`, muted `muted`, roll `roll` |
| `shaker` · `shake` | 25 | Down and up `down` and `up`, double `double_down` and `double_up`, large shaker `large_down` and `large_up`, hit `hit`, slap `slap`, roll `roll`, egg shaker crescendo `crescendo` |

- The shaker's default `shake` alternates down and up in playing order. Each direction alternates two recordings, and from `velocity` 80 the bright HighFaster sound is chosen. `double_down` and `double_up` play each direction of the original Double group once. If you need both directions, write two events.
- The three triangle hits separate the original Hit, HitM and HitFM by the length of their ring. Playing `damped` or `muted` stops an `open` or `roll` that is still ringing. This also applies to the first hit of the next loop. When `voice` is `triangle`, leaving out the articulation gives the existing triangle wave, and naming one gives the recorded triangle.
- Regular tambourine hits and triangle hits use strong recordings from `velocity` 84. The regular tambourine roll has three strengths, 1–57, 58–97 and 98–127.
- Without `duration`, a sound plays for its recorded length. When set, a roll stops at that point and its recorded ending follows. `crescendo` places the peak of the recorded swell at that point and continues with the performance dying away. The length is in seconds in a sound effect and in quarter notes in BGM. `release` is the longest time left after `duration`, 0–12 seconds.

In the bar below, the shaker changes direction regardless of strength, and the ring of the triangle is cut on beat 3.

```json
{
  "kind": "bgm", "bpm": 112, "length": 4,
  "events": [
    {"voice":"orchestral_triangle","articulation":"open","at":0},
    {"voice":"shaker","at":0,"velocity":94},
    {"voice":"shaker","at":0.5,"velocity":65},
    {"voice":"tambourine","articulation":"hit","at":1},
    {"voice":"shaker","at":1,"velocity":88},
    {"voice":"shaker","at":1.5,"velocity":68},
    {"voice":"orchestral_triangle","articulation":"muted","at":2},
    {"voice":"tambourine","articulation":"fast_roll","at":3,"duration":1,"release":0.3}
  ]
}
```

```sh
python3 -m synthdive sfx tambourine -o output/tambourine.wav
python3 -m synthdive sfx orchestral_triangle -o output/orchestral_triangle.wav
python3 -m synthdive sfx shaker -o output/shaker.wav
python3 -m synthdive bgm boardwalk --bars 4 -o output/boardwalk.wav --score-out output/boardwalk.json
```

50 WAVs of [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) and [VCSL](https://versilian-studios.com/vcsl/) and 6 ranges cut from the [tambourine](https://freesound.org/people/brunoboselli/sounds/699895/) and [egg shaker](https://freesound.org/people/brunoboselli/sounds/249706/) by brunoboselli are all CC0. Look up the keys from `percussion_takes` of the render result in the [list of recordings](../synthdive/banks/hand_percussion.json). `offset` is the start position in the original, and `frames`, `end` and `peak` are the length of the cut, the end of the roll and the peak of the crescendo. The unit is a frame at 32 kHz.

To rebuild the bank, collect the original WAVs named in the [sources](../synthdive/banks/CREDITS.txt) and the Freesound HQ previews `699895.mp3` and `249706.mp3`, then run `python3 tools/build_hand_percussion.py /path/to/takes` where FFmpeg is installed.

## Timpani, concert bass drum and orchestral cymbals

For the timpani, write a note from D2 to A3 in `pitch`. The concert bass drum and the orchestral cymbals have no pitch and are set with `voice` and `articulation`. The first articulation of each instrument below is the default.

| Instrument | Articulations and number of recordings |
| --- | --- |
| `timpani` | Regular hit `hit` 18, damped `damped` 4, roll `roll` 10, roll that grows `crescendo` 1, short rising `glissando` 2 |
| `concert_bass_drum` | Regular hit `hit` 8, muted `muted` 6, hit on the side `side_hit` 1, roll `roll` 4, fast roll `fast_roll` 4, crescendo `crescendo` 2, rubbing `rub` 2 |
| `orchestral_cymbal` | Crash of a pair `clash` 8, short crash `short_clash` 2, hit on a suspended cymbal `suspended` 4, stick `stick` 3, bell `bell` 3, roll `roll` 3, crescendo `crescendo` 5, bow `bowed` 2, scrape `scrape` 2 |

- `velocity` sets the strength. When a note and strength have several recordings, they alternate in order. The timpani rolls were recorded at two strengths on each of five drums, and the strong roll is used from 84. The timpani choose the nearest recording and transpose it to the requested note.
- Without `duration`, a sound plays at its original length. When set, it is in seconds in a sound effect and in quarter notes in BGM. `release` is the longest ring left after `duration`, 0 to 12 seconds. For a named articulation the defaults are 2.2 seconds for the timpani, 7 for the bass drum and 10 for the cymbals. A sound effect rings until the end of the file, and BGM rings on into the next loop.
- `roll` and `fast_roll` stop the strokes at the given point. The timpani continue with the ending of the same performance, and the bass drum and cymbals with a separate release recording that matches the strength. Long rolls crossfade and repeat the inside of the recording.
- The `duration` of a `crescendo` is the length up to the beat you want to stress. The recording closest in length is chosen, and the part before the peak is either cut to start softly or stretched with the pitch kept. The performance and the ring after the peak continue as they are. In the example below, the bass drum and cymbal swell together to the end of beat 4 and the timpani enter on the first beat of the next bar.
- The timpani `glissando` uses two ranges of a recording in which the pitch actually rises. The author says that they include damping by hand, mallet pressure and sliding, and does not label the movement in each range. Use of the pedal could not be confirmed. `pitch` is the starting note, and the size of the change is fixed by the recording.

```json
{
  "kind": "bgm", "bpm": 116, "length": 8,
  "events": [
    {"voice":"concert_bass_drum","articulation":"crescendo","at":0,"duration":4,"release":2.2},
    {"voice":"orchestral_cymbal","articulation":"crescendo","at":2,"duration":2,"release":3.2},
    {"voice":"timpani","articulation":"hit","pitch":"D2","at":4,"velocity":110},
    {"voice":"timpani","articulation":"damped","pitch":"A2","at":5.5},
    {"voice":"timpani","articulation":"roll","pitch":"D3","at":6,"duration":1.5,"release":0.75}
  ]
}
```

```sh
python3 -m synthdive sfx timpani_techniques -o output/timpani_techniques.wav
python3 -m synthdive sfx concert_bass_drum -o output/concert_bass_drum.wav
python3 -m synthdive sfx orchestral_cymbal -o output/orchestral_cymbal.wav
python3 -m synthdive bgm bastion --bars 4 -o output/bastion.wav --score-out output/bastion.json
```

The [VSCO 2 CE timpani](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e/Percussion/Timpani), the [VCSL bass drum and cymbals](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409), the [altered timpani hits by spt3125](https://freesound.org/people/spt3125/sounds/24809/) and the [timpani roll by hallkev](https://freesound.org/people/hallkev/sounds/428611/) are all CC0. The 18 regular timpani hits reuse the existing bank. The newly added material is 76 performances and 11 dedicated releases.

`percussion_takes` in the render result shows the takes that were used. In the [list of recordings](../synthdive/banks/orchestral_percussion.json), `offset`, `frames`, `end` and `peak` are in frames at 32 kHz, and `dynamic` is the lowest velocity of that strength. A name ending in `_rel` is the `release_file` connected to the performance of the same name. To rebuild the bank, collect the WAV files from the [sources](../synthdive/banks/CREDITS.txt) and the Freesound HQ previews `24809.mp3` and `428611.mp3`, and run `python3 tools/build_orchestral_percussion.py /path/to/takes` where FFmpeg is installed.

## Marimba single strokes, double strokes, rolls and dead strokes

Set `voice` to `marimba` and write a note from F2 to C7 in `pitch`. Without an articulation, the existing VCSL single notes are used. `raindrops` is a 108 BPM solo marimba loop that mixes the four articulations.

| `articulation` | Sounds | Strength chosen by `velocity` |
|---|---|---|
| `single_stroke` | 30 single notes with yarn mallets | 1–57 pp, 58–97 mf, 98–127 ff |
| `double_stroke` | 25 ranges with the last two strokes of real rolls | 1–97 mf, 98–127 ff |
| `roll` | 30 rolls played with mallets | 1–57 pp, 58–97 mf, 98–127 ff |
| `dead_stroke` | 25 strokes in which the mallet stops the bar from ringing | 1–75 pp, 76–127 ff |

- Within one strength, the nearest recording is chosen and transposed according to its measured frequency. In the 85 originals, 25 ranges were marked for double strokes. It could not be confirmed that they are dedicated recordings of two strokes with the same hand.
- A double stroke plays through the ring between the two strokes and the decay of the last one. The default spacing is the 84–142 ms of the original, adjusted by the transposition ratio. If you want a certain spacing, set `gap_ms` from 60 to 180.
- Without `duration`, the recording plays to its end. When set, `release` (0.48 seconds by default) starts after that length. Leave enough length to hear the second stroke of a double stroke. For a long note, a roll crossfades and repeats the strokes in the middle and ends with the real decay of the bar.

```json
{
  "kind": "sfx", "length": 5, "room": 0.12,
  "events": [
    {"voice":"marimba","articulation":"single_stroke","at":0.05,"pitch":"C4","velocity":85},
    {"voice":"marimba","articulation":"dead_stroke","at":0.9,"pitch":"C4","velocity":85},
    {"voice":"marimba","articulation":"double_stroke","at":1.6,"pitch":"G4","gap_ms":115},
    {"voice":"marimba","articulation":"roll","at":2.35,"pitch":"C5","duration":1.7,"release":0.6}
  ]
}
```

```sh
python3 -m synthdive sfx marimba_single_stroke -o output/marimba_single_stroke.wav
python3 -m synthdive sfx marimba_double_stroke -o output/marimba_double_stroke.wav
python3 -m synthdive sfx marimba_roll -o output/marimba_roll.wav
python3 -m synthdive sfx marimba_dead_stroke -o output/marimba_dead_stroke.wav
python3 -m synthdive bgm raindrops --bars 4 -o output/raindrops.wav --score-out output/raindrops.json
```

The [marimba recordings of the University of Iowa](https://theremin.music.uiowa.edu/Mismarimba.html) were played by Andrew Thierauf. The [university's terms of use](https://theremin.music.uiowa.edu/MIS.html) allow them in projects. The [sources](../synthdive/banks/CREDITS.txt) and the [pitch and position of each recording](../synthdive/banks/marimba_techniques.json) are included in the bank. `marimba_takes` in the render result shows the entries that were used, and `marimba_adaptations` the double strokes made from rolls.

To rebuild the bank, collect the pp and mf octave AIFFs from the list above and the [separate ff stereo AIFFs](https://theremin.music.uiowa.edu/MIS-Pitches-2012/MISmarimba2012.html) in one folder and run `python3 tools/build_marimba.py /path/to/takes` where FFmpeg is installed.

## Harp glissandos, arpeggios, harmonics and mutes

Set `voice` to `harp`. Without an articulation, the existing concert harp single notes play. `waterlily` is a solo harp loop that mixes the four articulations.

| `articulation` | Recordings | How to play it |
|---|---|---|
| `glissando` | 3 up, 3 down, 2 up and back | `direction` is `up` (default), `down` or `up_down`. The takes of each direction alternate in playing order. |
| `arpeggio` | 1 chord rolled in one motion on a small tuned toy harp | Without `pitches`, the recorded chord plays as it is. |
| `arpeggio` with `pitches` | VCSL concert harp single notes | Choose 2 to 8 notes from A1–C#7 and roll them `up` or `down`. Set `spread`, the time from the first note to the last, shorter than `duration`. |
| `harmonic` | 2 recorded flageolets on C5 | `pitch` is the pitch you hear (C4–C6). `velocity` 1–82 and 83–127 use different recordings. `duration` and the optional `release` set the ring. |
| `mute` | 8 recorded étouffés, in which the hand stops the string from ringing | `pitch` is G2–F4. The nearest string is chosen from a C major scale recorded from C3 to C4. The last C4 rings longer before it is stopped. |

- For harmonics and mutes, the frequency of the original is measured and transposed to the requested note. There is no function that cuts all notes already ringing.
- Glissandos and the recorded arpeggio play at their original pitch with `speed` from 0.6 to 1.6. These two and the mute play to the end of the recording when `duration` is left out. If the given length is shorter, the end is faded.
- A chord you roll yourself needs `duration`, and all its strings start their release at the same time. The default `spread` is 0.3 or 60% of `duration`, whichever is smaller. `at`, `duration` and `spread` are in seconds in a sound effect and in quarter notes in BGM. `release` is always in seconds.

```json
{
  "kind": "sfx", "length": 7, "room": 0.15,
  "events": [
    {"voice":"harp","articulation":"glissando","direction":"up","at":0.05},
    {"voice":"harp","articulation":"arpeggio","at":1.4,"pitches":["C3","G3","E4","D5"],"spread":0.48,"duration":1.7},
    {"voice":"harp","articulation":"harmonic","at":2.4,"pitch":"C5","duration":1.2,"velocity":86},
    {"voice":"harp","articulation":"mute","at":3.9,"pitch":"D3"},
    {"voice":"harp","articulation":"arpeggio","at":4.6,"duration":2.2}
  ]
}
```

```sh
python3 -m synthdive sfx harp_glissando -o output/harp_glissando.wav
python3 -m synthdive sfx harp_arpeggio -o output/harp_arpeggio.wav
python3 -m synthdive sfx harp_harmonic -o output/harp_harmonic.wav
python3 -m synthdive sfx harp_mute -o output/harp_mute.wav
python3 -m synthdive bgm waterlily --bars 4 -o output/waterlily.wav --score-out output/waterlily.json
```

The [harmonics](https://commons.wikimedia.org/wiki/File:String_harmonic_overtones_on_a_harp.oga), [étouffés](https://commons.wikimedia.org/wiki/File:Etouffer.ogg), [C major glissando](https://commons.wikimedia.org/wiki/File:Gliss.ogg) and [chord glissando](https://commons.wikimedia.org/wiki/File:AkkordGliss.ogg) were released into the public domain by Daniel Musiklexikon. The glissandos by [everythingsounds](https://freesound.org/people/everythingsounds/sounds/594961/) and [designerschoice](https://freesound.org/people/designerschoice/sounds/809123/) and the [small harp arpeggio by dobroide](https://freesound.org/people/dobroide/sounds/4501/) are CC BY 4.0. Include the [credits](../synthdive/banks/CREDITS.txt) when you distribute a WAV that uses them.

`harp_takes` in the render result can be checked against the [list of recorded ranges and frequencies](../synthdive/banks/harp_techniques.json). `harp/key_layer` is an entry of the existing single-note bank. Chords you specified yourself also appear in `harp_adaptations`. To rebuild the bank, collect the four Commons originals above and the Freesound HQ previews `594961.mp3`, `809123.mp3` and `4501.mp3` in one folder and run `python3 tools/build_harp.py /path/to/takes` where FFmpeg is installed.

## Piano pedal, releases and glissandos

Set the articulations below on events whose `voice` is `piano`. `piano_study` is an 84 BPM piano loop in which you can hear all four together.

| articulation | Recordings | Role in the score |
|---|---|---|
| `sustain_pedal` | 60 pedal sustains of a Steinway B | Presses the pedal at `at` and lifts it after `duration`. Write it once for the whole chord on the same piano. |
| `key_release` | 83 hammer return sounds of a Yamaha C5, one per key | Names a key with `pitch` and gives only the sound of the finger leaving it. A0 to G7 was recorded in semitones. |
| `pedal_noise` | 8 pedal movement sounds of a Knight upright | Set `action` to `down` or `up`. Four takes per direction alternate, and the state of the pedal does not change. |
| `glissando` | 4, including a black-key run up and a sweep on an Essex piano | `direction` is `up` (default) or `down`. Two takes per direction alternate. `speed` is 0.6 to 1.6, 1 by default. |

The `duration` of a note is the time the finger holds the key down. If the pedal goes down during a note, the notes already sounding are held too. If it goes down after the finger has left, it does not revive a note that has ended. If the pedal is lifted first, notes still held by the fingers keep sounding. Once both the key and the pedal are released, the note decays over the `release` time, and the 48 existing Steinway damper releases are used to match the range and strength. Pedal sustains decay naturally within 20 seconds for low notes, 15 for middle notes and 9 for high notes, measured on the original, and do not loop.

- `key_release` on a regular note sets the relative volume of the hammer return sound. It is 0 to 4. The default is 0.55 where the note overlaps the pedal, and 0 elsewhere, as in existing scores. `pedal_noise` on a `sustain_pedal` event is 0 to 4, 1 by default. Setting it to 0 keeps the sustaining effect of the pedal.
- For each separate piano, give its notes and its pedal the same `line` name. Events without one share a default piano. Pedal ranges of the same piano cannot overlap. Ranges that cross the loop boundary of BGM work too.
- A pedal range needs `duration`. For the other three articulations, leaving it out plays the recording to its end, and setting it plays only up to that length. In SFX they stop at the end of the project. A glissando is a fixed-range effect recorded as a whole performance. You do not set its first and last note, and the pitch is kept when the speed changes.

```json
{
  "kind":"sfx", "length":4, "room":0.1,
  "events":[
    {"voice":"piano","articulation":"sustain_pedal","at":0,"duration":2.4,"pedal_noise":0.8},
    {"voice":"piano","at":0.1,"pitch":"D3","duration":0.3,"velocity":73,"key_release":0.6},
    {"voice":"piano","at":0.4,"pitch":"A3","duration":0.35,"velocity":70},
    {"voice":"piano","at":0.7,"pitch":"F4","duration":0.4,"velocity":78}
  ]
}
```

```sh
python3 -m synthdive sfx piano_sustain_pedal -o output/piano_sustain_pedal.wav
python3 -m synthdive sfx piano_key_release -o output/piano_key_release.wav
python3 -m synthdive sfx piano_pedal_noise -o output/piano_pedal_noise.wav
python3 -m synthdive sfx piano_glissando -o output/piano_glissando.wav
python3 -m synthdive bgm piano_study --bars 4 -o output/piano_study.wav --score-out output/piano_study.json
```

The pedal comparison demo plays the same strokes once without the pedal and once with it. In the separate demos of key release and pedal noise, the whole WAV is normalized so that the quiet sounds are easy to hear.

[Versilian VCSL](https://github.com/sgossner/VCSL), the [black-key run by gracebirkita](https://freesound.org/people/gracebirkita/sounds/146271/) and the [Essex piano sweep by Thskk](https://freesound.org/people/Thskk/sounds/396964/) are CC0. The direction of the Essex recording was judged by ear and by frequency analysis. The key return sounds are from [Salamander Grand Piano v3](https://sfzinstruments.github.io/pianos/salamander/) by Alexander Holm (CC BY 3.0). Include the [credits](../synthdive/banks/CREDITS.txt) when you distribute a WAV that uses them. `piano_takes` in the render result can be checked against the [list by file](../synthdive/banks/piano_techniques.json).

To rebuild the bank, collect the VCSL Sus and Pedal WAVs from the list, `rel1.flac` to `rel83.flac` of Salamander, and the Freesound HQ previews `146271.mp3` and `396964.mp3` in one folder, then run `python3 tools/build_piano.py /path/to/takes` where FFmpeg is installed. The existing `piano.npz` is used as it is.

## Wind articulations

Set `articulation` on the four brass and four woodwind instruments. The range is the same as for the existing instruments, and note names are concert pitch. Without an articulation, the existing sustain plays.

| articulation | Recorded ranges | How it plays |
|---|---:|---|
| `legato` | 57 | When legato notes of the same instrument and the same `line` touch or overlap, the next attack is skipped. The moment the note changes in the recording is aligned to the next note. |
| `staccato` | 303 | Plays once with a short attack of each instrument. Notes that have several strengths use the strong one from velocity 78, and repeating the same note alternates recordings. |
| `vibrato` | 90 | Plays single notes with vibrato. Includes 18 from the existing oboe Vib bank. |
| `flutter_tonguing` | 44 | Transposes and mixes in flutter-tongued recordings, and modulates the level of the instrument's sustain with the tongue flutter measured in them. |

Legato connects rising and falling semitones and whole tones by default. It also uses intervals with extra recordings, such as the minor third of the clarinet and the rising major third of the horn. If the interval is not there, only the sustains crossfade. Notes connect across the loop boundary too, and a note after a rest is attacked anew. When several voices overlap on the same instrument, give each voice a different name in `line`.

| voice | Instrument recorded for legato transitions | Instrument recorded for vibrato | Instrument recorded for flutter tonguing |
|---|---|---|---|
| flute | Flute | Flute | Chinese bamboo flute |
| oboe | Clarinet | Oboe | Chinese bamboo flute |
| clarinet | Clarinet | Clarinet | Bass clarinet |
| bassoon | Clarinet | Bassoon | Bass clarinet |
| horn | Horn for a rising major third, otherwise trumpet | Trombone | Horn |
| trumpet | Trumpet | Trumpet | Trumpet |
| trombone | Trumpet | Trombone | Trumpet |
| tuba | Trumpet | Tuba | Tuba |

`wind_takes` in the render result holds the recording keys from the [list of originals](../synthdive/banks/wind_techniques.json). Entries that mix in a recording of another instrument appear in `wind_adaptations`. The 18 oboe sustains for legato are not part of the recording counts of the four articulations in the table. Outside the actual range of an articulation's recordings, a nearby recording is transposed, so the tone can differ from the original.

```json
{
  "kind":"sfx", "length":3.5, "room":0.1,
  "events":[
    {"voice":"flute","articulation":"legato","at":0,"pitch":"E5","duration":0.5},
    {"voice":"flute","articulation":"legato","at":0.5,"pitch":"F5","duration":0.7},
    {"voice":"trumpet","articulation":"staccato","at":1.3,"pitch":"D4","duration":0.2},
    {"voice":"oboe","articulation":"vibrato","at":1.6,"pitch":"A4","duration":1.3},
    {"voice":"horn","articulation":"flutter_tonguing","at":1.6,"pitch":"F4","duration":1.3}
  ]
}
```

```sh
python3 -m synthdive sfx wind_legato -o output/wind_legato.wav
python3 -m synthdive sfx wind_staccato -o output/wind_staccato.wav
python3 -m synthdive sfx wind_vibrato -o output/wind_vibrato.wav
python3 -m synthdive sfx wind_flutter_tonguing -o output/wind_flutter_tonguing.wav
python3 -m synthdive bgm windswept --bars 4 -o output/windswept.wav --score-out output/windswept.json
```

The sounds are single wind notes from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), the isolated flutter-tonguing recordings of [CBFdataset](https://doi.org/10.5281/zenodo.5744336), and scales and single notes from Freesound. The legato was selected from recorded scales, and some of the players did not mark slurs. The flutter tonguing of the trumpet and bass clarinet and the tuba vibrato by PhonosUPF are processed recordings. Some material is CC BY 3.0 or 4.0, so check the [credits](../synthdive/banks/CREDITS.txt) when you distribute the result.

To rebuild the bank, collect in one folder the 390 VSCO WAVs of the list of originals (without the references to the existing oboe bank), the 12 Freesound HQ previews (`ID.mp3`), and the WAVs and CSVs of `1C_Iso_FT`, `2G_Iso_FT` and `3G_Iso_FT` from CBFdataset 1.2. Then run `python3 tools/build_winds.py /path/to/takes` where FFmpeg is installed.

## String legato, staccato, tremolo and vibrato

When `voice` is `strings`, `articulation` chooses how it is played. All four accept C2 to E6 (MIDI 36 to 88). Pitches without a recording transpose a nearby one. Without an articulation, the existing section sustain plays.

| articulation | Ranges included | How it plays |
|---|---:|---|
| `legato` | 35 | Rising and falling semitones and whole tones taken from recorded cello and violin scales. The point where the note changes is aligned to the start of the next note and mixed with the section sustain. |
| `staccato` | 68 | Soft and strong, with 2 takes each, for each of 17 cello pitches. Strong from velocity 78, and the same note alternates its takes. Plays only once however long you hold it. Separate from the existing `spiccato`. |
| `tremolo` | 30 | Cello, viola and violin sections moving the bow back and forth quickly. Notes with two strengths are mixed over velocity 52 to 102. |
| `vibrato` | 34 | Keeps the real pitch movement of a solo double bass and violin. Changes to strong from velocity 78. On long notes, tremolo and vibrato crossfade and repeat the sustained part. |

Two `legato` notes on the same `line` connect when they touch or overlap. Instead of the release of the first and the attack of the second, the sounds overlap for up to 75ms. The end and the start of looping BGM connect too. Repeated notes, and leaps other than a semitone or whole tone, connect only their sustains. After a rest, a new bow starts. Give each independent voice a different `line` name. Without one, everything is treated as one voice, and notes that start at the same time within it are left out of the automatic connection.

```json
{
  "kind":"sfx", "length":2.8, "room":0.12,
  "events":[
    {"voice":"strings","articulation":"legato","line":"lead","at":0,   "pitch":"C4","duration":0.6},
    {"voice":"strings","articulation":"legato","line":"lead","at":0.6, "pitch":"D4","duration":0.4},
    {"voice":"strings","articulation":"legato","line":"lead","at":1,   "pitch":"Eb4","duration":1.1}
  ]
}
```

```sh
python3 -m synthdive sfx string_legato -o output/string_legato.wav
python3 -m synthdive sfx string_staccato -o output/string_staccato.wav
python3 -m synthdive sfx string_tremolo -o output/string_tremolo.wav
python3 -m synthdive sfx string_vibrato -o output/string_vibrato.wav
python3 -m synthdive bgm chamber --bars 4 -o output/chamber.wav --score-out output/chamber.json
```

`string_takes` in the render result shows the keys of the recordings played from the new bank, as in the [list of recordings](../synthdive/banks/string_techniques.json). The legato selects the parts where notes connect in scales played on [the cello by xserra](https://freesound.org/people/xserra/sounds/176099/) (CC BY 4.0) and [the violin by MTG](https://freesound.org/people/MTG/sounds/356437/) (CC BY 3.0). The originals do not mark which parts were played in one bow. Include the [credits](../synthdive/banks/CREDITS.txt) when you distribute a WAV that uses the transition recordings. The staccato is from [the cello by Karoryfer and Bigcat](https://github.com/sfzinstruments/karoryfer-bigcat.cello), and the tremolo, vibrato and section sustains are from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE). Both libraries are CC0.

To rebuild the bank, collect the 132 original WAVs of the list and the Freesound HQ previews `176099.mp3` and `356437.mp3` in one folder and run `python3 tools/build_strings.py /path/to/takes` where FFmpeg is installed.

## Bass slap, pop and ghost notes

```sh
python3 -m synthdive sfx slap -o output/slap.wav --score-out output/slap.json
python3 -m synthdive sfx pop -o output/pop.wav --score-out output/pop.json
python3 -m synthdive sfx ghost_note -o output/ghost_note.wav --score-out output/ghost_note.json
python3 -m synthdive bgm pocket --bars 4 -o output/pocket.wav --score-out output/pocket.json
```

`finger_bass` and `pick_bass` share one recorded bank for the three articulations. Without `articulation`, the existing finger or pick single notes play. Notes are set by name or by string and fret, and repeating the same note uses several recordings from nearby pitches in order.

| articulation | Recordings | MIDI | Performance |
| --- | ---: | --- | --- |
| `slap` | 14 | 26–43 | A low hit with the thumb |
| `pop` | 21 | 33–55 | A bright hit as the pulled string snaps against the frets |
| `ghost_note` | 104 | 26–55 | A short hit with the ring stopped by the fingers. The pitch selects the position of the hand. |

```json
{
  "kind": "bgm", "length": 2, "bpm": 106, "room": 0.06,
  "events": [
    {"voice":"finger_bass", "articulation":"slap", "at":0, "string":3, "fret":0, "velocity":105, "duration":0.38},
    {"voice":"finger_bass", "articulation":"ghost_note", "at":0.5, "velocity":98, "duration":0.12},
    {"voice":"finger_bass", "articulation":"pop", "at":0.75, "pitch":"A2", "velocity":93, "duration":0.3},
    {"voice":"finger_bass", "articulation":"ghost_note", "at":1.25, "pitch":"A1", "velocity":72, "duration":0.13}
  ]
}
```

- Slap and pop transpose a real hit from a nearby note. For a long note, it is joined in phase to a Yamaha RBX finger note with its plucked part skipped.
- Ghost notes do not change pitch. Strengths 1–63 and 64–95 are soft and strong playing on the Darkblack, with four takes at each of 12 hand positions. Without a pitch, the E1 position is used. Strengths 96–127 alternate 8 hits on a Fender regardless of pitch.
- The three articulations are independent events. They are not used together with `moves`, `muted: true`, `vibrato_cents` or `bend_semitones`. The next hit on the same string cuts the release of the previous one.
- `bass_takes` in the render result shows the names of the chosen recordings. [Originals and cut ranges](../synthdive/banks/bass_techniques.json) records the file name or Freesound ID with the start and end times.

All the added bass recordings are CC0. They are ghost notes from [Karoryfer Black And Blue Basses](https://shop.karoryfer.com/pages/free-black-and-blue-basses) and hits separated from performances on [Ken Smith](https://freesound.org/people/hkutluay/sounds/147299/), [Charvel](https://freesound.org/people/CVLTIV8R/sounds/799415/) and [Fender Jazz Bass](https://freesound.org/people/GRD-music-/packs/23245/) basses. The individual hits in the Freesound recordings were sorted into slap, pop and ghost by ear. The electric guitar in `pocket` is separate CC BY 4.0 material, so include the [credits](../synthdive/banks/CREDITS.txt) when you distribute it.

To rebuild the bank, collect the Darkblack WAVs of the list of originals and the Freesound HQ preview MP3s (named sound ID.mp3) in one folder and run `python3 tools/build_bass.py /path/to/takes`. Rendering needs neither the originals nor FFmpeg.

## Rebuilding the full-band electric guitar session

Run from the root of the repository, this rebuilds an 8-bar performance in E minor at 112 BPM from the built-in samples and the [session scores](../examples/guitar). The plain command makes `output/guitar/tap_master.wav`. No earlier working files are needed. `-o` changes the output folder.

```sh
python3 -m examples.guitar.render
python3 -m examples.guitar.render --take tap_long
python3 -m examples.guitar.render --take all
```

| `--take` | What to listen for |
|---|---|
| `legato` | Hammer-ons, pull-offs and slides that follow on the same string after one pick stroke |
| `wah`, `pinch` | A wah pedal that opens along with the bend, pinch harmonics, and a widening vibrato |
| `dive`, `dive_alt` | The dive bomb at 7.05 seconds. The second version dives once more at 16.26 seconds and returns on the first beat of the loop |
| `tap` (default), `tap_long` | The [default score](../examples/guitar/tap.json) has 18 notes from 5.75 seconds, and the [long version](../examples/guitar/tap_long.json) 34 notes from 4.53 seconds. You can compare the [frets and times](../examples/guitar/TAB.en.txt) of both. |
| `all` | All the versions above, plus the early double-tracked riff (`double.wav`), 7 accompaniment stems (`rhythm/`), and the early solo with its 8 stems (`first/`) |

The `_master.wav` of each version is a 48 kHz, 24-bit stereo loop that sums the shared accompaniment `band.wav` and `_lead.wav` at 0 dB. For the early accompaniment and the early solo, the stems in each folder sum together. `_DI.wav` holds the performance before the pedals. `_controls.mid` has no notes. It holds the wah (CC4) and the whammy bar movement of that version (pitch bend ±36 semitones). The bar is already applied in the DI, so connect only the wah.

To change the dive bomb, edit `whammy` in both events at the same time, `picking` and `pinch_harmonic`. The tapping is adjusted with `tap` and `strength` in `moves`. If you moved a note, check the `position` of the wah too. The [session credits](../examples/guitar/CREDITS.txt) list the sources of the recordings and the changes.

## Single-note picking, ghost notes and power chords on electric guitar

`pick_riff` is a 112 BPM guitar solo that repeats short E2 notes and mixes in ghost notes and power chords. `--seed` varies the picking strength and timing slightly.

`pick_band` is a full-band arrangement that spreads the same riff over two performances, left and right. The low single notes are cut short with palm muting, and on some strong beats the fifth on the next string is struck briefly too. The pick bass slides from C2 to D2 in bars 3 and 7, and the drums play tom fills in bars 4 and 8. In `parts` of the score you can set the layer volume and reverb of `guitars`, `bass`, `kick` and `kit` separately. The palm muting uses EG-IPT recordings (CC BY 4.0), so include the [credits](../synthdive/banks/CREDITS.txt) when you distribute it.

`pick_solo` places a separate `lead` part over `pick_band`. The slide that pushes D4 up to E4 in bar 1 returns an octave higher in bar 5. Two muted strings are scraped just before the bend, and long notes have vibrato. Short passages connect several frets with one pick stroke, and in bar 8 a string pulled once is simply let down again. The default tone of the lead is [studio_lead](#electric-guitar-pedals-and-legato).

```sh
python3 -m synthdive bgm pick_solo --bars 8 -o output/pick_solo.wav --score-out output/pick_solo.json
python3 -m synthdive bgm pick_band --bars 8 -o output/pick_band.wav --score-out output/pick_band.json
python3 -m synthdive bgm pick_riff --bars 8 -o output/pick_riff.wav --score-out output/pick_riff.json
python3 -m synthdive sfx picking -o output/picking.wav
python3 -m synthdive sfx guitar_ghost -o output/guitar_ghost.wav
python3 -m synthdive sfx power_chord -o output/power_chord.wav
```

Set `voice` to `electric_guitar`. Without an articulation, the existing Gibson SG single notes are used.

| `articulation` | How to play it |
|---|---|
| `picking` | Single notes E2–C6. `velocity` 1–32, 33–64, 65–96 and 97–127 use different performances. Within the same range and strength, 4 recordings rotate in playing order, and with a `release` the sound of the hand leaving the string is mixed in. |
| `ghost_note` | `string` and `fret` name one string. With `pitch` alone, the string that plays the note on the lowest fret is chosen. Without either, you hear several strings scraped. In that case 1–64, 65–96 and 97–127 use different groups, and each group and each single string has 5 recordings. It plays at the original speed for up to 160ms, and `duration` can be left out. The bass demo preset keeps the name `ghost_note`. |
| `power_chord` | Strums the root, the perfect fifth and the octave in one motion. An E5 power chord, for example, is `pitch: "E2"` and sounds E2, B2 and E3. The root can be E2–C5. With `include_octave: false` only two strings are played and the root can go up to F5. |

- With `direction` `down` (the default) the strum starts from the lowest string, with `up` from the highest. `strum_ms`, the time from the first string to the last, is 0 to 80ms and must be shorter than `duration`. Left out, it gets faster the harder you play. The velocity drops by 5 with each string, and the hand leaves all strings at the same time.
- When you set a power chord by string and fret, use adjacent strings from the root toward the thinner ones. Frets are 0 to 20 on each string, and a string cannot be struck again during that time. `picking` supports `moves` and `vibrato_cents` when it is set by string and fret. During the moves, the release sample of the first string is skipped. `ghost_note` and `power_chord` do not support those two fields. None of the three is used together with `muted`.
- Raising `drive` runs the summed strings through the amp and speaker effect once. In a score without part effects, `drive` and `room` at 0 give the sound of the pickup alone. The example below alternates strong and soft on string 6, scrapes the muted strings, then moves on to A5 and G5 power chords.

```json
{
  "kind": "bgm", "length": 4, "bpm": 112, "room": 0.1,
  "events": [
    {"voice":"electric_guitar","articulation":"picking","string":6,"fret":0,"at":0,"duration":0.38,"velocity":108,"drive":0.56},
    {"voice":"electric_guitar","articulation":"picking","string":6,"fret":0,"at":0.5,"duration":0.18,"velocity":60,"drive":0.56},
    {"voice":"electric_guitar","articulation":"ghost_note","at":0.75,"velocity":66,"drive":0.56,"duration":0.18},
    {"voice":"electric_guitar","articulation":"power_chord","pitch":"A2","at":1,"duration":1.25,"velocity":114,"strum_ms":12,"drive":0.56},
    {"voice":"electric_guitar","articulation":"power_chord","pitch":"G2","at":2.5,"duration":1.2,"velocity":91,"direction":"up","include_octave":false,"drive":0.56}
  ]
}
```

The electric guitar pickup recordings (CC0) are from [Karoryfer Shinyguitar](https://github.com/sfzinstruments/karoryfer.shinyguitar/tree/57243cca85277dbcc120ce17c6178032f93c80f3). Single notes transpose the nearest of 16 reference notes. The correction is based on the pitch of the stable part, so the change right after the pick is kept. `picking_takes` in the render result can be checked against the [list of original files](../synthdive/banks/picking.json). FFmpeg and the original repository are needed only to rebuild the bank. Run `python3 tools/build_picking.py /path/to/karoryfer.shinyguitar`.

## Bends, palm muting and tremolo picking on electric guitar

```sh
python3 -m synthdive sfx bend -o output/bend.wav --score-out output/bend.json
python3 -m synthdive sfx palm_mute -o output/palm_mute.wav --score-out output/palm_mute.json
python3 -m synthdive sfx tremolo_picking -o output/tremolo_picking.wav --score-out output/tremolo_picking.json
python3 -m synthdive bgm overdrive --bars 4 -o output/overdrive.wav --score-out output/overdrive.json
```

Choose them with `articulation` of `electric_guitar`. You can play by note name or by string and fret. `moves` is used with plain string-and-fret events and with `picking` set by string and fret. An upward bend set by string and fret takes `vibrato_cents` (0 to 100). The first bend of the recording is kept as it is, and the value sets in cents how far the string is eased and returned to the target note. In a score without part effects, set `drive` and `room` to 0 to turn off the amp and the reverb. To turn off the amp and reverb of a guitar part chosen in a BGM preset, use `--fx dry`.

| articulation | Recordings | How it plays |
| --- | ---: | --- |
| `bend` | 55 | Up a semitone, a whole tone or a tone and a half, and releasing a prebend of a semitone or a whole tone. For long notes, only the vibration after the arrival is extended. |
| `palm_mute` | 61 | Alternates recordings of the bridge, neck and combined pickups. Also applies to `muted: true` on the existing electric guitar. |
| `tremolo_picking` | 18 | Keeps the irregular spacing and accents of the recorded picking, and repeats the middle of the performance for long notes. When the note ends, it decays within 24ms. |

```json
{
  "kind": "sfx", "length": 5, "room": 0.15,
  "events": [
    {"voice":"electric_guitar", "articulation":"palm_mute", "at":0, "duration":0.18, "pitch":"E2"},
    {"voice":"electric_guitar", "articulation":"bend", "at":0.35, "duration":1, "string":3, "fret":7, "bend_semitones":2, "vibrato_cents":45},
    {"voice":"electric_guitar", "articulation":"bend", "at":1.55, "duration":1, "string":3, "fret":7, "bend_semitones":-2},
    {"voice":"electric_guitar", "articulation":"tremolo_picking", "at":2.8, "duration":1.5, "pitch":"E4"}
  ]
}
```

`pitch` is the starting note as heard. String and fret are the position of the finger before the string is pulled. With `-2` on string 3, fret 7 (D4), for example, you first hear the E4 that was bent in advance, and it comes down to D4. Bending open strings is not supported.

With `bend_release_at` on an upward bend, the string keeps ringing and comes down to the original note. It is a time relative to the start of the note, in beats for BGM and in seconds for a sound effect. Set it after the initial bend of the recording has finished, and leave at least 65ms until the note ends. To come down with a new pick stroke, use a separate prebend event.

On an upward bend set by string and fret, you can adjust `vibrato_hz` (1–12 Hz, 5.65 by default) and `vibrato_delay_ms` (0–2000ms after the pick) along with `vibrato_cents`. Without a delay, the vibrato starts after about 275ms, depending on the transposition ratio of the recording.

With `pinch_partial` (an integer from 2 to 5) on a bend, the chosen harmonic stands out right after the pick and then returns to the plain sound of the string. The phase of the fundamental is tracked in the recording, so the harmonic moves along while the note is raised, shaken and released. The example below stresses the 3rd harmonic while A4 is bent to B4.

```json
{
  "kind": "sfx", "length": 2,
  "events": [
    {"voice":"electric_guitar", "articulation":"bend", "string":3, "fret":14,
     "duration":1.45, "velocity":105, "bend_semitones":2, "pinch_partial":3,
     "vibrato_cents":76, "vibrato_hz":6.4, "vibrato_delay_ms":176, "bend_release_at":0.96}
  ]
}
```

| bend_semitones | -2 | -1 | 1 | 2 (default) | 3 |
| --- | --- | --- | --- | --- | --- |
| Starting MIDI range | 59–82 | 42–84 | 41–83 | 57–82 | 66–81 |

Palm muting and tremolo picking support MIDI 40–84. The nearest performance is transposed, so the bend time and picking speed vary slightly with the pitch. `duration` sets the playing length. If it is too short, a bend can end before it arrives. The individual strokes of the tremolo are not quantized to the BPM.

The source is the Gibson SG Standard DI recordings of [EG-IPT v1](https://zenodo.org/records/15205644). Section 3.2 of [the authors' description of the articulations](https://nime.org/proceedings/2025/nime2025_14.pdf) was consulted. Include the [CC BY 4.0 credits](../synthdive/banks/CREDITS.txt) when you distribute the result. `electric_takes` in the render result holds keys of the [list of originals by articulation](../synthdive/banks/electric_techniques.json). To rebuild the bank, collect the original WAVs in the list in one folder and run `python3 tools/build_electric.py /path/to/takes`.

## Long slides and pinch harmonics

| Preset | Performance | Output |
| --- | --- | --- |
| `long_slide` | Electric guitar, string 1, frets 5→7, vibrato after the arrival | 10 s |
| `bass_slide` | Bass, string 4, frets 10→5 | 10 s |
| `pinch` | Pinch harmonic on electric guitar with distortion and vibrato | 10 s |
| `bass_pinch` | Pick attack and G4 harmonic on bass | 10 s |
| `afterglow` | Piano, bass, and slides and pinch harmonics on electric guitar | 82 BPM loop |

```sh
python3 -m synthdive sfx long_slide -o output/long_slide.wav --score-out output/long_slide.json
python3 -m synthdive sfx pinch -o output/pinch.wav --score-out output/pinch.json
python3 -m synthdive bgm afterglow --bars 4 -o output/afterglow.wav --score-out output/afterglow.json
```

```json
{
  "kind": "sfx", "length": 10, "room": 0.47, "reverb_seconds": 7.2,
  "events": [{
    "voice": "electric_guitar", "articulation": "pinch_harmonic",
    "pitch": "B5", "duration": 1.65, "release": 5.4, "velocity": 96
  }]
}
```

- `release` is the decay time after the hand leaves each sampled instrument, 0 to 12 seconds. If the same string is struck again, the release of the previous note lasts until that point. Harmonics sustain by extending the vibration after the pick in the recording.
- `room` is the overall amount of reverb, and `reverb_seconds` the time for the reverb to decay by about 60 dB, 0.2 to 12 seconds. Without a time, the existing short room is used. If you add reverb separately in the game engine, set `room` to 0. A sound effect is written up to `length`, and BGM adds the remaining ring to the start of the loop.
- `pitch` of `pinch_harmonic` sets **the harmonic you hear**. It is E5–A6 for the electric guitar and A3–C5 for the finger and pick bass. The two bass voices share the harmonic recordings. A nearby recording is transposed, and when a note has two recordings they alternate. It is not used together with `string`, `fret`, `moves` or `muted`.
- `vibrato_cents` on a plain string-and-fret event sets the widest vibrato on the last note reached. It is 0 to 100 cents, 0 by default. On the electric guitar, plain string-and-fret playing and `picking` set by string and fret also take `vibrato_hz` (1–12 Hz, 5.1 by default) and `vibrato_delay_ms` (0–2000ms, 150 by default). The delay counts from the start of the last note. Pinch harmonics keep the vibrato of the recording.
- On the plain electric guitar and bends played by string and fret, `pick_contact` (0–1, 0 by default) adds the contact of the pick and the sound of the hand leaving the string, before the amp. When the same string is struck again, the release and contact of the previous note are cut together. `picking` uses its own pick recordings, so it does not support this option.
- On the same articulations, `pickup_texture` (0–1, 0 by default) mixes in the harmonics and friction of a real performance from right after the pluck. The harmonics follow the pitch of the original string, while the muted neighboring strings and the scrape of the pick play at a constant speed even during a bend. If the note moves more than 8 semitones from one fretted note, only the friction and the neighboring strings are mixed. The recording plays only once and returns to the original tone within about 1.12 seconds. It is set separately from `pick_contact`.
- On the plain electric guitar and bends set by string and fret, `sustain_curve` shapes the pitch and level while a note is held. Give 2 to 64 points of `[time, pitch change (cents), level change (dB)]`. The first point is `[0, 0, 0]`, and the times must increase within `duration` from the start of the note, in beats for BGM and in seconds for a sound effect. The pitch range is ±100 cents and the level range −48 to +6 dB. The change is added smoothly on top of existing slides and vibrato and then passes through the amp. `[[0, 0, 0], [1, 6, -1], [2, -12, -15]]` over two beats, for example, raises the note slightly on the first beat, then lowers it and makes it quieter on the next.

The guitar uses 4 ranges of [a performance by davidkyoku](https://freesound.org/people/davidkyoku/sounds/133998/) (CC0), and the bass the [D](https://freesound.org/people/n_audioman/sounds/275364/) and [G](https://freesound.org/people/n_audioman/sounds/275365/) recordings by n_audioman (CC BY 4.0). Check the [credits](../synthdive/banks/CREDITS.txt) when you distribute the result. `harmonic_takes` in the render result can be checked against the [list of ranges](../synthdive/banks/harmonics.json). To rebuild the bank, prepare the Freesound HQ previews as `133998.mp3`, `275364.mp3` and `275365.mp3` and run `python3 tools/build_harmonics.py /path/to/takes`.

### Whammy bar and dive bombs

With `whammy` on an electric guitar single note (`picking`) or pinch harmonic (`pinch_harmonic`), you can lower and raise a note picked once. In the example below the harmonic sounds first, falls two octaves, rises slightly above the original note, and quivers briefly as the bar is let go.

```json
{
  "kind": "sfx", "length": 2,
  "events": [{
    "voice": "electric_guitar", "articulation": "pinch_harmonic",
    "pitch": "A5", "duration": 1.7, "release": 0.18, "velocity": 98,
    "whammy": [[0, 0], [0.17, 0], [0.44, -5], [0.8, -24], [0.91, -23],
               [1.29, 2], [1.43, -0.6], [1.5, 0.3], [1.59, 0]]
  }]
}
```

- Each point is `[time since the pick, semitones from the original note]`. The time is in seconds for a sound effect and in beats for BGM. Give 2 to 512 points that start with `[0, 0]` and increase in time within `duration`. The pitch range is −36 to +7 semitones.
- The height of the last point holds through the release. To return to the original note, set the last height to 0. A deep dive also adds the pitch wobble and fret noise of a string losing tension.
- When you layer the original note and a harmonic, match the start time and `whammy` of the two events. It cannot be combined with `moves` or `vibrato_cents` in one event. Draw vibrato made with the bar directly in the curve.

## Electric guitar and recorded transitions

```sh
python3 -m synthdive bgm electric --bars 4 -o output/electric.wav --score-out output/electric.json
```

`electric` plays the same arrangement as `legato` on the neck pickup of a Gibson SG Standard. With `voice` set to `electric_guitar`, an event can use a note name or string and fret. `drive` is for the electric guitar only. 0 is a clean DI and 1 is full saturation. The preset uses 0.43. The two guitars are independent of each other.

| Part | Plain single notes | Slides | Hammer-ons | Pull-offs |
| --- | --- | --- | --- | --- |
| electric_guitar | EG-IPT neck pickup, 25 notes | EG-IPT, 10 | EG-IPT, 13 | EG-IPT, 14 |
| acoustic_guitar | Nylon-string guitar | Mixes in electric guitar transitions | Mixes in electric guitar transitions | Mixes in electric guitar transitions |
| finger_bass / pick_bass | Yamaha RBX | Charvel, up and down | Rickenbacker 4001 played with fingers, 4 | Mixes in pull-offs from the low strings of the electric guitar, pitched down |

The performance closest to the given interval and direction is chosen, its speed and pitch are adjusted, and it is layered with the existing single notes to connect them. A long slide has the performance in its middle section. Not every string has its own recording of the same pitch. The initial decay of each string on the electric guitar follows the ratio of early to late level measured in the single notes of 720 local practice renders of Ample Guitar SC. The original renders are not included.

**Attribution when you distribute**. The new articulations and the electric guitar contain CC BY material. When you put such a WAV in a game, include the [credits](../synthdive/banks/CREDITS.txt) among the game's audio sources. `attributions` in the render result and the `.credits.txt` next to the WAV give the text only for the recordings actually used ([Licenses and credits of the sounds](#licenses-and-credits-of-the-sounds)). `credits` is the path of the file with all sources. `transition_takes` lists the chosen transitions, and `adaptations` the entries that mix in transitions of another instrument. The [list by source](../synthdive/banks/sources.json) shows the file names used.

- [EG-IPT v1](https://doi.org/10.5281/zenodo.15205644), Fiorini and 3 others, CC BY 4.0
- [Bass hammer-ons by Project16](https://freesound.org/people/Project16/packs/10120/), 4 CC BY 3.0 recordings published separately on Freesound
- Bass slides [up](https://freesound.org/people/CVLTIV8R/sounds/799403/) and [down](https://freesound.org/people/CVLTIV8R/sounds/799401/) by CVLTIV8R, CC0

To rebuild the bank, prepare the EG-IPT WAVs of the list of originals and the Freesound HQ MP3s (sound ID.mp3) in one folder and run `python3 tools/build_techniques.py /path/to/takes`. Normal rendering needs neither an internet connection nor FFmpeg.

## Left-hand technique on guitar and bass

`legato` is a 94 BPM preset in which guitars and bass play together. In bar 3 two guitar strings slide together, and from bar 5 the bass changes to the pick bass.

```sh
python3 -m synthdive bgm legato --bars 8 -o output/legato.wav --score-out output/legato.json
```

To pluck a string once and then move only the fingers, set `string`, `fret` and `moves` instead of `pitch`. The example below starts on string 2, fret 3, slides to fret 5, hammers fret 6, and returns to fret 5.

```json
{
  "kind": "sfx", "length": 2.3, "room": 0.08,
  "events": [{
    "voice": "acoustic_guitar", "string": 2, "fret": 3,
    "duration": 1.9, "velocity": 88,
    "moves": [
      {"at": 0.34, "technique": "slide", "fret": 5, "slide_ms": 105},
      {"at": 0.80, "technique": "hammer_on", "fret": 6, "strength": 0.9},
      {"at": 1.18, "technique": "pull_off", "fret": 5}
    ]
  }]
}
```

- In standard tuning, string 1 is the thinnest. The guitar is E4, B3, G3, D3, A2, E2 from string 1. `finger_bass` and `pick_bass` are G2, D2, A1, E1. Frets run from 0 (open string) to 20, and the upper limit of the instrument's range applies too.
- The `at` of the event counts from the start of the piece. The `at` of each move counts from the first pick stroke, in seconds (sfx) or beats (bgm). `duration` includes the moves. There can be up to 64 moves in time order, with at least 12ms before and after each. `strength` is the strength of the move, 0.1 to 1.5, 1 by default.
- `slide` moves up or down with both frets pressed. `slide_ms` is 15 to 1500ms, and depends on the distance when left out. `hammer_on` goes only to a higher fret, and `pull_off` only to a lower one, including the open string.
- `tap` on the electric guitar strikes a higher fret on the same string with the picking hand. It adds to a recorded hammer-on the knock of the fret, a short resonance between the two hands, and a pitch that starts slightly high and settles. `strength` sets the force, and to lift the finger, give the fret to return to with `pull_off`.
- To play other strings at the same time, split them into separate events. Two events on the same string cannot overlap, and the release of the first ends before the next strike. The two bass voices share the same strings. Existing `pitch` events do not occupy a string. A `muted` stroke cannot have moves.
- The [list of guitar waveforms in the MODX M Data List](https://data.yamaha.com/files/download/other_assets/9/2574209/MODX-M_data_list_En_B0.pdf#page=68) was consulted. The attack and the sustain of single notes are separated and connected with real transitions. No MODX waveforms are included.

### Two-hand tapping

The example below picks string 2, fret 10 only once. The left hand hammers fret 13, then the right hand taps frets 17 and 20 in turn. After each tap, a pull-off sounds the lower note again. While the left hand plays the last two notes, the right hand can prepare the next pick stroke.

```json
{
  "kind": "sfx", "length": 1.2,
  "events": [{
    "voice": "electric_guitar", "articulation": "picking",
    "string": 2, "fret": 10, "duration": 1, "release": 0.12, "velocity": 98,
    "moves": [
      {"at": 0.14, "technique": "hammer_on", "fret": 13},
      {"at": 0.26, "technique": "tap", "fret": 17, "strength": 1.1},
      {"at": 0.38, "technique": "pull_off", "fret": 10, "strength": 0.8},
      {"at": 0.47, "technique": "hammer_on", "fret": 13},
      {"at": 0.56, "technique": "tap", "fret": 20, "strength": 1.2},
      {"at": 0.67, "technique": "pull_off", "fret": 13},
      {"at": 0.75, "technique": "pull_off", "fret": 10}
    ]
  }]
}
```

## Strings, guitars, basses and drums

`trail` is a preset in which you can hear all four parts. In the first 8 bars, the finger bass and pizzicato of the first half change to pick bass and spiccato in the second. The `list` command also returns the ranges and the names of the drum hits as JSON.

| voice | Range | How it plays | Default release |
| --- | --- | --- | --- |
| strings | C2–E6 | Chooses the cello, viola or violin section by range and mixes soft and strong recordings over velocity 52–102. Long notes crossfade and repeat the middle of the bowed sound. | 0.58 s |
| pizzicato | C2–E6 | Strings plucked by hand. Two strengths, and two recordings alternate when a note repeats. | 0.34 s |
| spiccato | C2–E6 | Short notes with a bouncing bow. Strength and repetition work as in pizzicato. | 0.29 s |
| electric_guitar | E2–C6 | Gibson SG neck pickup | 0.28 s |
| acoustic_guitar | E2–C6 | Nylon-string classical guitar | 0.32 s |
| finger_bass | D1–C3 | Yamaha RBX electric bass, played with the fingers | 0.14 s |
| pick_bass | D1–C3 | The same instrument played with a pick | 0.12 s |

For guitars and basses, `velocity` sets the volume and brightness. `muted: true` uses palm mute recordings on the electric guitar, and makes the highs and the ring of the acoustic guitar and the basses decay quickly. The bass recordings are mono, and high notes transpose the nearest one. The existing `bass` is a synth bass.

`strum` turns 1 to 6 notes, written from the lowest string, into separate events. `up=True` strums from the highest string, and `spread` is the time between the first and last string. Times are in the units of the score.

```python
from synthdive import strum, render

events = strum(["D3", "A3", "D4", "F#4"], 0, 1.45, spread=.06)
events += strum(["A3", "D4", "F#4"], 1.5, .4, up=True, muted=True)
events += [
    {"voice": "strings", "pitch": "A4", "duration": 1.7, "velocity": 63},
    {"voice": "finger_bass", "pitch": "D2", "duration": 1.1},
    {"voice": "drums", "piece": "kick"},
    {"voice": "drums", "piece": "open_hat", "at": .5, "velocity": 58},
    {"voice": "drums", "piece": "closed_hat", "at": 1, "velocity": 67},
]
render(dict(kind="bgm", bpm=96, length=2, room=.13, events=events), "output/band.wav")
```

### Drum kit

`piece` of `voice: "drums"` chooses the instrument and how it is played. `velocity` is 1 to 127. Without `duration`, it plays for the length of the performance, and with it, up to that point. The unit is seconds in a sound effect and beats in BGM. `pitch`, `end_pitch`, `attack` and `release` are not accepted.

| piece | Articulation and recordings |
| --- | --- |
| `snare`, `cross_stick`, `rimshot` | Regular snare, cross stick, plain rimshot |
| `snare_ghost` | 8 soft hits. Strengths 1–63 and 64–127 each alternate four takes. |
| `open_rimshot`, `closed_rimshot` | A ringing rimshot and a short muted one on a Ludwig Black Beauty |
| `flam` | Two hits recorded in one go. By default there are four takes per strength. With `flam_ms`, the recorded spacing closest to it within 25–62ms comes first. |
| `snare_roll` | A steady roll recorded at three strengths. When `duration` is longer than the recording, only the continuous strokes in the middle are crossfaded and joined. |
| `roll_build` | A roll in which the player gets louder. Strengths 1–63 last about 5.6 seconds, 64–127 about 3.1 seconds. A shorter length cuts the end off. |
| `closed_hat`, `loose_hat`, `open_hat` | Stick hits on the closed, loosely open and fully open hi-hat |
| `pedal_hat`, `open_close_hat` | The sound of closing with the foot, and a hit on the open hi-hat followed by closing it |
| `kick`, `low_tom`, `high_tom`, `crash`, `ride` | Kick, two toms, crash and ride |

```sh
python3 -m synthdive sfx snare_ghost -o output/snare_ghost.wav
python3 -m synthdive sfx rimshot -o output/rimshot.wav
python3 -m synthdive sfx flam -o output/flam.wav
python3 -m synthdive sfx snare_roll -o output/snare_roll.wav
python3 -m synthdive sfx hi_hat -o output/hi_hat.wav
python3 -m synthdive bgm backbeat --bars 4 -o output/backbeat.wav --score-out output/backbeat.json
```

`backbeat` is a 106 BPM loop with new drums over the bass and guitar of `pocket`. The `at` of a `flam` is the position of the first hit. To hear the second hit, leave a playing time longer than the spacing.

```json
{
  "kind": "bgm", "bpm": 106, "length": 4,
  "events": [
    {"voice":"drums", "piece":"open_hat", "at":0, "velocity":81},
    {"voice":"drums", "piece":"pedal_hat", "at":0.5, "velocity":75},
    {"voice":"drums", "piece":"snare_ghost", "at":0.75, "velocity":52},
    {"voice":"drums", "piece":"flam", "at":1, "velocity":96, "flam_ms":35},
    {"voice":"drums", "piece":"snare_roll", "at":2, "duration":1.5, "velocity":80},
    {"voice":"drums", "piece":"open_rimshot", "at":3.5, "velocity":102}
  ]
}
```

Following the Alternate Group method on [page 141 of the MODX reference manual](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=141), the next hi-hat hit cuts the previous ring. This applies across the loop boundary too. To choose the closing point yourself, place a `pedal_hat` after the `open_hat`. The kick is a concert bass drum lowered in pitch and damped, and the crash and ride are stick hits on different suspended cymbals.

The 26 added drum recordings are CC0. They are the [ghost notes](https://freesound.org/people/pjcohen/sounds/46567/) and rimshots by pjcohen, the [brass snare by CVLTIV8R](https://freesound.org/people/CVLTIV8R/packs/43639/), and soft snare hits, rolls and hi-hats from VCSL. `drum_takes` in the render result holds keys of the [list of recorded ranges](../synthdive/banks/drum_techniques.json) used by the added articulations. Frame positions are at 32 kHz. To rebuild the bank, prepare the Freesound HQ MP3s from the [original sources](../synthdive/banks/CREDITS.txt) as sound ID.mp3 and run `python3 tools/build_drum_techniques.py /path/to/VCSL /path/to/previews`.

### Original recordings of these instruments, and rebuilding them

The existing strings, nylon guitar, bass single notes and drums were selected from the following CC0 libraries. No built-in MODX sounds were used.

- Cello, Viola and Violin Section under Strings in [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)
- samples in [FreePats Spanish Classical Guitar](https://github.com/freepats/spanish-classical-guitar/tree/6f4eb1b092acc88f5448cea1a0001bd07b971af8)
- samples/finger and samples/pick in [FreePats Electric Bass YR](https://github.com/freepats/electric-bass-YR/tree/8dcb7ea9116f417273ef8c030d15e7b3aa654301)
- Bass Drum 1, Snare Drum Modern 3, Tom 1 and 2, Hi-Hat Cymbal, and Suspended Cymbal 1 and 2 in [VCSL](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409)

To rebuild the bundled banks, install FFmpeg and give the folders of the originals as below.

```sh
python3 tools/build_band.py /path/to/VCSL /path/to/VSCO-2-CE /path/to/spanish-classical-guitar/samples /path/to/electric-bass-YR/samples
```

## Brass, woodwinds and timpani

These are recordings of real single notes for orchestral writing. Set `voice` in the score to a name below, and write the pitch as it is heard (concert pitch for transposing instruments too).

| voice | Range | How it plays | Default release |
| --- | --- | --- | --- |
| horn | A#1–G5 | Sustained notes of an F horn | 0.22 s |
| trumpet | E3–D6 | Sustained notes of a trumpet | 0.18 s |
| trombone | A#1–A#4 | Sustained notes of a tenor trombone | 0.2 s |
| tuba | E1–D4 | Sustained notes of a tuba | 0.22 s |
| flute | B3–C7 | Sustained notes of a flute with vibrato | 0.2 s |
| oboe | A#3–G6 | Sustained notes of an oboe with vibrato | 0.18 s |
| clarinet | D3–G6 | Sustained notes of a clarinet | 0.2 s |
| bassoon | A#1–D#5 | Sustained notes of a bassoon | 0.2 s |
| timpani | D2–A3 | Hits on 5 timpani. Two recordings alternate when a note repeats. | 1.6 s |

- Like the strings, the plain wind sustains mix soft and strong recordings over velocity 52–102. Notes recorded at only one strength (all of the flute, horn D5 and F5, trombone A#1 and C#2, tuba F1 and D4, and the original bassoon D#5) lose highs as the velocity drops. Notes longer than the recording crossfade and repeat its middle.
- The horn has no recording between C4 and D5, so notes in between are transposed by up to 7 semitones.
- When a wind note ends (after its `duration`), the real ending of the same recording, from the moment the player stops the breath, joins over 0.04 seconds. Its level is matched to the volume at that moment. Most fall by 20 dB within 0.1 to 0.3 seconds and last 0.7 seconds at most. If `release` is shorter than that, the ending is reduced to reach 0 at the end of `release`. To hear the reverb of the hall as well, set `release` to 0.4 seconds or more. Four recordings whose endings cannot be used (clarinet D3 soft, F3 strong and D6 strong, tuba A#3 soft) end by fading the sustain, as before.
- The endings are also added to `legato` and `vibrato` of the [wind articulations](#wind-articulations). They do not appear between notes joined by legato, only on the last note of a line (before a rest). The articulation recordings use the ending of the nearest original, matched in pitch. `staccato` uses the end of its own recording, and with `flutter_tonguing` the ending is added only to the sustain that is mixed in.
- The timpani use strong recordings from velocity 84, and the lowest drum has only one strength. The actual pitch of each drum was tuned to the nearest equal-tempered note (F2, B2, D3, E3, G3) before saving. For a plain hit, `duration` is the time until the ring starts to be reduced. The [detailed timpani articulations](#timpani-concert-bass-drum-and-orchestral-cymbals) offer real performances such as rolls and crescendos.

The originals are Brass/F Horn/sus, Brass/Trumpet/sus, Brass/Tenor Trombone/sus, Brass/Tuba/sus, Woodwinds/Flute/susvib, Woodwinds/Oboe/Vib, Woodwinds/Clarinet/susLong, Woodwinds/Bassoon/sus and Percussion/Timpani of [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) ([CC0](https://creativecommons.org/publicdomain/zero/1.0/)). The file names used are in `synthdive/banks/sources.json`. To rebuild the banks, install FFmpeg and run the following.

```sh
python3 tools/build_orchestra.py /path/to/VSCO-2-CE
python3 tools/build_orchestra.py /path/to/VSCO-2-CE endings
```

The second command leaves the wind banks already made alone and rebuilds only the bank of endings (`wind_endings.npz`, 139 endings).

## Piano, harp and marimba

`nocturne` and `grove` play the same 8-bar melody with two sets of instruments. The electronic sounds of the existing `drift` and `pursuit` were kept. Set `voice` in the score to one of the instruments below, and both sound effects and BGM use recordings of real single notes in stereo.

| voice | Supported range | Recordings by key strength | Default release |
| --- | --- | --- | --- |
| piano | A0–G7 | 1–57, 58–97, 98–127 | 0.42 s |
| harp | A1–C#7 | 1–82, 83–127 | 0.85 s |
| marimba | F2–C7 | 1–57, 58–97, 98–127. The two highest samples use the same recording for soft and medium. | 0.48 s |

- `velocity` is an integer from 1 to 127, 80 by default. It chooses the recording and sets the relative volume. `gain` changes only the volume of the chosen voice. If you render a single note alone, the peak normalization of the whole file reduces the difference in volume.
- `duration` is the time the key is held. `release` is the decay after the hand leaves it, 0 to 12 seconds. The piano adds separate damper recordings for original keys up to C6. When the actual recording ends, the sound stops. The originals run up to 6 seconds for the piano without pedal, 5 for the harp and 3 for the marimba, and the length changes with transposition.
- `room` is the amount of reverb for the whole project, 0 to 1, 0 by default. BGM carries the release and the reverb on into the next loop. A sound effect is cut at the end of the project, so leave some room in length.
- Sampled instruments do not support `end_pitch`. The default attack is 0.0004 seconds. Do not set `velocity` or `release` on the basic synths. The synthesized vocals support both fields.

The following sound effect, for example, places a marimba over a soft harp.

```json
{
  "kind": "sfx", "length": 1.8, "room": 0.15,
  "events": [
    {"voice": "harp", "pitch": "D4", "duration": 0.7, "velocity": 66},
    {"voice": "marimba", "at": 0.12, "pitch": "A4", "duration": 0.38, "velocity": 88}
  ]
}
```

### Sources and rebuilding

The [description of the CFX Concert design in the Yamaha MODX](https://yamahasynth.com/learn/modx-series-synthesizers/performance-basics-i-mastering-modx/) was consulted for layers by range and strength and for the sound of releasing a key. No MODX sounds or program data are included.

The real single notes are from [VCSL](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409) by Versilian Studios ([CC0](https://creativecommons.org/publicdomain/zero/1.0/)). Recordings of the Grand Piano, NoSus and Rel of the Steinway B, the Concert Harp and the Marimba were selected, cleaned of low noise and leading silence, and adjusted in volume. The banks store 32 kHz, 16-bit stereo PCM in NumPy's compressed format. Normal rendering uses the bundled banks as they are. Only to process the originals again, prepare FFmpeg and the four folders above and run `python3 tools/build_banks.py /path/to/VCSL`.

## Everyday recordings (foley)

44 recordings of real surroundings, such as doors, switches, keys, wind and insects, are used with `voice: "foley"`. Instead of playing a recording as it is, you cut out a part, change its speed and tone and stack several layers to make a new effect. They can be mixed with synth and instrument events in one score.

| Field | Meaning |
| --- | --- |
| clip | Name of a recording in the table below. Required. |
| start | Where in the recording to start playing, in seconds. 0 by default. `foley.<clip>.hits` in `python3 -m synthdive list` lists the times of the hits, so starting about 0.004 seconds before one picks out just that hit. |
| duration | Left out, the recording plays to its end. An ambient clip longer than its recording is joined with crossfades and repeats. A one-shot stops when the recording ends. |
| rate | Playback speed, 0.25 to 4. Higher sounds like a small, light object, lower like a big, heavy one. |
| lowpass, highpass | Cutoff frequency, 20 to 20000 Hz. Use them to keep only the sharp contact of a recording, or only the low resonance of its body. |
| lowpass_end, highpass_end | When set, the cutoff slides to this value from the start to the end of the event. |
| resonance | 0 to 1. Boosts the area around the lowpass cutoff by up to 24 dB for a whistling ring. |
| swell, swell_depth, swell_cutoff | swell is the rate of the wave (0.02 to 20 Hz). It starts where the sound is quietest, then rolls in and out. swell_depth (0 to 1, 0.5 by default) is how far the volume drops, and swell_cutoff (0 to 4 octaves) how far the cutoff rises and falls with the wave. |
| decay | Exponential decay time in seconds. At 0.005 to 0.02 only the head of a long sound remains and it becomes a click. |
| reverse | true plays the range backward. |
| attack, release, gain, pan, at | The same as for other voices. release is 0.02 seconds by default. pitch and velocity are not used. |

The `click` preset layers the first contact of a mouse click (highs), the body of a light switch (mids) and a tap on wood (lows) within 2 ms. Change the layers in the saved score to make buttons of other materials.

```sh
python3 -m synthdive sfx click --seed 3 -o output/click.wav --score-out output/click.json
python3 -m synthdive render - -o output/heavy_button.wav <<'JSON'
{
  "kind": "sfx", "length": 0.2,
  "events": [
    {"voice": "foley", "clip": "key_press", "duration": 0.04, "highpass": 1500, "decay": 0.008},
    {"voice": "foley", "clip": "door_latch", "start": 0.2, "duration": 0.12, "rate": 1.6, "decay": 0.03, "gain": 0.6},
    {"voice": "foley", "clip": "drawer", "duration": 0.15, "rate": 0.7, "lowpass": 400, "decay": 0.04, "gain": 0.5},
    {"voice": "sine", "pitch": 140, "end_pitch": 70, "duration": 0.08, "gain": 0.25}
  ]
}
JSON
```

| clip | Category | Content | Length (s) | Matching MODX waveform | Original (Freesound, CC0) |
| --- | --- | --- | --- | --- | --- |
| drip | Nature | Water drop | 1.226 |  | [diogorusso](https://freesound.org/people/diogorusso/sounds/612596/) |
| pebble | Nature | Pebbles colliding | 0.309 |  | [kevinklang](https://freesound.org/people/kevinklang/sounds/843547/) |
| wind | Nature | Wind (loops) | 6.315 |  | [paf60](https://freesound.org/people/paf60/sounds/767148/) |
| leaves | Nature | Wind in leaves (loops) | 8.0 |  | [Nox_Sound](https://freesound.org/people/Nox_Sound/sounds/546759/) |
| rain | Nature | Rain at a window (loops) | 4.992 | RainLoop | [RadioWaffle](https://freesound.org/people/RadioWaffle/sounds/877437/) |
| crickets | Nature | Crickets at night (loops) | 8.0 |  | [cyberthilop](https://freesound.org/people/cyberthilop/sounds/561326/) |
| cicada | Nature | Cicadas (loops) | 8.0 |  | [LinaManjarrez](https://freesound.org/people/LinaManjarrez/sounds/562838/) |
| birds | Nature | Birds (loops) | 7.051 | Bird | [Gerent](https://freesound.org/people/Gerent/sounds/558730/) |
| stream | Nature | Stream (loops) | 8.0 | Stream | [dankri2](https://freesound.org/people/dankri2/sounds/394304/) |
| fire | Nature | Campfire (loops) | 8.0 |  | [chloeg830](https://freesound.org/people/chloeg830/sounds/565304/) |
| seashore | Nature | Waves (loops) | 8.0 | Seashore | [jake.lee](https://freesound.org/people/jake.lee/sounds/587127/) |
| thunder | Nature | Thunder | 6.0 | Thunder | [roboroo](https://freesound.org/people/roboroo/sounds/436794/) |
| swarm | Nature | Swarm of bees (loops) | 6.247 | Swarm | [Frederik_Sunne](https://freesound.org/people/Frederik_Sunne/sounds/421726/) |
| heartbeat | Nature | Heartbeat | 5.13 | Heart Beat | [unfa](https://freesound.org/people/unfa/sounds/860298/) |
| rainmaker | Nature | Rainstick | 6.0 | Rainmaker | [Guitarrantul](https://freesound.org/people/Guitarrantul/sounds/687094/) |
| shower | Ambient | Running shower (loops) | 8.0 | Shower | [vmgraw](https://freesound.org/people/vmgraw/sounds/235624/) |
| applause | Ambient | Applause (loops) | 7.424 | Applause | [Kubuzz](https://freesound.org/people/Kubuzz/sounds/334941/) |
| door_latch | Moving | Door closing and latch | 0.799 |  | [chewiesmissus](https://freesound.org/people/chewiesmissus/sounds/213404/) |
| door_open | Moving | Door opening and closing | 2.895 |  | [Barnface](https://freesound.org/people/Barnface/sounds/333249/) |
| door_creak | Moving | Door creak | 2.233 | Door Squeak | [o_ciz](https://freesound.org/people/o_ciz/sounds/475485/) |
| door_knock | Moving | Knock on a door | 0.588 |  | [Flem0527](https://freesound.org/people/Flem0527/sounds/629987/) |
| keys | Moving | Bunch of keys | 2.055 |  | [timgormly](https://freesound.org/people/timgormly/sounds/145383/) |
| drawer | Moving | Closing a drawer | 1.094 |  | [RutgerMuller](https://freesound.org/people/RutgerMuller/sounds/50735/) |
| glass | Moving | Glasses clinking | 0.281 | Glass | [BogumilaMerc](https://freesound.org/people/BogumilaMerc/sounds/835833/) |
| pen | Moving | Ballpoint pen click | 3.0 |  | [Caitlin_100](https://freesound.org/people/Caitlin_100/sounds/365512/) |
| paper | Moving | Paper rustle | 3.0 |  | [keweldog](https://freesound.org/people/keweldog/sounds/181774/) |
| footstep | Moving | Footstep on a wooden floor | 0.409 |  | [SoundsAreGr8](https://freesound.org/people/SoundsAreGr8/sounds/340983/) |
| wood_creak | Moving | Floorboard creak | 0.754 |  | [Rudmer_Rotteveel](https://freesound.org/people/Rudmer_Rotteveel/sounds/502505/) |
| match | Moving | Striking a match | 1.394 |  | [scalywhale](https://freesound.org/people/scalywhale/sounds/423811/) |
| zipper | Moving | Zipper | 0.45 |  | [florian_reinke](https://freesound.org/people/florian_reinke/sounds/63519/) |
| coin | Moving | Coin dropping | 1.21 |  | [Flem0527](https://freesound.org/people/Flem0527/sounds/630018/) |
| wood_tap | Moving | Tap on wood | 0.376 |  | [AidanSounds](https://freesound.org/people/AidanSounds/sounds/704935/) |
| bottle_cap | Moving | Bottle cap | 1.75 |  | [Crovic](https://freesound.org/people/Crovic/sounds/661724/) |
| helicopter | Moving | Helicopter passing | 6.0 | Helicopter | [Wonko_7](https://freesound.org/people/Wonko_7/sounds/723158/) |
| police | Moving | Police siren (loops) | 8.0 | Police | [TitanKaempfer](https://freesound.org/people/TitanKaempfer/sounds/746302/) |
| gunshot | Moving | Pistol shot | 0.62 | Gunshot | [morganpurkis](https://freesound.org/people/morganpurkis/sounds/371440/) |
| bomb | Moving | Explosion | 3.565 | Bomb | [V-ktor](https://freesound.org/people/V-ktor/sounds/482993/) |
| tape_rewind | Moving | Tape rewinding | 2.176 | Tape Rewind | [Hajisounds](https://freesound.org/people/Hajisounds/sounds/679970/) |
| switch_on | Electronic | Light switch on | 0.171 |  | [tbrook](https://freesound.org/people/tbrook/sounds/348225/) |
| switch_off | Electronic | Light switch off | 0.147 |  | [ChrisTutorials](https://freesound.org/people/ChrisTutorials/sounds/440499/) |
| mouse | Electronic | Mouse click | 0.436 |  | [pbimal](https://freesound.org/people/pbimal/sounds/534104/) |
| key_press | Electronic | Keyboard key | 0.411 |  | [esperri](https://freesound.org/people/esperri/sounds/119134/) |
| phone_ring | Electronic | Old telephone bell | 6.0 | TelRing | [robotjay](https://freesound.org/people/robotjay/sounds/275163/) |
| phone_tone | Electronic | Telephone tone | 4.038 | Telephone | [Anonio82](https://freesound.org/people/Anonio82/sounds/770125/) |

The categories follow the subcategories of Sound FX in the Yamaha MODX (Nature, Ambient, Moving, Electronic, Sci-Fi), and `category` in the output of `list` shows them too. Sci-Fi belongs to synth voices and not to recordings, so it was left empty. All 19 real recordings among the S.EFX waveforms of the MODX Data List have a matching clip. Clips marked "(loops)" are ambient sounds that join up when you give them a long duration. You can also use the synthesized materials `white_noise` and `pink_noise` (8 seconds each, loopable) as clip.

### Making wind and waves from noise

The Yamaha MODX carries only about twenty recordings of real surroundings (S.EFX waveforms in the [Data List](https://usa.yamaha.com/files/download/other_assets/2/1192592/modx_en_dl_d0.pdf): Seashore, Stream, RainLoop, Thunder, Bird, Door Squeak and others). The rest are made by moving White Noise and Pink Noise waveforms with filters and slow envelopes. In the same way, `gust` puts a real recording of leaves over pink noise whose resonant lowpass filter rides a single wave, and `surf` lays a stream recording under two layers, the body of the wave (pink noise) and the foam (white noise). No MODX sounds or program data are included.

```json
{
  "kind": "sfx", "length": 6,
  "events": [
    {"voice": "foley", "clip": "pink_noise", "duration": 5.5, "lowpass": 420, "highpass": 110,
     "resonance": 0.55, "swell": 0.2, "swell_depth": 0.9, "swell_cutoff": 2.2, "attack": 0.5, "release": 0.5},
    {"voice": "foley", "clip": "door_creak", "at": 2, "rate": 0.8, "gain": 0.5, "lowpass": 6000, "lowpass_end": 1200}
  ]
}
```

### Sources of the everyday recordings, and rebuilding them

All the recordings were published on [Freesound](https://freesound.org) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The original title, uploader and address of each are in `synthdive/banks/foley.json`. The bank converts the high-quality Ogg previews on Freesound to 32 kHz, 16-bit mono, trims the silence at both ends and matches the peaks. The lossless originals need a Freesound login and were not used. To rebuild the bank, prepare FFmpeg and run `python3 tools/build_foley.py`. It checks the CC0 notice on each page before downloading, and stops if the notice of any recording has changed.

## Part presets

Write `part` instead of `voice` on an event and one note is played by several voices at once. A part is a list of layers, and each layer has a voice, a range, a strength range, an octave, a volume and a left-right position. Before rendering, each event unfolds into as many plain events as there are matching layers, so the result is the same as a score layered by hand.

```json
{
  "kind": "bgm", "bpm": 120, "length": 8, "room": 0.3,
  "parts": {
    "lead": {"layers": [
      {"voice": "strings", "pan": -0.26, "release": 0.3},
      {"voice": "flute", "octave": 1, "gain": 0.7, "note_limit": ["C4", "C6"]},
      {"voice": "spiccato", "gain": 0.5, "velocity_limit": [100, 127]}
    ]}
  },
  "events": [
    {"at": 0, "duration": 2, "part": "lead", "pitch": "D5", "velocity": 90, "gain": 0.66},
    {"at": 2, "duration": 2, "part": "tutti_melody", "pitch": "F5", "velocity": 104, "gain": 0.66}
  ]
}
```

| Layer field | Meaning |
| --- | --- |
| voice | Required. For the drum kit, write `piece` too. |
| note_limit | `[low note, high note]`. The layer plays only when the note written in the event is within it. Ranges that do not overlap make a keyboard split. |
| velocity_limit | `[1–127, 1–127]`. The layer plays only when the velocity of the event is within it. |
| octave, transpose | Plays moved by -3 to 3 octaves and -11 to 11 semitones. |
| gain, pan | Multiplies the event's gain and adds to its pan. |
| velocity_offset | Adds to the event's velocity. The result is limited to 1–127. |
| release, attack, articulation, line, muted, drive, piece, direction, strum_ms, include_octave | Defaults for when the event does not set the same field. |

- A layer does not play outside the actual range of its instrument. A flute doubling an octave above drops out beyond the flute's highest note, and only the other layers remain. A note that no layer plays is an error.
- The other fields of the event are passed to every layer as they are. Basic synth layers, except for the synthesized vocals, do not receive velocity or release, and drum layers do not receive pitch, attack or release.
- If a name defined in `parts` matches a built-in part, the definition in the score is used. The limit of 4096 events applies to the count after unfolding.
- `events[n]` in an error message is the order in the score before unfolding.

### Part effects

With `effects` on a part, the effects apply only to the sum of all the layers of that part. Other parts and events written with `voice` stay as they are. To apply effects to a single voice, make a part with one layer. A built-in part can have `effects` alone, without `layers`.

```json
{
  "kind": "bgm", "bpm": 100, "length": 8, "room": 0.3, "reverb_seconds": 2.4,
  "parts": {
    "far_horn": {"layers": [{"voice": "horn"}], "effects": {"reverb_send": 2, "lowpass": 5000}},
    "violins_flute": {"effects": {"chorus": 0.4, "delay": 1.5, "delay_feedback": 0.3, "delay_mix": 0.2}}
  },
  "events": [
    {"at": 0, "duration": 4, "part": "far_horn", "pitch": "D4", "velocity": 70},
    {"at": 4, "duration": 2, "part": "violins_flute", "pitch": "A5", "velocity": 90}
  ]
}
```

| effects field | Meaning |
| --- | --- |
| reverb_send | Multiplier for how much of this part is sent to the project's `room` reverb. 0 to 4, 1 by default. At 0 it sounds dry and close, and higher values sound farther away. It has no effect when `room` is 0. |
| lowpass, highpass | Cutoff frequency, 20 to 20000 Hz. Cuts by 12 dB per octave, with 3 dB of reduction at the cutoff. |
| chorus | 0 to 1. Widens the sound by mixing in one copy on each side, 12 to 20 ms late. At 1 the copies are as loud as the original. |
| delay | Spacing of the echoes, in beats for bgm and in seconds for sfx, 0.01 to 600. |
| delay_mix | Level of the first echo. 0 to 1, 0.3 by default. |
| delay_feedback | How much of each echo is kept in the next. 0 to 0.9. At the default of 0 there is one echo. |

- The order of processing is filters, [pedal chain](#electric-guitar-pedals-and-legato), the plain chorus, echoes, then the shared reverb.
- In BGM, the tails of echoes and filters carry on into the start of the next loop. A sound effect is cut at the end of the project, so add time for the echoes to `length`.
- Each part with effects uses one more buffer as long as the project. In a 60-second project that is about 46 MB per part.

### Electric guitar pedals and legato

At any length, the electric guitar in BGM sums the strings of each part and runs them through the amp and speaker cabinet of the [Pick Band studio](../examples/guitar/studio.py). In pieces that separate rhythm and lead, the amps of the two parts work independently. You can compare them with the earlier tone on the [comparison page](../examples/song_form/README.en.md). These defaults are not added to existing JSON scores, to articulation sound effects or to external DI recordings.

| Default tone | Used by | Order of effects |
| --- | --- | --- |
| `studio_lead` | `electric` and the leads of `pick_solo` and `overdrive` | overdrive → amp → ping-pong delay → plate |
| `studio_rhythm` | The rhythm guitars of `pick_solo` and `overdrive`, and `pick_riff` and `pick_band` | overdrive → amp → short room |
| `jpop_clean` | The offbeat guitar of `jpop` | low-gain amp → chorus → short room |
| `britpop_lead` | The lead of `britpop` | overdrive → amp → 113ms delay → plate |
| `britpop_rhythm` | The rhythm guitar of `britpop` | amp → slow chorus → room |
| `jrock_solo` | The lead of `jrock` | studio amp → 22ms delay → dotted-eighth ping-pong delay → plate |
| `jrock_stack` | The rhythm guitar of `jrock` | overdrive → closed-back 4×12 → short room |
| `britrock_lead` | The lead of `britrock` | studio amp → 22ms delay → dotted-eighth ping-pong delay → plate |
| `britrock_rhythm` | The rhythm guitar of `britrock` | overdrive → 2×12 → short room |
| `studio_clean` | The lead of `afterglow` | low-gain amp → chorus → plate |
| `studio_blues` | `blues` | amp → 96ms delay → room |
| `studio_funk` | `pocket`, `backbeat` | low-gain amp → short room |

In `britrock` and `jrock`, the strings and frets of the lead guitar are specified from the short phrases to the full song. In [comparing the new songs with the earlier ones](../examples/song_form/README.en.md#band), switch between the full band and the lead line. E–F♯–E in bar 34 of the Britrock song is joined by a single bend and release. In bar 17 of the J-rock song, the lead slides from fret 2 to fret 5 on the first string and hammers fret 7. In bar 20 it plays a whole-tone bend and then a pull-off. `jrock_lead` and `jrock_rhythm` of the earlier J-rock song can still be selected. The sources of the recordings are written to the `.credits.txt` next to the WAV.

The [guide to adjusting rock guitar](composition/rock-guitar.en.md) shows how to check picking, bends and the texture of long high notes separately, with an example that changes only the tone of the same performance.

Use `--fx` several times to connect effects in the order written. They apply to the clean guitar in `jpop`, the lead in `pick_solo`, the left and right rhythm guitars in `pick_band`, and the electric guitar in `pick_riff` and the guitar sound effects. They work on a WAV loaded with `sample` too.

```sh
python3 -m synthdive bgm pick_solo -o output/lead.wav --score-out output/lead.json
python3 -m synthdive bgm pick_solo --fx-part guitars --fx phase_crunch -o output/rhythm.wav
python3 -m synthdive bgm pick_riff --fx wah --fx overdrive --fx amp --fx delay -o output/funk.wav
python3 -m synthdive sfx bend --fx rotary_clean --tail 3 -o output/rotor.wav
python3 -m synthdive sample di.wav --fx surf_tremolo --tail 3 -o output/surf.wav
python3 -m synthdive render output/lead.json -o output/edited.wav
```

- `amp` works in the order of input EQ, two stages of saturation at 3× oversampling, and cabinet EQ. The default `cabinet` is `studio`. `closed_4x12`, used in the J-rock song, models with EQ a closed-back cabinet that keeps the low resonance and takes out some low mids. `vintage_2x12` of the Britrock song lowers the area around 910 Hz so that the mids of the riff stick out less. `gain` is 0.1 to 60 (23 by default) and `level_db` −36 to 6 dB (−14 by default).
- `--fx` replaces the existing `drive` and `effects` of the part and turns off its send to the shared room. Use `--fx dry` on its own. Without the flag, the preset's original settings apply. `--tail` on `sfx` and `sample` adds time for the echoes to ring, in seconds. The total length is at most 120 seconds.
- The combination presets are `singing_lead` (overdrive, ping-pong delay, plate), `phase_crunch` (phaser, overdrive, room), `touch_funk` (touch wah, overdrive, short delay), `rotary_clean` (light drive, fast rotary, hall) and `surf_tremolo` (drive, tremolo, plate). Their settings are in `guitar_fx` of `python3 -m synthdive list`.
- To edit them yourself, put up to 12 effects in order in `parts.<part name>.effects.chain` of the score. `bypass: true` or `mix: 0` on any effect turns that stage off. `mix` is a linear blend from 0, the dry sound, to 1, the effect. The defaults are 0.5 for the phaser, 0.4 for the chorus, 0.25 for the delay, 0.2 for the reverb and 1 for the rest.
- The first phrase of the score below is picked only once. On string 2 it connects frets 12→15→12 with a hammer-on and a pull-off, slides to fret 17 and adds vibrato. The bend that follows is not struck again by the right hand. The string is let down to return to the original note.

```json
{
  "kind": "bgm", "length": 8, "bpm": 112,
  "parts": {
    "lead": {
      "layers": [{"voice":"electric_guitar", "release":0.08}],
      "effects": {"chain":[
        {"type":"wah", "mode":"pedal", "position":[[0,0.2],[1.5,0.9],[3,0.4],[5.5,1],[8,0.2]]},
        {"type":"overdrive", "drive":0.66, "tone":0.6},
        {"type":"phaser", "period":8, "mix":0.28},
        {"type":"delay", "time":0.75, "mode":"ping_pong", "feedback":0.32, "mix":0.19},
        {"type":"reverb", "style":"plate", "decay":1.9, "mix":0.14}
      ]}
    }
  },
  "events":[
    {"part":"lead", "at":0, "duration":3.54, "articulation":"picking", "string":2, "fret":12,
     "velocity":101, "vibrato_cents":32, "moves":[
       {"technique":"hammer_on", "at":0.45, "fret":15},
       {"technique":"pull_off", "at":0.77, "fret":12},
       {"technique":"slide", "at":1.12, "fret":17, "slide_ms":125}
     ]},
    {"part":"lead", "at":3.52, "duration":2.82, "articulation":"bend", "string":1, "fret":15,
     "velocity":108, "bend_semitones":2, "vibrato_cents":48, "bend_release_at":1.8}
  ]
}
```

| `type` | Controls and default behavior |
|---|---|
| `overdrive` | Asymmetric saturation and a speaker filter. `drive` 0–1, `tone` 0–1, `level_db` −24 to 12 dB. |
| `phaser` | 4-stage all-pass filter. `center_hz` 160–1600 Hz, `feedback` −0.85 to 0.85. 0.48 Hz by default. |
| `rotary` | Turns the bass drum and the treble horn in opposite directions at different speeds. `speed` is `slow` or `fast`, and `width` and `depth` are 0–1. |
| `wah` | `mode` is `touch`, which follows the picking strength (default, `sensitivity` 0.1–30), `auto`, which moves periodically (1.6 Hz by default), or `pedal`. The pedal takes `position` as a value from 0 to 1 or as a time-ordered array of `[time, position]`. `direction` is `up` or `down`, `q` 0.5–12, `low_hz` 100–2000 and `high_hz` 400–6000. |
| `tremolo` | Changes the volume without repeating the pick stroke. `wave` is `sine`, `triangle` or `square`, 4.5 Hz by default. |
| `chorus` | Mixes in a signal with a changing delay on each side. 0.75 Hz by default. |
| `delay` | `time` 0.01–600 (0.75 by default) or `ms` 1–4000. `feedback` is 0–0.9. `mode` is `stereo`, which keeps both channels, or `ping_pong`, which sums to mono and sounds alternately from the left. |
| `reverb` | A stereo reverb independent of the shared `room`. `style` is `plate`, `room` or `hall`. `decay` 0.2–12 seconds, `predelay_ms` 0–250ms, `tone` 0–1. |

`phaser`, `tremolo` and `chorus` support the modulation depth `depth` and the left-right phase difference `spread` (0–1). The speed of these three and of the auto wah is set with `rate_hz` (0.05–16 Hz) or with the length of one cycle, `period` (0.05–64). `period`, the delay's `time` and the pedal times are in beats in BGM and in seconds in a sound effect. In a loop, the modulation is fitted to a whole number of cycles. Pedal automation is smooth when its first and last positions are the same.

[Per-part routing in the Yamaha MODX Reference Manual](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=76) and its [examples of rotary speed and wah pedal control](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=101) were consulted. The processing is our own implementation in NumPy and includes no sounds, preset data or DSP code from the MODX.

### Built-in parts

The built-in parts are listed in `parts` of `python3 -m synthdive list` with their category, the range you write (`range`), the range where all layers sound together (`full`) and the range of each layer. The note you write is the top voice. The volume ratios were taken from stem measurements of the example pieces and were not matched by ear. [ikusa.py](../ikusa.py) uses built-in parts together with parts defined in the score.

| part | Category | Written range | Range where all layers play | Layers |
| --- | --- | --- | --- | --- |
| `violins_octaves` | Strings | C2–E7 | C3–E6 | strings, strings −1 octave |
| `string_bass` | Strings | C2–E6 | C2–E6 | pizzicato, strings |
| `horn_cellos` | Brass | A#1–E6 | C2–G5 | horn, strings |
| `trumpet_violins` | Brass | C2–E6 | E3–D6 | trumpet, strings |
| `tuba_basses` | Brass | E1–E6 | C2–D4 | tuba, strings |
| `flute_oboe` | Woodwind | A#3–C7 | B3–G6 | oboe, flute |
| `flute_clarinet_octaves` | Woodwind | B3–G7 | D4–C7 | flute, clarinet −1 octave |
| `bassoon_cellos` | Woodwind | A#1–E6 | C2–D#5 | bassoon, strings |
| `violins_flute` | Ensemble | C2–C7 | B3–E6 | strings, flute |
| `violins_woodwinds` | Ensemble | C2–G6 | A#3–C6 | strings, oboe, flute +1 octave |
| `tutti_melody` | Ensemble | C2–C7 | B3–D6 | strings, trumpet, flute, horn −1 octave |
| `orchestral_run` | Ensemble | C2–G7 | D4–E6 | strings, flute, clarinet −1 octave |
| `flute_piano` | Keys | A0–G7 | B3–C7 | flute, piano |
| `tx81z_bass` | Keys | C1–C4 | C1–C4 | tx81z_init_ea1, tx81z_dirty_grand |
| `tx81z_split` | Keys | C2–C7 | none (split) | tx81z_clavisynth (C2–B2), tx81z_fm_piano and tx81z_piano_1 (C3–C7) |
| `bass_piano_split` | Keys | D1–G7 | none (split) | finger_bass (D1–B2), piano (C3–G7) |
| `timpani_accent` | Percussion | D2–A3 | D2–A3 | timpani, drums (kick, velocity 100 and up) |

## House kicks, basses and transition effects

18 sounds synthesized from scratch for Night Ferry are played with `voice: "sampler"`. Write a name below in `sample` and you need no external WAV or separate script. The [8-bar example](../examples/house.json) stretches the transition effects and layers the two basses at 124 BPM.

```sh
python3 -m synthdive render examples/house.json -o output/house.wav
```

| Use | `sample` name | Sound |
| --- | --- | --- |
| Kick | `house.anchor`, `house.deck` | A kick for the drop, and one for the intro with the lows and highs taken out |
| Bass | `house.rubber`, `house.growl` | A mono sub bass in the center and a stereo FM bass. Both are based on A1 |
| Transitions | `house.spray`, `house.foam`, `house.lift` | Rising noise, falling noise, and a synth that rises two octaves from E3 |
| Short effects | `house.dive`, `house.suck` | A falling bass effect, and reversed noise that grows toward the end |
| Drums | `house.hands`, `house.snare`, `house.block` | Clap, snare, rim hit |
| Hi-hats and percussion | `house.tick`, `house.open`, `house.sand`, `house.splash` | Closed hi-hat, open hi-hat, shaker, cymbal |
| Synths | `house.horizon`, `house.chirp` | A wide sawtooth and a short lead |

The bar below puts a kick on every beat and a bass on the offbeats. Change `pitch` and both basses are transposed together.

```json
{
  "kind": "bgm", "bpm": 128, "length": 4,
  "parts": {
    "bounce": {"layers": [
      {"voice": "sampler", "sample": "house.rubber", "gain": 0.6},
      {"voice": "sampler", "sample": "house.growl", "gain": 0.55}
    ]}
  },
  "events": [
    {"at": 0, "voice": "sampler", "sample": "house.anchor"},
    {"at": 0.5, "part": "bounce", "pitch": "E1", "duration": 0.4},
    {"at": 1, "voice": "sampler", "sample": "house.anchor"},
    {"at": 1.5, "part": "bounce", "pitch": "E1", "duration": 0.4},
    {"at": 2, "voice": "sampler", "sample": "house.anchor"},
    {"at": 2.5, "part": "bounce", "pitch": "G1", "duration": 0.4},
    {"at": 3, "voice": "sampler", "sample": "house.anchor"},
    {"at": 3.5, "part": "bounce", "pitch": "B1", "duration": 0.4}
  ]
}
```

- `spray`, `foam` and `lift` are originally 16 beats at 128 BPM (7.5 seconds). To fit four bars at another BPM too, write `{"voice":"sampler","sample":"house.spray","mode":"stretch","duration":16}` as a BGM event. The default `classic` mode keeps the playback speed.
- To change the range or direction, register it as `"samples": {"tail": {"builtin": "house.foam", "start": 0.2, "end": 1.5, "reverse": true}}` and write `"sample": "tail"`. One definition takes either `file` or `builtin`, not both. If the names clash, the definition in `samples` of the score comes first.
- `sampler_patches` in `python3 -m synthdive list` gives all the names, their lengths in seconds, and the reference note and BPM of each sound.

## WAV sampler

Give the agent the path of a local WAV file and the pitch and length, or the key and BPM, that you want. The examples below use a `samples/` folder that Git ignores. You can give the path of a file in any other folder too.

### OpenAI Sound multisamples

[Making game music with OpenAI Sound and SynthDive](composition/openai-sound.en.md) covers a comparison of kalimba tones, how to judge the octave of a high-gain guitar, and how a marimba solo was arranged into the themes of four scenes. Open the [offline listening page](composition/openai-sound.html) (in Korean) in a browser to read along while comparing 19 sounds.

Ask a Codex that has Sound connected: "Generate a kalimba E4 soft, medium and hard, twice each as separate takes, and play it with SynthDive." The agent specifies the strength and articulation to get a different performance for each from Sound, and SynthDive corrects the pitch and volume and assigns them to the keyboard. When the same note repeats, the recordings of the same strength range take turns. See the [kalimba, palm-muted guitar and pizzicato cello examples and the procedure](../examples/sound_layers/README.en.md).

### Fitting a loop to the key and BPM of a piece

```sh
python3 -m synthdive analyze 'samples/loop_120BPM_F#min.wav'
python3 -m synthdive sample 'samples/loop_120BPM_F#min.wav' --key Am --bpm 100 \
  -o output/loop.wav --score-out output/loop.json
python3 -m synthdive render output/loop.json -o output/again.wav
```

The example above raises an F# minor loop by 3 semitones to A minor and stretches it by 120/100. The original 2 seconds become 2.4 seconds.

- `analyze` returns the length, channels, sample rate, peak and RMS level as JSON. `filename_hints.key` and `filename_hints.bpm` are values read from the file name. If the key or tempo is missing or there are several numbers, set them with `--source-key 'F#min' --source-bpm 120`. Values you give come first.
- `--key` transposes everything in the nearer direction. It does not turn major into minor or the other way around. For a drum loop, give only `--bpm` and the pitch is kept. The BPM range is 30 to 300.
- `--score-out` records the original path and the settings applied. Keep the original WAV separately. `samples` in the render result shows the sample definitions used. Rendering to the same path as the original is an error.

### Tuning single notes and editing ranges

```sh
python3 -m synthdive analyze samples/pluck.wav
python3 -m synthdive sample samples/pluck.wav --pitch D4 --duration 1.5 -o output/pluck.wav
python3 -m synthdive sample samples/hit.wav --start 0.1 --end 0.6 --reverse --transpose -5 --stretch 2 -o output/hit.wav
python3 -m synthdive sample samples/pad.wav --mode loop --duration 6 -o output/pad.wav
```

- `root_hz`, `root_note` and `detune_cents` are estimates of the single note in the chosen range. `--pitch D4` tunes from this frequency by default. If no stable note is found, the values are `null`. If you know the reference note, give it as `--root C4` or `--root 261.63`. For chords and struck sounds, `--transpose` is the better fit.
- `--transpose` goes up to ±36 semitones and `--tune-cents` up to ±100 cents. `--start` and `--end` are positions in the original, in seconds. `--reverse` is applied after the range is cut. Mono and stereo WAVs in 8, 16, 24 or 32-bit integer PCM at 8 to 192 kHz are supported, and a range is 0.005 to 60 seconds.
- `--duration` is the target in seconds, `--stretch` a multiple of the length of the original range (0.1 to 10), and `--bpm` the target tempo. Use only one of the three. With one of them or `--key`, the default mode is `stretch`, and otherwise it is `classic`. Large ratios can make the sound rough.

| mode | What it does |
| --- | --- |
| `classic` | Transposes by playback speed. An octave up halves the length. It stops when the original ends. |
| `stretch` | Fits the whole range to the target length, independent of transposition. If you leave out the length in the CLI, the length of the original range is kept. |
| `loop` | Repeats the transposed range up to the given length. It keeps the loop period and crossfades the seam briefly. |

### Using several samples in a score

Register each original in `samples`. A relative path in a JSON file starts from the folder of the score. From standard input and in Python it starts from the working folder. In Python, `render(score, path, base_dir=...)` sets the base folder.

```json
{
  "kind": "bgm", "bpm": 100, "length": 4,
  "samples": {
    "beat": {"file": "samples/drums.wav", "mode": "stretch"},
    "hit": {"file": "samples/hit.wav", "root": "C4"}
  },
  "events": [
    {"voice": "sampler", "sample": "beat", "duration": 4, "gain": 0.7},
    {"voice": "sampler", "sample": "hit", "at": 2, "pitch": "D4", "velocity": 90}
  ]
}
```

Put `file`, `start`, `end`, `reverse` and `root` in the sample definition. `mode`, `transpose` and `tune_cents` can be overridden in an event. Without `pitch`, only the relative transposition applies, with no analysis of the reference note. `duration` is in beats in BGM and in seconds in a sound effect. `attack` and `release` are in seconds, 0.0004 and 0 by default. A part layer can also have `voice` and `sample`.

### Playing nonghyeon with the sampler

`nonghyeon` is the way Korean string instruments shake and bend a note after it is plucked. The field `nonghyeon` sets how the pitch moves. Save the score below as `nonghyeon.json` in the project root and prepare a single-note WAV at `samples/pluck.wav`.

```json
{
  "kind": "sfx", "length": 4, "room": 0.18, "soft_clip": 1.7,
  "samples": {
    "string": {"file": "samples/pluck.wav", "root": "auto", "pluck_response": true}
  },
  "events": [
    {"voice": "sampler", "sample": "string", "pitch": "D4", "duration": 0.8, "nonghyeon": "light"},
    {"voice": "sampler", "sample": "string", "pitch": "E4", "at": 0.8, "duration": 0.6, "nonghyeon": "push"},
    {"voice": "sampler", "sample": "string", "pitch": "G4", "at": 1.4, "duration": 1.7, "release": 0.4,
     "nonghyeon": {"shape": "sing", "depth": 0.8, "speed": 1.1}}
  ]
}
```

```sh
python3 -m synthdive render nonghyeon.json -o output/nonghyeon.wav
```

| `shape` | How it plays |
| --- | --- |
| `light`, `sing` | Keeps the initial pluck and then shakes lightly, or deeply. |
| `lean`, `settle` | Starts slightly low and shakes, or shakes and then lowers the end of the note slightly. |
| `push`, `rise` | Presses the string up 143 cents and lets go, or starts 61 cents below and rises to the target note. |
| `soft`, `fall` | Sounds the note and then lowers it by 23 or 62 cents. |
| `off` | Turns nonghyeon off. The default. |

- Give the name alone, or an object with `shape`, the size of the pitch movement `depth` (0 to 2 times) and the speed of the movement `speed` (0.25 to 4 times). Both multipliers are 1 by default, and `depth` 0 turns it off. The speed does not affect where the note starts or how long it is.
- `pluck_response: true` reduces the sharp sound of softly plucked notes and raises the ring of the string. The default is `false`. For both `nonghyeon` and `pluck_response`, a part layer overrides the sample definition, and an event overrides the part layer.
- To preview one note, run `python3 -m synthdive sample samples/pluck.wav --pitch G4 --nonghyeon sing --pluck-response -o output/note.wav`. The supported names are in `sampler_nonghyeon` of `python3 -m synthdive list`.

### Recording from a microphone

```sh
python3 -m synthdive record --seconds 3 -o samples/take.wav
python3 -m synthdive sample samples/take.wav --stretch 1.5 -o output/take.wav
```

Only microphone recording needs FFmpeg and permission to use the microphone. `record` saves 0.05 to 60 seconds as a 48 kHz, 16-bit mono WAV without adjusting the volume, and returns the analysis. Use a new output path. macOS and Linux use the default input, and `--device` can name a device. On Windows, give the name of the input device with `--device`. Rendering a score never turns on the microphone.

In Python the same functions are `from synthdive import analyze_sample, sample_score, record_sample, render`. `render(sample_score("samples/take.wav", stretch=1.5), "output/take.wav")`, for example, stretches a take.

## Exporting a score for people to read

This turns a JSON score into [GNU LilyPond](https://lilypond.org) source, and into a PDF if LilyPond is installed. Use it when you need a full score to hand to players or something to review an arrangement by eye.

```sh
python3 -m synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.ly
python3 -m synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
python3 -m examples.dawn_departure.score
```

- The `.ly` file is made without LilyPond too. With a `.pdf` path, it writes a `.ly` of the same name and runs `lilypond`. If LilyPond is missing, it leaves only the `.ly` and ends with an error. On macOS install it with `brew install lilypond`, elsewhere from [lilypond.org](https://lilypond.org/download.html). It was checked with LilyPond 2.26.0.
- The mixer makes sound without a time or key signature, so the information that notation needs comes from the `notation` object of the score or from command options. If both are there, the options come first. `render` ignores `notation`, so the same JSON can make both the WAV and the PDF.
- In Python, `engrave(score, "score.pdf", key="Bb")` writes the file, and `lilypond(score)` returns the source string and a summary.

| notation field | Meaning |
| --- | --- |
| title, subtitle, composer | Heading of the first page. |
| time | Time signature such as `"6/8"`. 4/4 by default. 6/8, 9/8 and 12/8 are beamed in dotted quarters. |
| key | Key such as `"Bb"` or `"F#m"`. C by default. With modulations, write them with bar numbers counted from 1, like `[[1, "Bb"], [49, "C"]]`. |
| tempo | For sfx scores only. Quarter notes per minute used to turn seconds into beats, 60 by default. If it changes by bar, write `[[1, 90], [3, 92]]`. bgm uses `bpm`. |
| offset | Where the first bar starts, in the unit of the score. 0 by default. |
| grid | Grid to which the starts and lengths of notes are rounded. 1, 0.5, 0.25 or 0.125 quarter notes, 0.25 (a sixteenth) by default. |
| marks | Section names to write above the bars, like `[[1, "Intro"], [5, "Verse 1"]]`. |
| voices | Draws only the voices in this list. |

The command takes `--title`, `--subtitle`, `--composer`, `--time`, `--key`, `--tempo`, `--offset`, `--grid` and `--voices`. Keys and tempos by bar and section names can be written only in `notation`.

- The staves are ordered woodwinds, brass, percussion, keyboards, harp and guitars, choir, strings. The choir collects the `_pp`, `_messa` and `_forte` tones on one staff per voice part and writes the vowels in place of lyrics. The harp and keyboards are split at middle C on a grand staff. Percussion without a pitch and each `piece` of the drum kit get a one-line staff. When one voice mixes events with and without a pitch, as with the sampler, it is split into two staves.
- All instruments are written at concert pitch. The horn and clarinet are not transposed either. The double bass, guitars and tenor use octave clefs.
- Notes written by name keep their accidental, and notes written in Hz get a sharp or flat according to the key of that bar.
- Notes that start and end together are grouped as a chord, and overlapping melodies are split into voices. Instruments that keep ringing, such as the harp and piano, use at most two voices, and notes beyond that are written shorter, up to the next note.
- Velocity is written as pp to ff with boundaries at 49, 64, 79, 94 and 109. A single louder note gets an accent. Staccato and spiccato are dots, tremolos and rolls are slashes on the stem, and string pizzicato is written as pizz. and arco.
- Notes played slightly ahead of the beat, and long notes released one grid step early for a breath or a bow change, go back to their written value. Triplets, grace notes, glissandos, `end_pitch`, bends and fret moves are not written. Events with no note to write, such as `choir_breath` and harp glissandos without a pitch, are skipped.

The JSON result has `ly`, `pdf`, the number of bars `bars`, the staff names `staves`, the number of notes written `notes`, the number of events skipped `skipped`, the number of notes cut short `cut_short`, and the average number of beats moved by rounding `mean_shift`. If `mean_shift` is close to a quarter of the grid, the time signature, tempo or offset does not match the performance.

The [Dawn Departure example](../examples/dawn_departure/score.py) adds a 6/8 time signature, tempos by bar, modulations and section names to a score in seconds through `notation`, and writes a 60-bar full score with 22 staves for orchestra and choir to `examples/dawn_departure/output/dawn-departure.ly`. If LilyPond is there, it also makes `dawn-departure.pdf`, five A4 pages long.

## Exporting to a DAW

This exports a score as a MIDI file, a stem per track and a reference mix, so that you can continue in a DAW. The formats open in any DAW, so no separate conversion is needed for each.

```sh
python3 -m synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

`--daw` takes one of `ableton`, `logic`, `garageband`, `fl_studio`, `reaper`, `cubase`, `studio_one`, `bitwig` and `pro_tools`. When you give it, `import` in the JSON result has the steps for importing into that DAW. The contents of the folder are the same without it. The steps follow the official manual of each DAW. For REAPER they follow the changelog and tutorials, and for Pro Tools the help of Pro Tools | First 12. Where the manual does not confirm that tempo or placement carries over, there is a step that tells you to set or check it yourself. `--no-stems` writes only the MIDI and the reference mix, `--name` sets the file name, and `--cc0-only` refuses the export if it contains a recording that needs attribution.

The folder has the following files.

- **`<name>.mid`**: a format 1 MIDI file with the tempo and time signature. There is one track per part or instrument, and for the sampler one per sample. A part appears once with the notes as written, however many layers it has. Drums and percussion without a pitch go to the General MIDI keys on channel 10, and the other tracks carry the General MIDI program number that fits the instrument. A score in seconds follows the tempo and time signature of `notation`, or is written at 60 BPM without one, so that one beat is one second.
- **`stems/NN_<track>.wav`**: the sound of each track, 48kHz, 24-bit stereo, all with the same length and start. Part effects are in the stem of that track, and the `room` reverb is on its own in `NN_reverb.wav`. To replace it with a reverb in the DAW, mute this stem. The same gain is applied to every stem, so together they equal the reference mix.
- **`<name>_mix.wav`**: the reference mix, the same as `render`. Rounding to 16 bits can move some samples by one step. If attribution is needed, `<name>_mix.credits.txt` appears with it.
- **`export.json`**: the number of notes per track, the stem files, the program numbers and channels, and the stem gain.

Things to know:

- **Stems and MIDI**: playing both together sounds every note twice. Turn on a MIDI track only when you replace that track with an instrument in the DAW, and mute the stem of the same name.
- **Loops**: the stems and MIDI tracks of a `bgm` score are exactly one loop long, and reverb past the end carries over to the front. Loop them as they are in the DAW and they join up.
- **Soft clipping**: `soft_clip` works on the summed sound, so only the reference mix has it. The result then shows `soft_clip_on_mix_only`.
- **What MIDI does not have**: articulations such as glides, bends and fret moves are not written to MIDI. Samples without a pitch, noise and everyday recordings go out only as stems, without notes, and are listed in `audio_only` of the result.
- **Position of the first bar**: with `notation.offset`, the first bar starts that much later, and `first_bar_at_beats` in the result gives the number of beats.
- **Size**: a stem is about 17MB per minute for each track.

To have an agent do this with one command and pass on only what matters, install the optional skill. After installing it, call it with `$export-to-daw`.

```sh
python3 -m synthdive skill install daw
```

## Working with agents

The [optional skills](../AGENTS.en.md) are inactive in a basic install. Ask your agent to install the integration you need. `python3 -m synthdive skill --help` shows the commands to install them and check their status.

When you continue composing, first check the recent decisions and unconfirmed guesses about the same scene in the [context records](composition/feedback.en.md) kept in the game project. The `context.json` that the agent maintains and the JSON score passed to the renderer are separate files.

On success the CLI returns one line of JSON on stdout. Check path, frames, sample_rate, channels, seconds, peak_dbfs, rms_dbfs, boundary_delta and loop. boundary_delta is the largest absolute difference between the first and last sample of a channel. On its own it cannot tell whether there is a click. If a render fails, check for exit code 1 and the JSON error on stderr. A command-line argument error returns exit code 2 and the usage.

You can save a preset as JSON and edit only the events you want, or pass a score you wrote yourself through standard input.

```sh
python3 -m synthdive render - -o output/spark.wav <<'JSON'
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice":"triangle", "pitch":320, "end_pitch":960, "duration":0.12},
    {"voice":"bell", "at":0.08, "pitch":"E6", "duration":0.42, "gain":0.45, "pan":0.2}
  ]
}
JSON
```

An example of editing a preset in Python:

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

## Score rules

| Field | Meaning |
| --- | --- |
| kind, length | sfx sets the length in seconds and bgm in quarter-note beats. The total is 0.01 to 120 seconds, and length itself 0.01 to 600. |
| bpm | Required for bgm, 30 to 300. |
| seed | An integer from 0 to 4294967295, 0 by default. Used for preset variation and noise. |
| peak_db | Target sample peak of the whole mix. -1 by default, range -60 to 0 dBFS. |
| soft_clip | Applies `tanh(signal × soft_clip)` to the whole mix including the reverb, then fits it to `peak_db`. The higher the value, the more smoothly the peaks of loud sounds are pressed down. The range is 0 to 4, and at the default of 0 the step is skipped. |
| notation | Time signature, key and tempo tables used for [exporting a score](#exporting-a-score-for-people-to-read). They do not affect the sound. |
| events | An array of 1 to 4096 events. The lengths of all events, releases included, add up to 1800 seconds at most. |

Each event needs a voice or a [part](#part-presets), and a duration. Ghost notes on the electric guitar, the drum kit, a sampler in classic mode and some others can leave duration out. Layer several notes with the same at to make chords or compound effects.

| Field | Meaning |
| --- | --- |
| at, duration | The same unit as the project. The start is 0 by default, and the length is at least 0.001 and at most the length of the project. An sfx event cannot go past the end, and bgm adds what remains to the front. |
| voice | [Vocal chops and choir](#vocal-chops-and-choir-for-edm-and-future-bass) come in recorded and synthesized voices. sine, triangle, bell, pluck, pad and bass have a pitch. noise is noise, and kick, hat and snare are drums with a fixed tone. |
| pitch, end_pitch | A pitch is 15 to 8000 Hz or a note name such as A4, F#3 or Bb2. 440 Hz by default. With end_pitch it moves along an exponential curve. noise uses pitch for its brightness, and drums ignore the pitch settings. |
| attack | How long the sound takes to rise, in seconds regardless of the beat. 0.002 seconds by default, 10 seconds at most, and limited to half the length of the note. |
| gain, pan | Relative volume is 0 to 4 (1 by default), and the left-right position -1 to 1 (0 by default). Change the overall volume with peak_db. |

In the same environment, the same score and seed give the same PCM. Changing the `seed` of a score already saved keeps its notes. When a preset is generated again, some pieces such as `nocturne` and `grove` change only in timing and strength. The [example that compares drafts by seed](../examples/sketch/README.en.md) shows how `bgm sketch` behaves.

## License

- **Code and documents**: under the [MIT license](../LICENSE). You can use, modify and redistribute them freely, commercial use included, as long as you keep the copyright notice and the license text.
- **Results**: SynthDive claims no rights to the WAVs you render or the scores you write or edit. You can ship them freely in a game.
- **Built-in sounds**: the recordings in `synthdive/banks` are not covered by the MIT license and follow the licenses of their authors (CC0, CC BY). For when attribution is needed, see [Licenses and credits of the sounds](#licenses-and-credits-of-the-sounds).
