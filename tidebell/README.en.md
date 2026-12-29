**English** · [한국어](README.md)

# Tidebell

When the water goes out, stone paths appear between the islands. The village rings its bell five times whenever a path opens. Today a belfry that sank into the sea answered with the same sound.

[Sounds and decisions of the whole work](audio-context.json) (in Korean) · [Project audio guide](../docs/composition/project-audio.en.md)

**Where the audio is**: a clip of the first four themes plays on the [SynthDive site](https://zaffre001.github.io/synthdive/#listen). The WAV, HTML and JSON files under `output/` are made by rendering and are not kept in the repository, so this page gives their paths instead of links. Paths start from `tidebell/`. The commands in [Render it again and edit it](#render-it-again-and-edit-it) make all of them. The context records and the players' interfaces are in Korean.

## Six game sound effects

- `sfx/output/Tidebell-SFX.html`: play them yourself in a browser
- `sfx/output/01-actions.wav`: all the effects in a row, 9.5 seconds
- `sfx/output/02-in-game.wav`: mixed into the village and the regular battle, 32 seconds
- [How to use them in a game](sfx/README.md) (in Korean)

Menu move, select and cancel all start from the same wooden button. When an item is picked up, the village bell rings after the metal. An attack is the sound of a blade passing, and being hit is set apart by its weight at the moment of contact. Move, attack and hit come in three variations each, for a total of 12 files. The coin experiment below served as a reference when the item pickup was designed.

## When the bell rings, did I get a coin?

- `pickup/output/pickup-ab.wav`: a 15-second comparison
- `pickup/output/music-only.wav`: the same passage without the effects

The village and the regular battle play in the same order in the first and second 7.5 seconds. Compare when a coin seems to have been picked up in each scene. A, `pickup/output/pickup-A.wav`, rings the first two notes of the village bell briefly. B, `pickup/output/pickup-B.wav`, adds the sound of coins clinking in front. Both drafts are experiments. The existing main tracks and the round-trip transition were kept.

With the two first versions and the village score in place, `python3 -m tidebell.pickup_study` makes them again. [Conditions and listening record](pickup/context.json) · [Source code](pickup_study.py)

## Back to the village after a battle

- `skirmish/output/05-skirmish-to-village.wav`: the return alone, 17 seconds
- `skirmish/output/05-village-roundtrip-v01.wav`: village → battle → village, 32 seconds
- `skirmish/output/05-return-ab.wav`: a comparison with an immediate return
- `skirmish/output/Tidebell-roundtrip.html`: a player for switching by hand

In the round trip, the battle starts at **7.5 seconds**, after the first four bars of the village. At **22.5 seconds** the strings and low drums close the battle. When the guitar touches F♯, the harp and flute find the village's beat again. From **24.375 seconds** the flute in bar 5 of the village takes over. In the comparison, the first 15 seconds return immediately, and the following 16.875 seconds put this one bar between the same two passages.

In the player, press **마을 재생** (play the village), **전투 진입** (enter the battle) and **마을 복귀** (return to the village) to go back and forth as often as you like, at any moment. When a battle starts, the player remembers the four-bar phrase that would have come next in the village theme. It returns to that phrase even if the battle lasts a long time. The first bar comes back only when the theme passes its last phrase and completes a loop.

### Playing the return transition in a game

1. Take the position in the village that meets the first beat of the battle, and choose the start of the nearest four-bar phrase at or after that point. For bars 5 and 17 of the village use the flute, `skirmish/output/05-return-flute.wav`. For bars 1, 9, 13, 21, 25 and 29 use the clarinet, `skirmish/output/05-return-clarinet.wav`. Play only one of them each time.
2. When a request to end the battle arrives, take the large beats, which are 0.9375 seconds apart, and choose the first one that leaves 0.234375 seconds to prepare. Start the transition once, 0.234375 seconds before that beat. The player adds another 35 ms of margin for scheduling.
3. At 48 kHz, count the start of the transition as frame 0. Fade the battle out over frames 4,050–13,050 on a cosine-squared curve. Start the village 7,200 frames before the chosen phrase, and fade it in over frames 94,050–102,450 on a sine-squared curve. The first beat of the village comes at **frame 101,250 (2.109375 seconds)**. The rest of the transition is reverb. From then on, loop only the village theme.

With the two existing first versions and the entry transition in place, `python3 -m tidebell.village_return` makes the return audio and the round-trip player again. [Source code](village_return.py) · Flute score: `skirmish/output/05-return-flute.json` · Clarinet score: `skirmish/output/05-return-clarinet.json` · [Listening record r6](skirmish/context.json)

## From the village into the first version of One Step Ahead

- `skirmish/output/05-village-to-skirmish.wav`: the new transition, 22.5 seconds
- `skirmish/output/05-village-entry-ab.wav`: a comparison with an immediate switch, 30 seconds
- `skirmish/output/Tidebell-entry.html`: a player for switching at the moment you choose

The regular battle was settled as the first version of One Step Ahead, `skirmish/output/05-skirmish.wav`. While the village theme, `village/output/01-village.wav`, is playing, low strings come in first, then the harp and bell ring briefly. When the strings have climbed to C♯, the two Ds at the head of the battle take over. The originals of both pieces are unchanged. The boss battle, `battle/output/04-battle-v03.wav`, and the boss entry sting, `battle/output/04-entry-v03.wav`, are kept as well.

The first 15 seconds of the comparison switch immediately, and the following 15 seconds use the transition. The battle starts at **7.5 seconds and 22.5 seconds** respectively. In the player, press **마을 재생** (play the village) and then **전투 진입** (enter the battle) at any moment to hear it from other phrases of the village.

### A transition that plays once in the game

1. The large beats of the village are 0.9375 seconds apart. Align the first note of the battle with one of those boundaries. The player picks the nearest boundary that leaves room for the 35 ms scheduling margin and the length of the transition.
2. Play the transition, `skirmish/output/05-village-entry.wav`, once, starting **1.40625 seconds before** that boundary. From 0.08875 to 0.52375 seconds after it starts, lower the village from 1 to 0 on a cosine-squared curve.
3. At the 67,500th frame boundary of the transition, start the first version of the battle at 48 kHz from its first note. The transition file is 3.5 seconds long including reverb. Do not wait for the reverb to finish. From then on, loop only the 60 seconds of the battle theme.

With the two first versions in place, `python3 -m tidebell.village_entry` makes only the transition and the listening material again. Transition score: `skirmish/output/05-village-entry.json` · [Source code](village_entry.py) · Five pieces with the first version of the regular battle: `output/Tidebell-five.wav` · The original four pieces: `output/Tidebell.wav`

## An experiment in moving between the village and One Step Ahead v03

The player, the transition examples and the five-scene listening version below all date from when the regular battle was v03. The first version of The Bronze Watch has bars of a different length from the village, so it cannot simply be swapped into this player.

Open the offline player, `skirmish/output/Tidebell-live-v03.html`, in a browser and press **마을** (village) and **일반 전투** (regular battle) in turn while it plays. Three files, the village, the battle accompaniment and the battle melody, are embedded in the HTML. If you press battle at about 7 seconds and go back to the village at about 21 seconds, you hear something close to the round-trip example, `skirmish/output/05-village-roundtrip-v03.wav`.

**Regular battle, One Step Ahead v03**: the first phrase, which strikes D twice, was kept. The echo of the melody and the guitar that moved on its own behind it were taken out. The kick and the bass come in on the same beat, and the offbeat low notes leave room where the melody starts a new note. In bars 8, 17 and 28 the bell takes over the melody.

In the 30-second before-and-after comparison, `skirmish/output/05-skirmish-compare-v03.wav`, the first 15 seconds of v02 and then of v03 are heard in turn. Both are at −17.2 LUFS. You can also listen to the melody alone, `skirmish/output/05-skirmish-v03-lead.wav`, or the accompaniment alone, `skirmish/output/05-skirmish-v03-backing.wav`. If you add the two files at the same position and at their original level, the result matches the whole battle theme, `skirmish/output/05-skirmish-v03.wav`.

**Boss battle, The Bronze Watch**: when the player steps into the sunken belfry, the watchman raises a heavy arm. A warning is heard, falling B♭–A and E♭–D. At around 34 seconds the watchman pauses for a moment, and trembling strings and a bell announce the next blow. The v03 that the user chose for the boss battle and its entry sting were kept at their original paths.

- `skirmish/output/05-field-to-skirmish-v03.wav`, field → regular battle → field, 31 seconds: the encounter starts at 8 seconds, and at 23 seconds the player is back on the path they were walking. The field theme continues from the bar after the one where it was cut off.
- `skirmish/output/05-skirmish-and-boss-v03.wav`, regular battle → boss battle, 24 seconds: compares the first 12 seconds of the two pieces at the same loudness. The boss entry sting is left out.
- `battle/output/04-field-to-battle-v03.wav`, boss entry sting and main theme, 24.5 seconds: the sting starts at 8 seconds and the main boss theme at 9.5 seconds.

The transition versions are edits of the music only. They do not include sound effects from an actual game.

## Order of the listening version and the game loops, with regular battle v03

- `output/00-tour-five-v03.wav`: excerpts from the five scenes, 1 minute 19 seconds
- `output/Tidebell-five-v03.wav`: the whole soundtrack, 5 minutes 13 seconds

| Piece | In the excerpts | In the full version | Loop | Tempo | Measured loudness |
| --- | --- | --- | --- | --- | ---: |
| Tying Buoys in the Morning · village<br>`village/output/01-village.wav` | 0:00 | 0:00 | 60 seconds · 32 bars | 6/8, ♩ = 96 | −17.7 LUFS |
| When the Sea Makes a Path · field<br>`field/output/02-field.wav` | 0:15 | 1:00 | 64 seconds · 32 bars | 4/4, ♩ = 120 | −17.2 LUFS |
| One Step Ahead · regular battle<br>`skirmish/output/05-skirmish-v03.wav` | 0:31 | 2:04 | 60 seconds · 32 bars | 4/4, ♩ = 128 | −17.2 LUFS |
| The Sunken Belfry · dungeon<br>`dungeon/output/03-dungeon.wav` | 0:46 | 3:04 | 64 seconds · 16 bars | 5/4, ♩ = 75 | −19.1 LUFS |
| The Bronze Watch · boss battle<br>`battle/output/04-battle-v03.wav` | 1:02 | 4:08 | 60 seconds · 28 bars | 4/4, ♩ = 112 | −16.7 LUFS |

The number at the start of each file name is the order in which the pieces were made. The listening version puts the regular battle between the field and the dungeon, and after the boss battle adds a 3.5-second ending in which the village bell rings once more.

The harp plucks first, and a marimba an octave below adds a wooden resonance. A synthesized bell lingers long behind them. In the scores this combination of instruments is grouped as a part named `tidebell`. **A–D–E–C♯–D** is the call shared by all five scenes.

- In the **village**, the flute greets the player with the bell call packed into one bar, and a clarinet across the street answers. At 30 seconds the oboe briefly brings up another story.
- In the **field**, the horn plays the call at length over two bars. At 32 seconds the repeating low strings clear away and the flute and harp remain. From 48 seconds the call returns in the high strings.
- In the **dungeon**, the ringing, stretched to a beat or more per note, strikes the wet walls. Three beats and two beats alternate, and at times the third note of the call drops by a semitone. At 48 seconds the call sounds an octave higher than at first.

## Playback settings for the game, with regular battle v03

The WAV for each scene is 48 kHz, 16-bit stereo. Loop the entire file. 60 seconds is 2,880,000 frames and 64 seconds is 3,072,000 frames. There are no separate loop markers, and the JSON with the same name is the score for editing.

- To play only the regular battle, use `skirmish/output/05-skirmish-v03.wav` on its own.
- To move to and from the village, use `village/output/01-village.wav` with the battle's `05-skirmish-v03-backing.wav` and `05-skirmish-v03-lead.wav`. Turn off the file with the whole battle theme in this case. Start the three files together on the same frame, and keep them playing even when their volume is 0.
- The village is in 6/8 at 96 BPM in quarter notes, and the battle is in 4/4 at 128 BPM. One bar is 1.875 seconds (90,000 frames) in both. The harmony follows the same course over the 32 bars, and the notes within the battle start on an eighth-note grid.
- Entering the battle takes 1 bar. The village theme gives way to the battle accompaniment first, and the battle melody comes in after the village theme has gone. The return takes 2 bars and goes in the opposite order. `levels` in the [transition code](skirmish_v3.py) and `volume` in the [player](crossfade.html) calculate the three volumes.
- When going from the field into battle, the battle theme can simply be played on its own from the start. The field theme is 64 seconds long, so the synchronized method above applies only to the village.
- For the boss battle, play the entry sting, `battle/output/04-entry-v03.wav`, once and start `battle/output/04-battle-v03.wav` **1.5 seconds later**. The last 2 seconds of the sting are reverb. Loop only the main theme. You can also skip the sting and go straight into the main theme.

## Listening and decisions

The impressions below are translated from Korean.

| Draft | What the user heard | Next step |
| --- | --- | --- |
| The Bronze Watch v01 · 160 BPM<br>`battle/output/04-battle.wav` | It sounded like majestic field music. | The long melody was cut into short pieces, and strings and kick were layered on the offbeats. |
| The Bronze Watch v02 · 160 BPM<br>`battle/output/04-battle-v02.wav` | It was too fast and felt like the old melody being fast-forwarded. | A new theme was written and the chords changed over the bass. Points where the ensemble stops were chosen and the next hit was delayed. |
| The Bronze Watch v03 · 112 BPM<br>`battle/output/04-battle-v03.wav` | It sounded like a boss battle and was chosen for that purpose. | It was adopted in r3 of the [boss battle record](battle/context.json), and the regular battle became separate work. |
| One Step Ahead v01 · 128 BPM<br>`skirmish/output/05-skirmish.wav` | It sounded old-fashioned, and the connection to the village was awkward. | Since its bars are as long as the village's, the harmony, the timbre and the way of switching were changed to make use of that. |
| One Step Ahead v02 · 128 BPM<br>`skirmish/output/05-skirmish-v02.wav` | The melody and rhythm overlapped in an unclear way and were unpleasant to hear. | The echo of the melody and the village guitar's answers were taken out, and the timing of the low notes was unified. |
| One Step Ahead v03 · 128 BPM<br>`skirmish/output/05-skirmish-v03.wav` | "Isn't this a boom-chick song? The very first one is better." | The pattern of alternating kick and snare may have stood out. Arranging stopped, and the two first versions were presented again as they were. |
| One Step Ahead, first version chosen again<br>`skirmish/output/05-skirmish.wav` | The user stated that the first piece meant the first version of One Step Ahead. | The battle theme was fixed in r4 of the [regular battle record](skirmish/context.json). r5 is the listening record for the entry transition and r6 for the return. |

The Bronze Watch v01 and v02 had the same BPM. In v02 the strings and drums filled the space between beats densely, and the fifth note of the first bell call came after only 0.75 seconds. In v03 the five notes ring over about 2.68 seconds and trade phrases with the watchman's melody. The record of each scene keeps the user's words separate from guesses about the arrangement. [Village](village/context.json) · [Field](field/context.json) · [Dungeon](dungeon/context.json)

## Render it again and edit it

Run these from the root of the SynthDive 0.10.0 repository. The first command makes the four pieces, including the original battle theme. The fourth makes the first version of One Step Ahead. The fifth and sixth reproduce the later arrangements. To change where the output goes, give every command the same `--out` path.

```sh
python3 -m tidebell.compose
python3 -m tidebell.battle_v2
python3 -m tidebell.battle_v3
python3 -m tidebell.skirmish
python3 -m tidebell.skirmish_v2
python3 -m tidebell.skirmish_v3
```

The transitions, the coin experiment and the sound effects use those files, so run these afterward, in this order.

```sh
python3 -m tidebell.village_entry
python3 -m tidebell.village_return
python3 -m tidebell.pickup_study
python3 -m tidebell.sfx
```

[First version](compose.py) · [Second arrangement](battle_v2.py) · [Boss battle](battle_v3.py) · [Regular battle, first version](skirmish.py) · [Regular battle v02](skirmish_v2.py) · [Regular battle v03 and its transitions](skirmish_v3.py)

To check only the score of the regular battle's first version, run `python3 -m synthdive render tidebell/skirmish/output/05-skirmish.json -o output/skirmish-check.wav`. To convert the full WAV of the five scenes into an M4A with chapters, use the [chapter data](chapters.ffmeta).

```sh
ffmpeg -i tidebell/output/Tidebell-five-v03.wav -i tidebell/chapters.ffmeta -map_metadata 1 -map_chapters 1 -c:a aac -b:a 256k -movflags +faststart tidebell/output/Tidebell-five-v03.m4a
```

Regular battle v02 and v03 contain single notes and palm-muted recordings of a Gibson SG electric guitar from [EG-IPT v1](https://doi.org/10.5281/zenodo.15205644). When you put them in a game, keep `SynthDive-CREDITS.txt` from the distributed files, or `synthdive/banks/CREDITS.txt` from the repository, together with the sources of the recordings.

The timbres come from SynthDive's synthesizer and its built-in recordings of single notes. The instrument banks are from the following sources: strings, woodwinds, brass and timpani from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), keyboards, harp and percussion from [VCSL](https://github.com/sgossner/VCSL), nylon guitar from [FreePats Spanish Classical Guitar](https://github.com/freepats/spanish-classical-guitar), finger and pick bass from [FreePats Electric Bass YR](https://github.com/freepats/electric-bass-YR), and cello staccato from [Karoryfer and bigcat](https://github.com/sfzinstruments/karoryfer-bigcat.cello). Details of additional recordings, such as the soft snare hits, are in `synthdive/banks/CREDITS.txt` and `sources.json` in the SynthDive repository.
