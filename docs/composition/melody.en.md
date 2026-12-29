**English** · [한국어](melody.md)

# Writing melodies and chord progressions directly

[Composition guide](README.en.md) · [Score of Window Seat](../../examples/window_seat/score.py) · [Record of what was heard and revised](../../examples/window_seat/context.json) (in Korean)

The first thing an agent decides in a new piece is **where to make the listener expect a sound, and how to answer that expectation**. If the request says "make it sophisticated," translate it into a musical moment that suits the scene. For someone sitting by a window waiting for a person, you could write the moment when the same words are spoken a second time in the same voice, but the feeling underneath has changed.

<a id="forms"></a>
## Writing several pieces with the same mood and instruments

**Decide the meter, tempo and form afresh for each independent piece.** If the request is "calm waiting, one piano," the pieces share those two conditions. Calm can be expressed with long rests. It can also be expressed by touching the keys lightly over a fast beat while the chords are held for a long time. When you add one piece at a time to the same work, compare it with the ones you wrote before.

Before writing notes in earnest, sketch one line for each piece: **which beat is heard, where the flow changes, and how it leads back to the start**.

1. **Meter and accents**: tap out the first phrase with your hand. Decide how many large beats you feel, where to hold and where to rest. Even on the same instrument, the low notes can lead the beat, or the high notes can briefly split the space between beats.
2. **Tempo and perceived speed**: set the BPM at the speed where that phrase sounds natural. Write out how often the bass moves, which beats the accompaniment leaves empty, and when the chords change. Even at a different BPM, two pieces can sound like the same walk if the actual time between accents is similar.
3. **Form and length**: decide how many bars make one breath, when the highest or quietest point comes, and whether the first motif returns within one pass. Sketch it through to how the last note prepares the next first beat, then write each piece's melody and chord progression to fit that flow.

A meter, tempo or length set by the user and the game's synchronization conditions come first. If **only the length is fixed, at 24 seconds**, for example, you could write 6 bars of 4/4 at 60 BPM or 12 bars of 3/4 at 90 BPM. For pieces that will be layered on the same timeline, match the beats and harmonic positions that need to line up, and vary the accents, the rests, the instrument that carries the melody and the order of the answers within that frame.

### Three kinds of waiting, written for one piano

The [first three loops](../../examples/window_seat/three.md) (in Korean) of Window Seat had different melodies and progressions, but all of them were in 6/8 at 80 BPM and 10 bars long. After [feedback](../../examples/window_seat/context.json) that the three still sounded alike, they were rewritten as follows. The meters and forms below are examples chosen for this scene.

| Piece | Meter · BPM · length | The beat you hear first | How one pass unfolds |
| --- | --- | --- | --- |
| Empty Chair | 4/4 · 54 · 40 seconds | A low melody comes first and the chords enter late. | 3+4+2 bars. It climbs from the left hand to the right, then sinks low again in the last two bars. |
| Escapement | 5/8 · 100 · 27 seconds | High notes mark five eighths, grouped 3+2. | 18 bars. The grouping flips to 2+3 in bar 7 and the clock stops in bars 11–12. It starts moving again, then sheds notes at the end. |
| Last Waltz | 3/4 · 135 · 32 seconds | Two light chords answer each low note. | A–B–A′ in 8+8+8 bars. The waltz accompaniment disappears in the minor middle section, and the first theme returns over a different bass. |

Run `python3 -m examples.window_seat.forms` from the repository root and check the result against [the three pieces and their bar-by-bar chord charts](../../examples/window_seat/forms.md) (in Korean). The [source of the scores](../../examples/window_seat/forms.py) groups the notes of both hands by bar. SynthDive counts `bpm` and `length` in quarter notes, so 18 bars of 5/8 are `length = 18 × 2.5 = 45`.

**Listen in two rounds.** First hide the titles and tap along with the accents and rests of the first phrase. Then listen to each piece for more than one pass, and check how the transitions and loop boundaries differ and whether the mood of the same scene remains. If the first beats differ but the accompaniment thickens and the theme returns at the same place every time, empty that place in one of the pieces, or run straight on into the next phrase.

## 1. Find the phrase to remember by ear

- **Mark what is already fixed.** Put the melody the user gave you, the themes that must return within the work, and the strong beats and harmonic positions that need synchronizing into the score first. Compose what is left empty.
- **Write the lead's one line.** Write actual pitches and lengths, from the rest before the first sound to the place where it breathes in again. It is fine to speak the line first to decide where the accents go. If a riff drives the piece, that one line may belong to the bass or the rhythm guitar.
- **Test the most memorable moment.** Do the accents and rests survive if you flatten every pitch to one note? Does it make you wait for the next note with the accompaniment off? If the rhythm is already strong, you can repeat the same note. If a leap matters but its top note has already been used several times before it, take one of those out.
- **Give it a reason to come back.** Choose what to keep unchanged from the first phrase. After the same opening, you can leave out the answer, pass straight through a note you lingered on before, or finish what was cut short earlier. If the return is hard to recognize, undo one of the changes.

Starting from chords is fine too. If there is a chord that sits well under your hands, choose one note that keeps sounding inside it and sing that note on into the next bar. Let where it feels settled and where it feels uneasy decide the rhythm of the melody.

## 2. Build the progression under the melody

First mark **the point where you want the harmony to arrive**. Go back to just before it and write only two lines, the melody and the bass. Then add the inner notes one voice at a time. If you wrote chord symbols, check which octave each note actually sounds in, and when.

Suppose the melody comes down from E to D. Decide first what should happen on the D. These are paths you could consider while writing Window Seat:

- **Land now.** Put A7 under the E, and move the bass to D at the moment the D sounds. This may suit a scene where the talking is done and the screen closes.
- **Wait longer for the answer.** Put B♭ in the bass under the E, and leave it there even when the melody comes down to D. Only in the next bar do the two part, the bass going to A and the melody to a high A. This is the path chosen in bars 6–7 of the piece.

Either way, start again from the bar before and listen. To make the B♭ of the second path feel less sudden, a B was placed ahead of it in bar 5. One later note can send you back to rewrite an earlier bar like this.

| The problem you hear | A revision to try in the score | How to judge whether to keep it |
| --- | --- | --- |
| The melody keeps stepping through the root, third and fifth of the chord in order | Hold one important note through into the next chord. While it holds, try moving only the bass first. | Does it still sound like one breath across the bar line? |
| The bass and the melody land together on the first beat of every bar | Change the chord only after the melody has rested, or let the melody announce the next chord first. | Is there still an accent on the words you most want to stress? |
| The chord names changed, but the progression feels sluggish | Play only the bottom and top notes of each chord in sequence. Keep common tones close by, decide the destination of the one voice that will move, and choose the inversions again. | Can you feel where it is going from the bass alone? |
| An unfamiliar chord sticks out | Keep a note held over from just before it, or place the change on the way to a note of the next chord. Listen to a version without that note as well. | Can you hear which note creates the tension, and where it resolves or stays? |
| Every piece ends in a similar way | Compare the last two bars with earlier pieces in the same game. This time, hold the final note while the accompaniment withdraws first, or let the next first note give the answer. | Does it signal an ending every time, even though the scene goes on? |

You do not need all of these in one piece. In a stealth loop, for example, the stubborn repetition of the low notes may itself be what matters. In that case keep the harmony and fix one short rest just before the player is spotted. In a bright dance tune with simple chords, the way the bass enters just off the kick may be what gives the piece its character.

## 3. Revise once by ear before arranging

1. Pick **the one phrase** that is flattest or most overdone. To narrow down the cause, listen with the bars around it included, in this order: the melody alone, the melody with the bass, then with the inner notes added.
2. If you suspect the melody, leave the accompaniment alone and rewrite the notes and rests. If you suspect the progression, preserve the pitches, timing and lengths of the melody and rewrite the bass and chords. Compare with the same timbre, the same speed and a similar loudness, and keep the original phrase if the new one is less convincing.
3. Go through one whole pass to check that an earlier choice does not weaken the effect of a later part. Listen to the last bar and the first bar as one phrase too. [Record](feedback.en.md) the reason for each choice together with its bar. Keep the draft chosen by the agent distinct from the version approved by the user.

Compare only as much as you need to judge one difference. The four scores below are examples that show a way of working. Do not use their length, meter, harmonic language or number of comparison versions as defaults for other pieces.

## The notes that actually changed in Window Seat

Run `python3 -m examples.window_seat.score` from the repository root. All four versions are for one piano in 6/8, at 80 BPM counted in quarter notes. One pass of ten bars takes 22.5 seconds. In the [source of the scores](../../examples/window_seat/score.py), each row is one bar. Each melody note is written as its position in eighths from the start of the bar, then its length, note name and velocity. The accompaniment lists the bass and three inner notes from low to high.

The command writes the four versions below to `examples/window_seat/output/`. Rendered files are not kept in the repository, so the names here are not links. The finished draft can also be heard on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen).

| | First accompaniment | Rewritten accompaniment |
| --- | --- | --- |
| First melody | First draft: `first.wav` | Only the harmony revised: `harmony.wav` |
| Rewritten melody | Only the melody revised: `melody.wav` | Draft that combines the two: `window-seat.wav` |

**When revising the melody**, the A–B–F♯–E of the first bar was left as it was. The first draft played the first note together with the bass and struck the E again on the first beat of the next bar. The revision starts with an eighth rest, so the leap from B to F♯ falls on the second large beat of the 6/8 bar. The last E is played once and held into the next bar. Where it used to be struck again, you now hear the accompaniment change.

**When revising the harmony**, the same melody in bars 1 and 5 was set over different bass notes. The F♯ in bar 1 is the third of a D major chord, and the F♯ in bar 5 is the major seventh over a G major chord. While the last E of bar 5 is held, the two Bs of the accompaniment drop to B♭ in bar 6. The G and the D stay where they are. The E is heard as the sixth of Gm6, then comes down to D.

| Bar | Bass | Three inner notes | The change to follow by ear |
| --- | --- | --- | --- |
| 5 · 9 seconds | B2 | G3 B3 D4 | The first phrase returns. |
| 6 · 11.25 seconds | B♭2 | G3 B♭3 D4 | The expression of the chord changes without the high E being struck again. |
| 7 · 13.5 seconds | A2 | F♯3 A3 D4 | While the bass descends, the melody leaps to A, the highest note of the piece. |
| 8 · 15.75 seconds | G♯2 | E3 G♯3 D4 | The melody also comes down from its height and reaches D. |
| 9 · 18 seconds | G2 | E3 G3 D4 | The D stays in the inner voice, and the first rhythm is answered in a low register. |

**When revising the ending**, the high A in bar 7 stuck out too much, so its velocity was lowered from 77 to 70 and a short G was added before it comes down to F♯. In bar 10 the melody stops on E. In the next pass the low D enters first, and the familiar A returns a moment later.
