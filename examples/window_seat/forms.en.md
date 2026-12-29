**English** · [한국어](forms.md)

# Window Seat · three ways of waiting

Three independent loops written for one piano. Each WAV repeats from beginning to end. All BPM values count quarter notes. The chord tables collect the notes that sound over a bar. An arrow is a chord change within a bar, and where the chord is ambiguous, the actual notes are in brackets.

The WAVs are made by rendering and are not kept in the repository, so this page gives their paths from this folder instead of links. The command that makes them is in [Files to play](#files-to-play).

## 01 Empty Chair · 4/4 · 54 BPM · 40 seconds

`output/forms/empty-chair.wav`

At first, F–E♭–A♭ in the left hand speaks up. From 13.3 s the right hand answers an octave higher. At 22.2 s, as the bass falls from G♭ to E, the melody climbs to C♯, its highest note. At 31.1 s it comes back down to the left hand, and two bars later it runs on into the beginning.

| Bars | Course | Progression by bar |
| --- | --- | --- |
| 1–3 | Low melody | D♭add9/F ｜ G♭maj7/B♭ → Cø7 ｜ D♭maj9 → F7/A |
| 4–7 | To the right hand | B♭m7 ｜ A♭7sus4 → A♭7 → G♭maj9 ｜ E6/9 ｜ E♭m9 → A♭9sus4 |
| 8–9 | To the left hand | B♭m7/A♭ → E♭m7/D♭ ｜ Fm7/E♭ → D♭maj7 |

## 02 Escapement · 5/8 · 100 BPM · 27 seconds

`output/forms/escapement.wav`

B–E–F♯ sounds briefly, high up. From 9 s, the grouping of the five eighth notes changes from 3+2 to 2+3. When the clock stops at 15 s, only four notes of the left hand remain. From 18 s the right hand fills even the empty beats, and in the last two bars it sounds only twice each.

| Bars | Course | Progression by bar |
| --- | --- | --- |
| 1–2 | High notes | (B–E–F♯) ｜ (A–F♯–D, bass B) |
| 3–6 | 3+2 | Em9 ｜ Bm7 ｜ Cmaj7(♯11) ｜ D |
| 7–10 | 2+3 | G6 ｜ A7 ｜ Bm ｜ (A and F♯ → G and C♯, E) |
| 11–12 | Stop | (F♯–A) ｜ (C♯–D, right hand F♯–B) |
| 13–16 | Back to 3+2 | Cmaj7(♯11) ｜ D ｜ Am11 ｜ B9(no3) |
| 17–18 | Twice each | Eadd9(no3) ｜ D5 |

## 03 Last Waltz · 3/4 · 135 BPM · 32 seconds

`output/forms/last-waltz.wav`

In the first eight bars, a low bass and two light chords lead the dance. From 10.7 s it leans toward F minor, and the left hand holds long notes while the right hand flows in eighth notes. At 21.3 s the first phrase returns. This time the bass climbs F–F♯–G and takes the melody to G, one step higher than at first. The final G–B♭ is a pickup into the C of the first bar.

| Bars | Course | Progression by bar |
| --- | --- | --- |
| 1–4 | A | F ｜ C7/E ｜ Dm7 ｜ A7/C♯ |
| 5–8 | | Dm ｜ G7/B ｜ C9sus4 ｜ C7 |
| 9–12 | B | Fm ｜ B♭m(add9) ｜ E♭7 ｜ A♭maj9 |
| 13–16 | | D♭maj9 ｜ Gø7 ｜ C7(♭9) ｜ C7 |
| 17–20 | A′ | F ｜ D7/F♯ ｜ Gm7 ｜ E♭maj9 |
| 21–24 | | F/C ｜ B♭maj7 → C7/B♭ ｜ F/A ｜ C7 |

## Files to play

The WAVs in the bundle are 48 kHz stereo. Connect the Right and Left tracks of the MIDI file to the same piano. With another sound source, the touch and reverb can differ. The start times and lengths in the JSON scores are in quarter notes. Run `python3 -m examples.window_seat.forms` from the root of the SynthDive repository to make the WAVs and JSON again.
