**English** · [한국어](three.md)

# While waiting by the window

Three pieces written for one piano, the same as in [Window Seat](forms.en.md). They are in 6/8 at 80 BPM in quarter notes, and ten bars last 22.5 seconds. Each WAV repeats as a whole.

The WAVs are made by rendering and are not kept in the repository, so this page gives their paths from this folder instead of links. Make them from the repository root with `python3 -m examples.window_seat.three`.

| Piece | First phrase | On the second listen |
| --- | --- | --- |
| 01 Rainglass<br>`output/three/rainglass.wav` | Holds a high G, falls to D and goes straight to E♭. | At 13.5 s the same three notes return over a different bass. At 18 s they come down an octave. |
| 02 Folded Letter<br>`output/three/folded-letter.wav` | The bass enters first, and then E is struck lightly twice. | At 11.25 s the same E returns. This time it passes the place where it came down before and climbs to D. |
| 03 Lit Windows<br>`output/three/lit-windows.wav` | While the accompaniment divides a bar into two groups of three, the melody divides it into three groups of two. | At 4.5 s, when the melody stops on a high E, the inner voice climbs step by step below it. |

## Chords by bar

A shorthand for playing that collects the notes scattered over each bar. Passing notes are left out. An arrow is where the chord changes within a bar. The exact times and ranges are in each score.

| Bar | Start (s) | Rainglass | Folded Letter | Lit Windows |
| --- | ---: | --- | --- | --- |
| 1 | 0 | E♭maj9 | Am9 | Amaj9 |
| 2 | 2.25 | A♭maj9/E♭ | Dm9 | C♯m9 |
| 3 | 4.5 | B♭/E♭ | G9sus4 → G13 | Cmaj9 |
| 4 | 6.75 | Cm9 | Cmaj9 | Cmaj9 → D6/9 |
| 5 | 9 | F9 | E7sus4(♭9) → E7 | Emaj9 |
| 6 | 11.25 | B♭7sus4 → B♭7 | Fmaj9 | F♯13 |
| 7 | 13.5 | A♭maj9 | Bm7♭5 → E7(♭9) | Bm9 |
| 8 | 15.75 | D♭13 | Am9/C | Dmaj9/F♯ |
| 9 | 18 | E♭6/G | B♭maj7(♯11) | Dmaj13 |
| 10 | 20.25 | Fm7 → B♭9 | E7(♭9) | E7sus4 → E6 |

Run `python3 -m examples.window_seat.three` from the repository root, and scores and WAVs appear in `output/three/`. In the JSON, `melody` is the main melody, `inner` the inner voice and `bass` the bass. If you play the MIDI on another piano, the tone and reverb can differ.
