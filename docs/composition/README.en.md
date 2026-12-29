**English** · [한국어](README.md)

# Game music composition guide

When the request is "a bright, lively village," start by asking **who is moving, and who is allowed to rest**. The market crowd can be busy while the player reads dialogue at an easy pace. That kind of liveliness may come across better when a clarinet gives a short answer while the flute takes a breath than from a bass line that never stops running.

| What you are doing now | Where to look |
| --- | --- |
| Adding BGM or a sound effect to a game that already has some | [Keeping sounds and actions consistent within a project](project-audio.en.md) → that game's `audio-context.json` |
| Taking a request for the first time | The context check below → [Examples by place and play state](scenes.en.md) |
| Writing a new piece, or refining a melody and progression | [Writing melodies and chord progressions directly](melody.en.md) · [A score that compares versions on one piano](../../examples/window_seat/score.py) |
| Writing several pieces with the same mood and instruments | [Designing a different meter, tempo and form for each](melody.en.md#forms) · [How three loops unfold, with chord charts](../../examples/window_seat/forms.md) (in Korean) |
| Using single notes or a short solo from OpenAI Sound | [From choosing samples to arranging a theme for each scene](openai-sound.md) (in Korean) |
| The background music sounds like a short performance | [Song form, tension and release](#form) → [Comparison of 35 arrangements](../../examples/song_form/README.md) (in Korean) |
| Long high notes on a rock guitar sound electronic | [Comparing fingering, bends and tone separately](rock-guitar.md) (in Korean) |
| You got a reaction such as "it feels stifling" or "it is too hurried" | [Listening comparisons and feedback records](feedback.en.md) → the earlier score for the same scene |
| Picking the work up in a later session | The game project's `context.json` → [How to resume](feedback.en.md#resume) |
| Writing the score | [Parts and effects](../reference.md#파트-프리셋) · [Score rules](../reference.md#악보-규칙) · [CLI](../reference.md#에이전트-연동) (in Korean) |

## 1. Find the experience behind the words

The starting point is that [people cannot explain their own cognition accurately](https://velog.io/@zaffre/인간은-인지를-정확하게-설명하지-못한다) (in Korean). Some conditions go unsaid because they are too familiar to mention. Others can only be decided after hearing a draft. Telling the two apart means you will rarely have to ask the user to diagnose a cause.

Consider **how far a shared convention reaches**. When people hear similar sounds in similar situations again and again, they come to expect even what they will be able to do next. Check who the listeners sharing that expectation are.

- **Perception and culture**: in a [listening experiment across two cultures by Egermann et al.](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2014.01341/full), some arousal responses were similar in both groups, but ratings of pleasantness and unpleasantness differed. Judge "it gives me energy" and "it makes me feel good" separately, and do not extend the results of two groups to every listener.
- **Genre experience**: someone used to RPGs in which the fighting stops and healing and trading open up may expect safety from a melody that closes firmly. If the danger continues, as it does in a horror game's shop, decide how much of that promise to make.
- **What this work has taught**: if a bell has always announced an enemy in this game, it is hard to use the same sound as an ornament in a snowfield. Conversely, a short rhythm the player has learned, such as a village's greeting, can keep the place recognizable even after it is in ruins.
- **One person's reaction**: if someone says a melody is distracting during dialogue, apply that to the dialogue scene first. When you carry it to another scene or another game, keep it as a hypothesis to check.

Take **going from the field into battle**. In a classic RPG where you pick commands, a [battle intro that cuts off the exploration music](https://online.ucpress.edu/jsmg/article/2/2/1/116914/Sounding-the-GrindMusicospatial-Stasis-in-JRPG) may suit a screen change that says "now choose a command." In an action game where walking and fighting share the same terrain, there is also the option of [moving into a combat state of the same piece](https://iwataasks.nintendo.com/interviews/3ds/zelda-ocarina-of-time/0/0/). Apply the first approach to the second kind of game and the journey may break off every time the player brushes past a single enemy. If you know which games the user is familiar with, look first for the **conditions** under which the music changed in them.

### What to check before composing, in order

1. **The current request**: note the original wording, what must stay and what to avoid, and the delivery format and length. If it is a revision, find out which version the user heard and whether they pointed to a particular passage.
2. **The game and earlier decisions**: look at video or screenshots of the scene, the map and quest, the actual conditions for combat and dialogue, the music just before and after, and the approved drafts and sound effects of the same work. Separate what you have confirmed from what you are guessing.
3. **One sentence about the player**: turn "the dungeon is mysterious" into something concrete, such as "someone who has just finished a fight can study the mural for a long time while staying wary of the next door." Write down both what they feel and which actions they do not have to rush.
4. **The conventions of the scene**: choose cues from them. In the [tables by situation](scenes.en.md), find the current action first, then add place, period and weather. For a village under attack, put the pulse of battle first and keep the outline of the village melody.
5. **Open choices**: draft one interpretation first. Ask only when a condition that would change the result a great deal is missing from the material too, and ask in everyday language, for example "Is it safe to stop and look at the map in this forest?" For a choice of timbre that is easy to undo, let the user listen instead.

### Questions that split one adjective in two

| Request | Two possible scenes | What to write differently first |
| --- | --- | --- |
| A majestic field | I feel like a hero / the world is so big that I feel small | Compare the same theme on full brass up front and on a solo horn far away |
| A scary dungeon | An enemy is approaching / it is unsettling because nothing is there | Over the same low note, add a regular pulse or leave it empty |
| An exciting battle | Attacks feel satisfying / I am barely holding on | At the same speed, gather the accents on the landing beat or pull them just ahead of it |
| A sad victory | The fight is over / the price was too high | After the victory cue, choose whose melody returns: the hero's or the lost companion's |

## 2. Turn the scene into a score

First decide **which cues will make the scene recognizable** and **what to write differently in each piece**. Across village → field → battle → return, for example, you can preserve the rhythm that makes the place memorable and change how the bass moves according to how much the player can rest. In a score, an instrument is named with `voice` and a built-in ensemble with `part`.

**When you are asked for several independent pieces**, [give each one its own meter, tempo and form](melody.en.md#forms), even if the mood and instruments are the same. Decide which instrument leads the beat in each piece and when the flow changes, and only then choose the number of bars and the accompaniment pattern. Conditions set by the user and the game's synchronization requirements come first.

| Structure you need | Example in the repository | What to watch for when applying it |
| --- | --- | --- |
| A field theme heard for a long time | Theme, variation, middle section and return in [tabi.py](../../tabi.py) | Different instruments take the same melody. Leaving the repeating accompaniment out of the middle section creates a place to rest. |
| A short intro and a sustained battle | `intro()` and `compose()` in [ikusa.py](../../ikusa.py) | The intro plays only once. The example starts the loop at `INTRO_SECONDS`, which comes before the end of the file because the file includes the reverb tail. |
| A long, calm stay | The 6/8 meter and variations in [minamo.py](../../minamo.py) | In BGM you write yourself, time is counted in quarter notes. One bar of 6/8 is `length` 3. |
| Turning a reaction into an arrangement | The opening comment of [kaze.py](../../kaze.py), and [hare.py](../../hare.py) | Two pieces that differ in many ways are useful for exploring a direction. It is hard to conclude that any one element caused the reaction. |

<a id="melody"></a>
### Writing melodies and chord progressions directly

A new piece starts with [writing one phrase yourself, listening and revising](melody.en.md). Take one sound worth remembering from the scene and write it down as actual notes and rests. Decide where the bass will land, and what the melody will be doing at the moment the chord changes. After adding the inner voices, fix one side of any phrase that has a problem and rewrite the other.

If the piece resembles a neighboring one in the same game, strip away the timbre and compare the first rest, the direction of the leaps, the position of the peak, the path of the bass and the timing of the chord changes. Keep repetition that serves a character's theme or the gameplay. In [Window Seat](../../examples/window_seat/score.py), the notes underneath changed when the same four notes came back.

Run `python3 -m synthdive list` from the repository root to see the voices, articulations, part ranges and drum names. If the request is to edit an existing preset, you can start from the score saved with `--score-out`.

<a id="form"></a>
### Song form, tension and release

For BGM as long as a full song, first write down in bars **where the theme is first heard, where it is missed, and where it is recognized**. If the user asked for something short, or the player only stays briefly, a question and an answer can fit within one phrase. Changing only the seed or the number of repeats solves neither.

1. Write the **theme and its answer** first. Check that you can hum two bars of it. Try taking the last note that the first phrase left open and resolving it over a different bass in the next phrase.
2. For the **contrasting section**, decide what will differ: the rhythm, the harmonic destination, or the instrument that carries the melody. Check separately that the melody still feels changed with the drums off, and that the accompaniment still has a direction with the melody off.
3. In the **return**, keep the rhythm or the intervals of the first motif and write a new answer and close. Decide whether to go from the final cadence straight back to the start, or to add a turnaround that prepares the first note of the next pass. If a battle is still going on, make sure it does not sound like the actual victory cue.
4. Check **single notes and single beats** by the same principle. With the accompaniment on, listen for where they clash and which note or beat resolves them. If you keep avoiding the strong beat, have several instruments land together on the first beat of the chorus. Count backward from the return to find any instrument that comes in earlier than expected.

| What to check in the score | Where it is in [this example](../../examples/song_form/README.md) (in Korean) |
| --- | --- |
| A suspension holds a note prepared in one chord through into the next, played as one sustained note, and resolves down by step. | In bar 25 of `edm`, the A holds one more beat over E7 before moving to G♯. In `future_bass`, the B♭ falls to A over F7. In `jpop`, the E of bar 15 resolves to D♯ on the second beat of B7 in bar 16. |
| An appoggiatura leaps onto a strong beat, clashes, and leaves by step. A passing tone fills the gap between two chord tones. | Over Gm in bar 3 of `bastion`, the horn leaps from C to A and resolves to G. The D–E–F of the first bar passes briefly through the E in the middle. |
| Syncopation starts on a weak position and crosses the next strong beat. When you layer different subdivisions, decide the beat where they meet again. | In bars 25–26 of `britrock`, the snare divides two beats into three, and from bar 27 it divides one beat into three. The last beat of bar 28 is a rest. From bar 33 of `edm`, three vocal notes spread evenly across two beats. |
| If you leave an instrument out, the same melody sounds different when it comes back. | In bar 52 of `jrock` only the drums play, and the chorus returns in bar 53. In bars 17–20 of `pick_solo` the lead rests, and from bar 21 it joins the rhythm guitar an octave higher. Bars 13–16 of `raindrops` set the two hands three against four. |

These examples apply an [exercise in adding nonchord tones](https://musictheory.pugetsound.edu/mt21c/AddingNonChordTones.html). In jazz that keeps sevenths and ninths as chord color, or in blues that lets a blue note linger, not every friction needs to resolve at once. Do not fix the song form from the genre name alone. Try one thing that suits the scene from the [points of comparison by genre](../../examples/song_form/README.md) (in Korean).

### How four pop and rock songs were kept distinct

- **Each song starts from a different instrument.** In the J-pop song, the piano resolves a suspension and answers twice after a short rest. In the Britpop song, the guitar and piano trade the melody while an acoustic guitar keeps the rhythm. In the J-rock song, the drums announce the chorus. In the Brit-rock song, the guitar and bass split a rhythm between them and then hit it together in the chorus. Listen to the [first and last choruses](../../examples/song_form/README.md#band) (in Korean) and check which instrument makes each song recognizable.
- **Between different songs, look for what they share even after a key change.** `test_four_independent_band_songs` in the [comparison test for the four songs](../../tests/test_forms.py) reads four bars at a time and moves along one bar at a time. It compares the root movement of the chords relative to the first root, and the intervals of the melody relative to its first note. That also catches a progression in which only the inversion or the chord color has changed. The test ignores rhythm and timbre, so listen for yourself to phrases that sound alike even when their four bars differ.
- **Within one song, leave something to remember.** In all four songs, the first four bars of the chorus stay the same when it returns and the answer that follows changes. If the first beat lacks force, try pulling the last hit of the fill before it earlier. If the gap is too large, try holding a single instrument's note over into the next bar.

### Playback and transitions

- **Looping background music** is written as `kind: bgm`. Time is in beats, and the length in seconds is `length × 60 / bpm`. Sound that runs past the end of the file is folded into the start. Set the game to loop the entire WAV.
- **One-shot cues** are written as `kind: sfx`, without `bpm`. Time is in seconds. Leave room in `length` for the release of the last note and the reverb. When you deliver an intro and a loop separately, record the start time of the loop as well.
- **To switch on a shared timeline**, match the meter, frame count and harmonic positions of the exploration, alert and battle versions. If you layer one file per instrument, peak normalization of each file can change the original balance, so check the sum. [Parts](../reference.md#파트-프리셋) (in Korean) layer instruments at render time.
- **To choose the next section**, define the entry, sustain and exit sections and the beats where a switch may happen. As in [Winifred Phillips's examples of horizontal resequencing](https://www.gamedeveloper.com/audio/horizontal-resequencing-and-dynamic-transitions-for-game-music-composers-from-spyder-to-sackboy-gdc-2021-), write each ending with the section it leads to in mind. Cues that must be heard at once, such as being spotted, winning or losing, should not have to wait for a long phrase to finish.

SynthDive renders files. Detecting game state, timing transitions, playing files together and crossfading are implemented on the game side. A project is currently limited to 120 seconds, and to 4,096 events after parts are expanded. Keep notes and conditions in the [context file](feedback.en.md).

## 3. Verify it in the scene

- **On first entry**, can the player guess correctly what they can do now? Separate the impression from listening without the screen from the judgment with the music on the screen.
- **While staying**, listen to two or more passes, and try reading dialogue or picking out an attack warning. For short battles, listen to the opening alone several times. Check the loop boundary by ear as well.
- **On leaving and returning**, does it hold up when that happens sooner than expected? See whether a wrong signal lingers when a battle ends quickly or an alert is lifted.
- If there is no actual game or listening feedback, mark that check as open. [Record the versions and the feedback, and carry them into the next draft](feedback.en.md).
