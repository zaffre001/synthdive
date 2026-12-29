**English** · [한국어](rock-guitar.md)

# When a rock guitar sounds electronic

These are working notes from listening to the J-rock song "Salt on the Lens" (〈렌즈에 맺힌 소금〉) and the Britrock song "Redshift" (〈적색편이〉), spliced alternately with the [first solo and the legato solo of Pick Band](../../examples/guitar/render.py). The numbers and the judgments by ear here apply to these two songs only. In the [listening record](../../examples/song_form/context.json) (in Korean), r9 covers the playing and the amp, r10 the movement within long notes, and r11 the tone of the string.

**Listen separately to the moment the pick touches, the time spent on the target note, and the move to the next note.** The last bend of the J-rock song joined the next bar well once the force was let off at its end. The long held part still sounded too smooth. At that point it was easier to judge by keeping the same bend and changing only the harmonics heard while the string rings.

## Pick a short range first

| What you hear | What to change first | Where to listen again |
| --- | --- | --- |
| In a fast phrase, the pick catches on every note | Group the notes you can reach on one string and change the second pick stroke to a slide or a hammer-on. Keep the sound of the pick on short answers. | J-rock, 21.3 s. On string 1, slide from fret 2 to 5 and hammer fret 7. |
| The note shakes by a constant width as soon as it arrives | Turn the vibrato off first and listen to the movement already in the recording. When you turn it back on, delay its start and narrow the last one or two swings. | J-rock, 19.5 s. Check that the held note is heard as one breath up to the next note, even when the backing changes. |
| A bend breaks off at its end | Decide the pitch of the next note first. Match the interval of the bend and the time the release starts, and let off the pressure on the string at the end. | J-rock, 78.7 s. It goes up from C to D and starts back to C after about 0.59 s. |
| The grain of the string disappears as a high note gets long | Keep the picking strength fixed. Mix in, little by little, harmonics that follow the pitch of the string being played and the friction of the pick. | The slide at 22.5 s and the bend at 52.5 s of the Britrock song. Listen for whether the two movements can be told apart as they reach the same E. |
| The lead sounds good alone, but the picking is buried in the band | Lower the gain of the rhythm guitars first. Then turn off the extra overdrive on the lead and compare at matched volume. | The solo at 64 s and the chorus at 69.3 s of the J-rock song. Listen for whether the downstrokes of both guitars stay distinct when the lead comes up. |

## The order of adjusting in the score

1. Settle the **fingering and breathing**. Group the notes to be carried on one pluck with `string`, `fret` and `moves`. The next pick stroke cuts the release of the previous note, so check the next start time on the same string too. Bar 51 of the J-rock song bends only a semitone, from F♯ to G, and lets straight down to the next F♯. The draft that bent a whole tone came down to F and had to fret again.
2. Listen to **bending and vibrato** separately. `bend_semitones` sets the destination and `bend_release_at` sets when the return starts. `vibrato_delay_ms` gives the note time to settle first. In BGM, the times of a bend and of `sustain_curve` are beats since the note was struck. At 180 BPM, 1.7754 beats is about 0.59 s. If you changed the tempo, check that there is still time both to push up and to let down.
3. Set the **dynamics within the note**. One point of `sustain_curve` is `[time, pitch change (cents), level change (dB)]`. To keep the pick attack, leave the first part flat. In bar 60 of the J-rock song, the RMS difference of the lead between 100–200 ms after the pick and the last 100 ms was 0.3 dB in r9 and 8.4 dB in r10. That value is a record of the result. Other notes do not need to be reduced by the same amount.
4. Adjust the **guitar tone**. `pick_contact` mainly changes the moment the pick touches and the hand lets go, and `pickup_texture` the time the string is ringing. Both work before the amp. The same setting gets rougher or smoother with the saturation of the amp, so listen again in the full band.

| Settings for this performance | J-rock | Britrock |
| --- | ---: | ---: |
| `pickup_texture` on long high notes | 0.97 | 0.86 |
| `pickup_texture` on the short phrases leading into high notes | 0.59 | 0.52 |
| Studio amp gain of the lead | 24 | 23 |
| Cabinet and gain of the rhythm guitars | closed-back 4×12, 19 | vintage 2×12, 15 |

In the [two rock scores](../../synthdive/rock_forms.py), a long high note is one at A4 or above that stays for 0.40 s or more after its last fret move. The short notes that follow keep a little of the same texture too, so the instrument does not seem to change suddenly within a phrase. Short, detached `picking` keeps its own recordings.

### Drafts that sounded like too much

- Layering a second note as it was over a bend made the note split while the string was being pushed. The [pickup processing code](../../synthdive/picking.py) keeps the fundamental of the SG and makes only the upper harmonics of the Shinyguitar recordings follow the vibration of that string. The friction sounds do not change speed with the bend.
- With a lot of harmonics mixed in, a nasal sound stood out. With the muted neighboring strings mixed in loudly, every note was cut off abruptly. In that case, try lowering the amount on long notes and on short connecting notes separately. The added recording is used only once and returns to the original string sound within about 1.12 s. For notes longer than that, listen to the later part separately too.
- Bringing the lead forward all the time left no gaps in the band. In the J-rock song, bar 52 was left to the drums. From the last drum hit before each of the three choruses to the next first beat there are 1.5 beats, 0.25 beat and 1 beat. These gaps also hold reverb and the sound of other instruments.

## Comparing again with the same performance

Run this from the repository root. The earlier solos are written to `output/guitar/first/08_Lead.wav` and `output/guitar/legato_lead.wav`. The Python example below copies the current presets and removes `pickup_texture` **from A only**, so you can hear the difference in tone even without WAVs from earlier rounds.

```sh
python3 -m examples.guitar.render --take all
```

```python
from copy import deepcopy
from pathlib import Path
from examples.song_form.render import lead_only
from synthdive import preset, render

out = Path("output/lead-check")
out.mkdir(parents=True, exist_ok=True)
for name in ("jrock", "britrock"):
    current = lead_only(preset(name, seed=0))
    before = deepcopy(current)
    for event in before["events"]:
        event.pop("pickup_texture", None)
    render(before, out / f"{name}-A.wav")
    render(current, out / f"{name}-B.wav")
```

- Listen to the legato solo from 13.58 s and A and B from 77.23 s for J-rock. For Britrock, listen to the first solo from 0.16 s and A and B from 52.46 s. Cut each range to 3.48 s, match the RMS and leave 0.52 s between them, and you can compare six ranges in 24 seconds.
- Render the whole lead and then cut only the range you need. Deleting earlier notes changes the order of the alternating recordings and the tail of the delay. The second time, start with B. Last, listen to the same point in the [full band](../../examples/song_form/README.en.md#band).
- In the [listening record](feedback.en.md), write down what you changed, what you kept fixed, the times you listened to, and what to check next. When you carry this over to another game, compare it with the existing sounds of that game first.
