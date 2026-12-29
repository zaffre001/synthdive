**English** · [한국어](openai-sound.md)

# Making game music with OpenAI Sound and SynthDive

**When you need the sound of a particular instrument, get single notes. When you need an idea for a piece, get a short solo.** Single notes are WAVs assigned to the keyboard and played again. For a solo, you write its pitches and start beats down as a score and then change the instruments and harmony. Put the two together, and a theme from a marimba can be played on a high-gain guitar.

| What you want to make | What to leave to Sound | What to do in SynthDive |
| --- | --- | --- |
| An instrument that sounds natural over several ranges | Play one note at a time at each pitch | Measure the actual pitch, tune, choose by tone, assign to the keyboard |
| Notes that get brighter when struck hard | Play the same note soft, medium and hard | Correct the volume of each recording and switch velocity layers |
| Repetition that sounds less mechanical | Several independent performances under the same conditions | Rotate takes within the same key, strength and articulation |
| Guitar palm mutes, cello pizzicato | Record each playing motion separately | Make a part per articulation and choose it in the score |
| Game music that shares one theme | A short solo with a clear beat | Extract the melody, arrange it by scene, check the loop |

The numbers and listening impressions below come from the experiments with "Pebble" (〈조약돌〉) and "Hilltop Station" (〈언덕 위 간이역〉). The tempos, ranges and volumes are the conditions of those drafts. In another project, check the [existing decisions and what the scene needs](project-audio.en.md) first.

## 1. Play with a single note first

"Pebble" began with **one kalimba C4**. The 3.5-second recording is read from 0.076 s, just before the first strike, and with the measured 260.9975 Hz as the reference it played 49 notes over 16 seconds. With this as a baseline, you can hear which ranges need new recordings.

> Pluck a single kalimba E4, once. Record it up close so that the wooden body and the texture of the metal tines can be heard, and capture everything from the strike right at the start to the natural fade of the ring. Leave out any backing and room reverb.

- For the **pitch**, write the note name and the frequency together. E4, for example, is about 329.63 Hz. When the recording arrives, measure the actual pitch again.
- Keep the **instrument and recording conditions** fixed. State the same player, instrument material, microphone distance and space, and change only the one item you are comparing.
- Set the **length** so that everything from attack to decay is heard. The attack is the part where the sound starts and gains force. When you trim the silence at the front, do not cut off the sound of the finger or guitar pick just before the loudest point.

## 2. Compare on the same piece before adding samples

"Pebble" was played on three kinds of kalimba with the same pitches and start beats. Listen in turn to **the low notes around 2 and 4 seconds and the high notes around 9 seconds**.

| Setup | Original notes used | What to listen for |
| --- | --- | --- |
| One note | C4 | How much longer the ring of low notes gets and how much shorter high notes get when transposed far |
| Six notes | F2, A2, C4, E4, G4, C6 | Even with the octaves at both ends corrected, the low notes sounded soft and short and the high notes like bells. |
| Four selected notes | C4, E4, G4, A4 | In this experiment, the plucked texture carried more evenly across the range. |

Adding samples reduces how far each is transposed. In exchange, the different texture of each recording can show at the boundaries on the keyboard. **Compare the tones at the same pitch first, then check the boundaries in the actual score.**

1. **Compare single notes**: play each original at the same E4. Take a range of 1.25 s, match the average volume by RMS, and turn off reverb and extra effects. Listen to the click at the start, then the brightness of the ring, then the decay.
2. **Compare in performance**: alternate the two notes on either side of an assignment boundary at the same strength. If it suddenly sounds like another instrument at the boundary, compare a version without that note too.
3. **Compare the whole piece**: switch versions in the same bar. These performances were set to −17 LUFS. Check the RMS of a single note and the perceived loudness of the finished piece separately.

`classic`, the default playback mode, changes the speed too when it transposes. An octave up halves the length of the original. This effect is mixed into the comparison at the same E4 as well.

## 3. Design strength, repetition and articulation separately

A **velocity layer** chooses a different recording depending on how hard the key is pressed. A **round robin** rotates through different performances that belong to the same condition. An **articulation** is chosen in the score with `part`. The three can be used together.

| Kalimba E4 | Velocity range | Energy ratio of the 2nd harmonic in the two takes | Time to decay by 20 dB |
| --- | --- | --- | --- |
| Soft | 1–60 | Below 0.01% for both notes | 1.215 s, 0.535 s |
| Medium | 61–96 | 0.17%, 0.00% | 1.070 s, 0.870 s |
| Hard | 97–127 | 57.44%, 60.69% | 0.545 s, 0.500 s |

All six independently generated notes measured as E4. In the hard notes, the 2nd harmonic, at twice the frequency of the fundamental, stood out. The two soft notes, on the other hand, differed by more than a factor of two in the length of their ring. **Even when the pitch is right, listen separately for whether it feels like the same instrument.** The ranges in the table apply when all three layers remain.

- **Strength**: describe the motion too. A soft note is a light touch and a round attack, and a hard note a firm strike and bright harmonics. When you compare strengths, also alternate 60 and 61, and 96 and 97, on the same key.
- **Repetition**: when four strikes were requested in one clip, there were sometimes only two. Request each take you need separately, and change only the generation seed under the same playing instruction. Keep the number of files apart from the number actually accepted.
- **Articulation**: for guitar, get `pick`, which lets the string ring, and `palm_mute`, with the edge of the hand on the bridge, separately. For cello, get `arco`, bowed, and `pizzicato`, plucked by hand. The attack of the cello A3 was 475–560 ms with the bow and 5–15 ms with pizzicato. If it does not line up with the backing, check the onset time first.

### The order for listening to the 30-second demo

| Start | Sounds to compare |
| --- | --- |
| 0 s | E4 soft, medium and hard, twice each. Listen for how much brighter the last two notes get. |
| 5 s / 7.5 s | Cello A3 repeating one take, and alternating two takes. 5 times each, 0.4 s apart, matched to about −28.6 dBFS RMS. |
| 10 s / 12.6 s | Regular picking and palm muting on a high-gain guitar. Listen for where the sound is cut in the same bass pattern. |
| 15 s / 17.6 s | Bowed cello and pizzicato. Compare how fast the sound grows on the same three notes. |
| 20 s | The 13-note theme extracted earlier, played on the multisampled kalimba. |

## 4. Sort bad notes from usable ones in the report

In the result of `sound build`, compare `accepted` and `total` first, then check in `zones` **how many actually remain in each range**. For a key to alternate, two or more must remain in the same articulation and strength range.

| Symptom | Value to check | What to do |
| --- | --- | --- |
| It is not the note you asked for | `note` → `detected_hz` → `root_hz` → `root_note` | If the recording really is another note, assign it to that range. If it is a detection error, set `root` to the frequency you confirmed. |
| The pitch is slightly off | `detune_cents` | The deviation of the six E4 notes was −1.33 to +6.07 cents. Do not add the same correction again to a score already tuned to the measured frequency. |
| One note sticks out | `partials`, `attack_ms`, `decay_ms` | Compare within the same articulation and strength. If `decay_censored` is true, the decay was not observed to its end. |
| The levels are uneven | `rms_db`, `gain_db` | Matched to a target of −24 dBFS based on up to 250 ms around the attack. The correction is limited to ±24 dB. The playing velocity is applied after that. |
| You cannot hear the round robin | `reject`, `zones[].takes`, `round_robin` in the score | Tell apart the takes dropped for silence, duplicates, unstable pitch or odd tone from those that moved to another range. |

The automatic check for odd tone works when there are **three or more valid recordings in the same articulation and strength**. Other keys are included in the comparison. If the distance `distance` is larger than the threshold `limit`, the take is dropped. In the multi-pitch kalimba experiment, one hard C4 out of 14 was dropped. When there are only two takes, compare the two notes yourself.

### Two octave problems with a high-gain guitar

- **A different note was actually generated**: one recording that asked for a picked D3 was silent. The additional note received was a D5 at 590.46 Hz, so it was assigned to the high range on its own. That left one picked note each at D3 and D5.
- **The detector read too low**: the automatic value for one palm-muted note was 36.85 Hz. After checking the relation between the low note and its harmonics, the reference was set to D2 at 73.70 Hz. The other take was D2 as well, so the two notes played in alternation. Correcting every octave difference at once would have wrongly changed the first case too.

If the guitar gets muddy, listen first to the distortion already in the original. In "Pebble", the single notes D4, G4 and B4 were used for the lead, and the recordings around C, F and G, in which several strings are mixed, for the left and right rhythm. When extra drive was tested, the overlapping notes were split into four parts with the effect on each. In the heavy arrangement, the note lengths and releases were shortened too, to make room for the next hit.

## 5. Make four scenes from a short solo

> Think of a small country station around sunrise, and play four bars of solo marimba in D major, 4/4 time, 96 BPM. Start right on the first beat and make the strike of every note clear. Leave out any backing and long reverb, and shape the melody and rhythm freely.

Four bars of 4/4 are 16 beats. At 96 BPM that is **16 × 60 ÷ 96 = 10 seconds**. This solo gave 13 notes. A short strike at 9.97 s was left out, because on an eighth-note grid it is the first beat of the next bar.

1. **Listen to the original and the extracted version in turn.** The [extraction example](../../examples/sound_seed/extract.py) assumes that you know the first beat and the BPM. It finds the difference in volume before and after each strike and reads the strong frequencies in the ring. The start beats are fitted to eighth notes, and the lengths and strengths are estimated. With chords, legato, strong harmonics or a free tempo, there is more to check yourself.
2. **Mark what makes the theme recognizable.** Here, the first three Ds and the leap to A that follows were kept. The [morning and night arrangements](../../examples/sound_seed/README.en.md) keep the same four bars and change marimba and piano, 96 and 80 BPM, and the center of the harmony.
3. **Decide what movement the scene needs.** In battle, the F♯ of the first phrase was lowered to F for tension, and the major theme came back in the second half. The boss battle reused the samples of the earlier high-gain guitar experiment.

| Scene | Tempo and length | How the same theme was changed |
| --- | --- | --- |
| Town: The Alley Where Bread Is Baked (마을 · 빵 굽는 골목) | 90 BPM, 24 bars | The harp answers in the rests of the clarinet. The offbeat eighths were delayed by 0.072 beat. |
| Field: Beyond the Footbridge (필드 · 구름다리 너머) | 112 BPM, 24 bars | Horn and piano are layered in different octaves. The middle section leaves the oboe alone to open up space. |
| Regular battle: Chase on the Tracks (일반 전투 · 철길 위의 추격전) | 144 BPM, 24 bars | The trumpet takes the theme over short strings and drums. It returns to major in bar 17. |
| Boss battle: The Black Engineer (보스전 · 검은 기관장) | 160 BPM, 32 bars | The drums at the start play so that the beat feels half as fast. The guitar theme is doubled at the octave in bar 17 and leads into a solo in bar 21. |

All four pieces were made so that the whole WAV loops. Whether they can be heard together with dialogue, footsteps and attack warnings in a real game, and which one the user prefers, are still open. In the [listening record](feedback.en.md), write down what each draft kept and changed, the ranges you listened to and the reactions.

## 6. Use it again in the next project

### Making instrument samples

Ask a Codex that has Sound connected: "Generate a kalimba E4 soft, medium and hard, twice each as separate takes, and alternate them on the same key." Below is how to check that work step by step. Use a new output folder from the repository root.

```sh
python3 -m synthdive sound plan examples/sound_layers/kalimba.json -o output/practice/plan.json
```

This command makes only the list of requests. **Codex calls the Sound plugin and saves the WAV of each take to the path written in the plan.** The number of requests is pitches × articulations × strengths × repetitions. One note with three strengths and two takes is 6. When the originals are ready, run the next step.

```sh
python3 -m synthdive sound build output/practice/plan.json -o output/practice/score.json > output/practice/report.json
python3 -m synthdive render output/practice/score.json -o output/practice/preview.wav
```

Keep `samples` and `parts` of the score and edit `events`. When you move the score, keep its relative paths to the WAVs. Other combinations are in the [guitar and cello settings and the example of switching articulations](../../examples/sound_layers/README.en.md).

### Practicing arrangement with the stored theme

```sh
python3 -m examples.sound_seed.station --output output/practice/station
```

This renders the theme and the morning and night versions from nothing but the [four-bar score](../../examples/sound_seed/motif.json) in the repository. To use a new solo, follow the [steps for extracting a melody](../../examples/sound_seed/README.en.md). The harmony and middle section of the example were written for the existing D major theme, so listen again for whether the strong beats of a new melody fit the backing.
