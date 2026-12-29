**English** · [한국어](README.md)

# Making instrument samples with OpenAI Sound

[What the experiments taught us about choosing and playing samples](../../docs/composition/openai-sound.en.md) has the measurements of the kalimba by strength and the octave errors of the guitar.

In a Codex that can use Sound, ask for example:

> Use guitar.json to generate high-gain guitar samples with OpenAI Sound, and play the same note alternating regular picking and palm muting.

| Settings file | Performances to request from Sound | Calls |
| --- | --- | ---: |
| [kalimba.json](kalimba.json) | A single E4, twice each soft, medium and hard | 6 |
| [guitar.json](guitar.json) | D3, twice each with regular picking and palm muting | 4 |
| [cello.json](cello.json) | A3, twice each bowed and pizzicato | 4 |

## Generating and saving

1. The agent reads the settings and makes the list of requests in a new folder.

   ```sh
   python3 -m synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
   ```

2. The agent generates each take with the Sound plugin. The command above is the step that prepares the JSON offline. Run on its own in a terminal, it does not connect to Sound.

   - The number of calls is `notes` × `articulations` × `dynamics` × `round_robin`. Change `notes` in the example to `["C4", "E4", "G4"]` and it is 18 in total. `seconds` is the length per take, from 0.1 to 60 seconds in steps of 0.1.
   - Strength is split into `soft`, `medium` and `hard`, each asking for a different motion and attack. The articulation is one of `normal`, `pluck`, `pick`, `palm_mute`, `arco` and `pizzicato`. To give your own instruction, write it like `"articulations": {"snap": "snap pizzicato, pull the string against the fingerboard"}`.
   - The agent reads `takes` of the new plan in order. It uses the whole `request` object of each entry as the arguments of Sound's `generate_audio`. It holds `caption`, `seconds` and `seed`. A repetition of the same note keeps the playing instruction and changes the seed.
   - Following the steps of the skill, it checks each result and saves the WAV to the `file` path, relative to the plan file. Listen to the recordings to check for multiple strikes and silence. It does not overwrite recordings already received. If a file is missing, the next step gives its path.

3. SynthDive analyzes the local files and makes a preview score. The generated originals stay as they are.

   ```sh
   python3 -m synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
   python3 -m synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
   ```

## Checking and playing

- `takes` of the report has the measured `detected_hz`, the playback reference `root_hz`, the nearest note `root_note` and the deviation `detune_cents`. `note` is the note that was requested. If the measurement differs, the take is assigned by the measured key within the same articulation and strength. Zones are split halfway between neighboring reference notes, and the two ends extend to C0 and B8. Transposing far also changes the attack and length, so get notes close to the range you actually play.
- `partials` holds the energy ratio of the inharmonic part, followed by those of the fundamental and harmonics 2 to 8. `attack_ms` runs from the start to 80% of the peak power, and `decay_ms` from that point until it falls 20 dB below the peak. If it does not fall that far by the end of the range, `decay_censored` is true. When the same articulation and strength has 3 or more valid samples, the harmonics and the two times are compared with the median, and notes whose `distance` is larger than `limit` are dropped. Silence, unstable pitch and duplicate waveforms are listed in `reject` too.
- `gain_db` is calculated for each sample from the RMS of up to the first 250 ms. The target is −24 dBFS and the correction range ±24 dB. In actual playing, the velocity brings the dynamics back.
- `zones` shows the number and range of the accepted takes. With all three layers, velocities 1–60, 61–96 and 97–127 are used. The nearest layer covers a missing strength. Keys with two or more takes left rotate through the `round_robin` list of the score in time order. Playing another pitch, strength or articulation does not disturb that order. Every render starts from the first take.
- The preview score plays at most 120 notes. Keep `parts` and `samples` and change `events` to play something else. Switching articulations on the cello, for example, looks like this.

```json
[
  {"at": 0, "part": "arco", "pitch": "A3", "velocity": 80, "duration": 1.2, "release": 0.15},
  {"at": 1.5, "part": "pizzicato", "pitch": "A3", "velocity": 80}
]
```

WAVs you have already recorded can be built directly in the form `{"takes":[{"file":"a.wav","articulation":"pick","dynamic":"medium"}]}`. For several performances in one file, set `start` and `end` in seconds for each take. If the octave estimate is ambiguous, as with a distorted guitar, write the frequency you confirmed separately in `root`. Save the corrected plan under another name and run `sound build` again, and both the original estimate and the corrected value are recorded.
