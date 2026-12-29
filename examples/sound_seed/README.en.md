**English** · [한국어](README.md)

# Hilltop Station

The [Sound experiment guide](../../docs/composition/openai-sound.en.md) shows the same theme used for a town, a field, a regular battle and a boss battle.

This is an experiment that takes the onsets and pitches from a marimba solo made by OpenAI Sound and carries the theme on with other instruments. The [four-bar score](motif.json) alone is enough to make both arrangements again. The original recording is not mixed into the ensemble.

## Playing it

Run this from the root of the SynthDive repository.

```sh
python3 -m examples.sound_seed.station
```

The JSON scores and WAVs of the theme (motif), the first train (day) and the last train (night) appear in `output/sound-seed/`. In the finished pieces, the whole file is one loop. To change the performance, copy and edit the JSON and render it with `python3 -m synthdive render edited.json -o edited.wav`.

| Bars | Morning, 96 BPM | Night, 80 BPM | Melody |
| --- | --- | --- | --- |
| 1–4 | 0 s, marimba | 0 s, piano | Keeps the 13 notes and start beats of the original |
| 5–8 | 10 s, clarinet | 12 s, harp | The same rhythm moved up a third in the D major scale |
| 9–12 | 20 s, flute and piano | 24 s, clarinet | A newly written phrase that develops the repeated notes and the leap |
| 13–16 | 30 s, marimba | 36 s, piano | The first theme returns an octave higher |

## Extracting a melody from a draft you generated

In the experiment, Sound was asked for a marimba solo in D major, 4/4 time, 96 BPM, that pictures a small station around sunrise. The rhythm and the actual notes were left to it. A 10-second WAV works well if it starts right on the first beat, has little backing or reverb, and separates the strike of each note.

```sh
python3 -m examples.sound_seed.extract output/sound-seed/originals/idea.wav --bpm 96 --bars 4 -o output/sound-seed/sketch.json
python3 -m synthdive render output/sound-seed/sketch.json -o output/sound-seed/sketch.wav
python3 -m examples.sound_seed.station --motif output/sound-seed/sketch.json --output output/sound-seed/variation
```

The first command finds the starts from the difference in volume over the 30 ms before and after each strike, and measures the strongest frequency in the ring that follows. It fits the starts to eighth notes and estimates length and dynamics from the distance to the next note and the strength. The original times and frequencies appear on standard output. This draft had a short strike at 9.97 s that crosses into the next bar, so it was treated as outside the four bars.

The BPM and number of bars are inputs. With chords, instruments with strong harmonics, legato or a free tempo, this method can miss notes or read them as others. Compare the original and the extracted version before you use it. In these arrangements, the harmony, middle section and instrumentation were written by hand for four bars of D major within C♯4–B4. With another melody, review the harmony and the answering phrases too.

[Experiment record](context.json) (in Korean) · [Extraction code](extract.py) · [Arrangement code](station.py)
