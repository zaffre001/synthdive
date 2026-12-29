**English** · [한국어](README.md)

# Hearing the first theme return in a full piece

[Record of drafts and arrangements](context.json) (in Korean) · [Composition guide](../../docs/composition/README.en.md#form) · [Adjusting rock guitar and reproducing the tone comparison](../../docs/composition/rock-guitar.en.md)

Run the command below from the repository root, and 116 WAVs, a JSON score for each, the credits they need and the comparison page `output/index.html` (in Korean) appear in `output/`. These files are not kept in the repository, so the names below are file names inside `output/` instead of links. If you kept earlier recordings separately, the comparison page shows the buttons of a round only when its folder, `output/r7/` to `output/r10/`, has `tracks.json` and the matching WAVs. When you move it, copy this whole folder together.

```sh
python3 -m examples.song_form.render
```

Listen to the first loop from the beginning. The second time, press the section names on the comparison page to compare the first theme with its return. The existing 29 pieces also have the button **8마디 듣기** (listen to 8 bars). **전체 반복** (loop all) repeats the whole WAV that is selected. The waveform draws the RMS of each eighth of a beat, scaled to the maximum of the piece. The playback volume is lowered to match the overall RMS of the quietest file, so the perceived loudness can differ. This correction is not applied to the WAVs you download.

<a id="band"></a>
## Four pop and rock songs

On the comparison page, press **첫 후렴 한 마디 전** (one bar before the first chorus) and **마지막 후렴 한 마디 전** (one bar before the last chorus) in turn. If you remember the first four bars of the chorus, you can hear who brings that melody back at the end and how the answer in the second half changes.

| Full song and main melody | First chorus | Last chorus |
| --- | --- | --- |
| J-pop · Receipt in the Washer, 세탁기 속 영수증 (`jpop.wav`) · piano (`jpop-lead.wav`) | **32 s** · The E held over from bar 15 resolves to the D♯ of B7, and after a sixteenth rest the same note is struck briefly twice. F♯m9–B13–Emaj9–G♯7/C. | **64 s** · The first half of the bridge drops the drums. The returning melody climbs to G♯ in bar 37 and comes down to E at the end. |
| Britpop · Half of Sunday, 일요일의 절반 (`britpop.wav`) · guitar and piano (`britpop-lead.wav`) | **32 s** · When the piano steps back, the guitar holds its first note A for two beats. Dadd4–Am7–Cadd9–Em7. | **74.7 s** · The drums fill bar 28 alone, then both guitars and the strings return. From bar 33, the melody arrives on G instead of D. |
| J-rock · Salt on the Lens, 렌즈에 맺힌 소금 (`jrock.wav`) · lead (`jrock-lead.wav`) | **21.3 s** · Joins a slide from fret 2 to 5 on string 1 and a hammer-on at fret 7 in one go. Bm–G–Bm/F♯–A. | **69.3 s** · The second chorus starts at 48 s and the solo at 64 s. After the bend is let down, the drums play one bar alone from 68 s. |
| Britrock · Redshift, 적색편이 (`britrock.wav`) · lead (`britrock-lead.wav`) | **22.5 s** · The guitars and bass that shared the riff come together on the same rhythm. A–B/D♯–F♯m–C♯7/G♯. | **52.5 s** · The snare rushes in triplets and then leaves the last beat empty. In bar 34 the string is pushed up a whole tone and returns to E. |

### Alternating with the earlier guitar solos

In the J-rock or Britrock song, press **리드 기타만** (lead guitar only) and choose **긴 고음 듣기** (listen to a long high note). If you have the earlier recordings, switch between **음색 수정 전** (before the tone change) and **새 기타 음색** (new guitar tone) to compare only the texture of the high notes with the same playing and amp. **기준 톤으로 듣기** (listen in the reference tone) applies the earlier amp and pedals to the new tone. **초기 연주** (early performance) is the recording from before the amp was changed.

Even without the earlier recordings, the [guitar tone comparison example](../../docs/composition/rock-guitar.en.md#comparing-again-with-the-same-performance) lets you change only the tone of the same performance. Listen for whether the grain of the string remains after the pick has touched it.

Good places to compare are 19.5 s and 78.7 s in the J-rock song and 22.5 s and 52.5 s in the Britrock song. Harmonics of the Shinyguitar were mixed in so that they follow the pitch of the SG recording, along with the brush of the pick and the contact of the muted neighboring strings. In the J-rock song, `pickup_texture` was 0.97 on long high notes and 0.59 on connecting notes. In the Britrock song, friction stuck out on long notes, so they were lowered to 0.86 and 0.52.

### Comparing bends and vibrato

Between **긴 음 수정 전** (before the long-note change) and **음색 수정 전** (before the tone change), you can hear how the bends and vibrato changed. The measurements below come from these two recordings.

- At **78.7 s of the J-rock song**, C is pushed up to D, and about 0.59 s later the string is let down again to C. Comparing the lead from 100–200 ms after the note was struck with its last 100 ms, the average level (RMS) drops by 0.3 dB before the change and by 8.4 dB after it.
- At **22.5 s of the Britrock song**, the lead slides up string 1 from fret 9 to 12, then comes down to fret 9 while getting quieter. At **52.5 s**, the same E is reached by pushing fret 9 up three semitones, and the string is let down to C♯.

To hear other bends on the comparison page, press **벤딩 전부터** (from before the bend).

- The solo starts at **64 s of the J-rock song**. In bar 51, the draft that pushed up a whole tone came down to F when released, and the next F♯ had to be fretted again. Changed to a semitone, it goes from F♯ up to G and returns to F♯, which is the next note. It shakes briefly from 239 ms after the string is pushed, and the E that follows is taken with a pull-off.
- Listen to two bars from **60 s of the Britrock song**. The E of bar 34 is pushed up to F♯ and shaken from 297 ms later, slower and wider than in the J-rock song. When it returns to the original note, the pick does not touch the string again. In the intro, palm mutes and ghost notes were mixed into the short guitar answers.

The [first solo](../guitar/first.json) and the [legato solo](../../synthdive/pick_band.py) used for the comparison can be heard again with `python3 -m examples.guitar.render --take all`. As in the first solo, long notes mix the contact of the pick and the sound of the hand letting go over the SG recording. When short answers were treated the same way, the picking was buried, so short single notes keep the bright picking recordings. After the overdrive was taken off the lead, the difference in strength between short and long notes was easier to hear.

### Guitar tones compared on the same performance

**기준 톤** (reference tone) and **새 기타 톤** (new guitar tone) differ only in the effect chain of the electric guitar on the same score. If you isolate the guitar and press the same button again to return to the full band, the playback position is kept. When you listen to a part alone, the reverb of the part itself stays and the shared room is turned off. The settings below were chosen by listening to this performance.

| Guitar and reference mix | Why it was changed, and the settings |
| --- | --- |
| J-pop clean guitar (`jpop-rhythm.wav`) · reference mix (`jpop-studio.wav`) | The guitar stood in front the moment the piano came in. The amp gain was lowered from 3.1 in the draft to 2.1, with a short room. In the second bar of the intro, the guitar stops first. With the piano alone, the two versions are the same. |
| Britpop rhythm guitar (`britpop-rhythm.wav`) · reference mix (`britpop-studio.wav`) | The acoustic strumming stays on the left, and the electric guitar on the right has a slow chorus. The low power chords were made softer so that the upper chord rings longer. |
| J-rock rhythm guitar (`jrock-rhythm.wav`) · reference mix (`jrock-studio.wav`) | The gain of the closed-back 4×12 rhythm was lowered from 34 to 19 so that the space between downstrokes can be heard. The lead uses the studio amp of the first solo at gain 24, with a short 22 ms reflection and a dotted-eighth delay. |
| Britrock rhythm guitar (`britrock-rhythm.wav`) · reference mix (`britrock-studio.wav`) | The gain of the 2×12 rhythm went from 22 down to 15. The lead was changed to the studio amp at gain 23, and the chorus was removed so that the note does not waver before the vibrato starts. |

### The scores and earlier listening records

In the [pop scores](../../synthdive/pop_forms.py) and the [rock scores](../../synthdive/rock_forms.py), one row is one bar. Lengths are in sixteenth notes. The [test code](../../tests/test_forms.py) moves the starting point one bar at a time and compares the chord roots and the main melody intervals of four bars separately. Even ignoring transposition, chord inversions and differences in rhythm, no four bars are the same between the four songs. The chorus within a song was repeated on purpose.

In the previous J-rock song, the lead guitar started a new note in all 64 bars. In this one, the lead strikes no new note in 13 bars. The gaps between the last drum hit before each of the three choruses and the first beat of the chorus are, in order, one and a half beats, one sixteenth note and one beat. The three fills were each written separately so that this difference can be heard.

<a id="브릿락과-제이락-리드-기타"></a>
**직전 곡** (previous song) appears only when the r7 recordings are there. Still earlier drafts remain under **이전 곡** (earlier song). Open **이전 곡** for Britrock (`britrock-v1.wav`) or **첫 시안** (first draft) for J-rock (`jrock-v1.wav`), and you can compare only the playing with **앰프 · 기존 연주** (amp, existing performance) and **앰프 · 새 연주** (amp, new performance). When you change to another song, the playback position goes back to the beginning.

When you distribute the songs, check the credits next to the WAVs: J-pop (`jpop.credits.txt`), Britpop (`britpop.credits.txt`), J-rock (`jrock.credits.txt`) and Britrock (`britrock.credits.txt`).

## Comparing electric guitar tones

13 presets use the electric guitar amp by default. For the guitar presets other than the four songs above, press **이전 톤** (earlier tone) and **앰프 기본음** (amp default) to compare. The earlier tone follows the drive that was applied to each note and the earlier part settings. Scores you have already saved keep their settings.

- In Pick Solo (`pick_solo.wav`) and its earlier tone (`pick_solo-before.wav`), compare the first slide and the high bend in bar 5. Change to Pick Band (`pick_band.wav`) to check the rhythm guitars, bass and drums separately.
- In Electric (`electric.wav`) and its earlier tone (`electric-before.wav`), listen for how well the sound carries on when the fret changes. The D of bar 23 falls to C♯ over A7.
- Blues (`blues.wav`) uses a short delay, Afterglow (`afterglow.wav`) low gain and chorus, and Pocket (`pocket.wav`) a short room. The [settings of each tone](../../docs/reference.en.md#electric-guitar-pedals-and-legato) can be swapped for each part in the score.

## Comparing sections

| Piece | Where it differs from the first theme |
| --- | --- |
| EDM (`edm.wav`) · score (`edm.json`) | The drop of 30 s is gone from 45 s. The vocal that comes three times from 60 s, every two beats, enters the chorus again together with the kick at 67.5 s. |
| Future Bass (`future_bass.wav`) · score (`future_bass.json`) | The first drop comes at 19.2 s, the chopped-out vocal at 32 s and a long melody at 38.4 s. The drop that returns at 57.6 s closes from D7 to Gm. |
| Bastion (`bastion.wav`) · strings (`chamber.wav`) · winds (`windswept.wav`) · clock tower (`clocktower.wav`) | Remember the motif of bars 1–4. The accompaniment rests from bar 17, and the first melody returns in bar 25. In Bastion, the oboe leads from 33.1 s, and the brass and strings from 49.7 s. |
| Jazz (`jazz.wav`) | In Dm9–G13–Cmaj9, the two inner notes of the piano go F, C → F, B → E, B. In the bridge, Gm7–C7–Fmaj7 changes the point of arrival. [Berklee's lesson on guide tones and comping](https://online.berklee.edu/courses/berklee-keyboard-method) was consulted. |
| Blues (`blues.wav`) | Within 12 bars, the question of the first four is changed over IV and answered in the last four. From 30 s, in the first four bars of the piano solo, the backing plays only the first beat, and at 60 s the guitar returns. The [blues composition exercise of Open Music Theory](https://viva.pressbooks.pub/app/uploads/sites/12/2025/02/COMP-blues-audio-option.pdf) was consulted. |
| Drift (`drift.wav`) · Waterlily (`waterlily.wav`) · Afterglow (`afterglow.wav`) | Find the same phrase in bars 5 and 21. The last four bars leave the tension of moving on to the next opening. |
| Nocturne (`nocturne.wav`) · Grove (`grove.wav`) · Piano Study (`piano_study.wav`) | From bar 9, compare the triplets of the piano's left hand and the harp with the offbeats of the pedaled piano. |
| Legato (`legato.wav`) · Electric (`electric.wav`) · Trail (`trail.wav`) | In the two guitar pieces, neighboring notes are joined on a string plucked once. Trail rests the drums in bar 17 and leaves the pizzicato. |
| Raindrops (`raindrops.wav`) · Boardwalk (`boardwalk.wav`) · Plaza (`plaza.wav`) · Lanterns (`lanterns.wav`) | In bars 13–16, compare the 3-against-4 rhythm, the question and answer of the hand percussion, and the 3–2 clave over two bars. |
| Pocket (`pocket.wav`) · Backbeat (`backbeat.wav`) | Only the drums change over the same slap bass and guitar. Listen to the ghost notes in the break where the guitar rests. |
| Pursuit (`pursuit.wav`) · FM Drive (`fm_drive.wav`) · Overdrive (`overdrive.wav`) | Four bars after the chorus are left empty, and it builds from bar 21. Just before returning on the strong beat of bar 25, there is a syncopation. |
| Pick Riff (`pick_riff.wav`) · Pick Band (`pick_band.wav`) · Pick Solo (`pick_solo.wav`) | Double tracking, then bass and drums, then an independent lead are added to the same riff. The last four bars change to C–Am–B7–Em. |
| Nightbus (`nightbus.wav`) · Blue Hour (`blue_hour.wav`) | In the solo from bar 9, contrast the saxophone with the FM keys. The band thins out from bar 17 and returns to the first theme in bar 25. |

For the strings and winds, check the credits next to the WAVs: strings (`chamber.credits.txt`) and winds (`windswept.credits.txt`). To make only one piece again, write it to a separate path like this.

```sh
python3 -m synthdive bgm jrock -o output/jrock.wav --score-out output/jrock.json
python3 -m synthdive bgm edm --bars 8 -o output/edm-clip.wav
```
