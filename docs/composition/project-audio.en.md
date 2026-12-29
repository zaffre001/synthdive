**English** · [한국어](project-audio.md)

# Designing the BGM and sound effects of one game together

When you add a new sound, listen for two things separately. **Which game does it seem to belong to?** And **what just happened?** The bells of a harbor village may go well with the coin pickup sound, but if players check their purse while only the music is playing, you need a cue that tells the two apart.

[Project template](audio-context.template.json) · [The actual record of Tidebell](../../tidebell/audio-context.json) (in Korean) · [Listening records by scene](feedback.en.md)

## 1. Decide what to share within one work

| Scope | What to remember | Questions to ask when making a new sound |
| --- | --- | --- |
| Work | Representative audio, frequently used timbres and objects, the way sounds ring in the space | Is there a cue that brings this world to mind even in a place visited for the first time? |
| Place and character | The sense of distance there, the instruments, the signals of characters or enemies | When the place changes, can the player tell that the same object is being used? |
| Action and result | The first sound and the order of sounds that separate input, success, failure and warning | Can the ear tell pressing the buy button from the purchase actually succeeding? |
| Simultaneous playback | Sounds that will ring at once, and information that must not be buried | Can the player notice an enemy's attack warning even during rapid hits? |
| Exceptions | Scenes that break the usual rules on purpose, and the conditions for returning | In a dungeon where the bells have vanished, does the silence carry meaning, and what comes back on escape? |

**Take the questions to other projects.** Even for the same "pickup," a coastal RPG might let coins clink and then ring briefly, while a space freighter game might have a latch close and a sensor respond. Both games tell the player when the reward is confirmed. Which material and rhythm carry that meaning is recorded for each work.

## 2. Read the evidence of the work and decide one sound

1. Open the game's `audio-context.json` and the `context.json` of the scene in question. If there are no such files, start by finding one or two representative pieces of audio and the sounds that will actually play together. If there is no material at all, keep the first draft as a hypothesis.
2. First check the current request and the version the user chose for that role. In each scene's record, `current.accepted` is the adopted version and `resume_from` is the one to edit next. The two values can differ. If you pick the latest version by file name order, an arrangement that was thrown out may come back.
3. Write one line each for the cue to keep and the element to change in the new work. If the request is as short as "same game," first try the most suitable cue among the existing timbres, motifs and ways of answering. Let the key, speed and sense of space reflect the role of the scene.
4. When you decide on a sound, check what the player needs to know, and when. For a cursor sound that is heard often, you could keep only the first contact, and add a distinct answer when the result is confirmed. For a warning that interlocks with battle, check first whether it can be confused with an accent in the BGM.
5. When sounds overlap, separate the causes. If success and failure sound alike, look first at the onset or the contour. If a sound is masked only in battle, look at the instruments that ring at the same time and the playback level. If it is tiring only when repeated, look at the length of the reverb and the number of overlaps.

### Turning "make it fit this game" into sound effects

First write down separately **which object makes the sound**, **how much to exaggerate the movement**, and **what the player needs to know, and when**. Sci-fi, for example, tells you the subject matter, such as a spaceship or a shield. That same spaceship can bounce in a cartoon style or move heavily in a realistic one. If you are given only a genre name, the table below is a first set of hypotheses to compare.

| Starting point | Menu select | Item pickup | Attack and being hit |
| --- | --- | --- | --- |
| Cartoon `cartoon` | Express the press and the bounce back as two notes | String small hops together and leave a sparkle at the end | The pitch bends on the swing, and a hit slaps first and then the rebound dies down |
| Realistic `realistic` | Keep the order of touching the button and the latch catching | Small metal pieces knock together after the rustle of a pocket | Separate the time the blade cuts the air from the time the gear shakes after the impact |
| Sci-fi `sci-fi` | A sensor reads the input and signals that it was received | Vary the scan interval and the length of the completion signal | Tell apart a weapon that charges and then discharges, and a shield whose signal cuts out after the impact |

**Even within sci-fi, change it to fit the way the game is played.** For a part picked up in a stealth game, keep the sound of the hand touching it close, and play the confirmation, which the guards cannot hear, briefly on the player's own device only. For ammunition picked up in a row in a fast shooter, repeat only the first contact, and play the completion sound once when the magazine is full. Decide first whether the people nearby can hear the sound too, or whether it is a signal from outside the screen meant only for the player.

1. First check the current request and the sounds already adopted for each action in that game. Write style candidates and the reasons for them in `proposals` in `audio-context.json`, together with their scope. The engine does not read this file automatically.
2. In the [comparison of six actions](../../examples/sfx_styles/README.en.md), listen across a row to choose the material and movement, and down a column to check that the sounds hold together as one game. The agent picks one `--style` for each action. If you need a mix, take the score out with `--score-out` and edit it. For a pickup in realistic sci-fi, for example, you could add a short sensor sound only after the metal has made contact.
3. Repeat the actions used most often in the actual scene, and layer them with the most important signals. Check whether an attack that misses still sounds like a hit, and whether being hit is confused with a strong beat in the BGM. If you need the sound of a projectile landing, make it an event separate from the shot.
4. If the reaction is "the attack is good but the menu is too mechanical," preserve that attack and compare only the menu. Keep the original wording and the comparison conditions in the `context.json` for each action. Link to `decisions` only the scope the user chose.

[The two sci-fi treatments of Orbit 7](../../examples/orbit7/README.en.md) use the same battery, coilgun and shield. In the first version the two treatments shared even the device signals, and the reaction was that the realistic and cartoon treatments differed too little. The revision keeps the timing of the inputs and separates the paths by which the sounds reach the listener. The coilgun's discharge reflects off the station walls, and the damage alarm is heard only in the helmet receiver. Turning the radio off and on also checks whether the alarm covers the actual impact. Whether listeners prefer this revision is still open. A combination chosen in the comparison player can be saved as a listening record. An action left unselected uses A during playback only, and stays marked as open.

### How this was applied to Tidebell

The first version of the regular battle and the village use the same combination of harp, marimba and bell. The same call appears right at the start in the village and at about 13.1 seconds in the battle. In the dungeon, that sound gets an echo. A familiar timbre is heard at a different time and in a different space. The following are **suggestions** that start from this observation.

| Request | Cue to keep | Element to set apart | Scene to listen in |
| --- | --- | --- | --- |
| BGM for the harbor shop | The fingertips on the village guitar and the answers of the woodwinds | Room for speech during haggling | When the dialogue gets long, when buying something |
| Cursor move and select | The first contact of the same wooden button | Keep the move short, and ring a second time only after a selection | When skimming a list quickly and confirming once |
| Coin pickup | The first two notes and the timbre of the village bell | A short sound of coins clinking in front | When it overlaps with the village's bell call or the full ensemble in battle |
| Attack warning | The material of that enemy's weapon or body | An onset that can always be recognized just before the dodge | When rapid hits overlap with the boss's musical accents |
| Moving between places | The last sound of the place being left and the first beat of the destination | Where to start again, and how much reverb carries over | When a battle ends at once, and when it drags on |

## 3. Listen to the actual mix

- Play **only the music** and mark the points where you mistake something for an action. Listen to **only the sound effects** and try to tell success, refusal and warning apart. A player who has turned the music off must still get the information they need.
- Put **the same sound effect** into a sparse passage and into the busiest one under the same conditions. Under **the same BGM**, also alternate between two different actions. Record repeated input, dialogue and scene changes as separate conditions.
- **When comparing**, match the loudness, the background passage and the moment the sound occurs. Even if you match the peak of a single sound, the perceived size can differ. Check the peak of the result with the effects layered, and listen to it as well.
- **Separate the judgments.** Answer "it sounds like the same game," "I can tell what the action is" and "it is fine when repeated" one by one. If only the first question passes, build the next comparison from the pair of sounds that was confused most often.

A 15-second comparison, `tidebell/pickup/output/pickup-ab.wav`, plays the same village and battle in its first and second 7.5 seconds. Compare it with the music alone, `tidebell/pickup/output/music-only.wav`, and mark the moment when a pickup seems to have happened. The [conditions and timings](../../tidebell/pickup/context.json) (in Korean) can be checked after listening. The audio files are not kept in the repository. The [Tidebell notes](../../tidebell/README.en.md#render-it-again-and-edit-it) list the commands that make them. This experiment does not decide whether the sound is adopted as a game sound effect.

## 4. The records an agent leaves

Copy the [empty template](audio-context.template.json) as `audio-context.json` into the folder where the game's music and sound effects are kept together. This file is an index for the agent to read. What SynthDive receives is the actual score JSON.

| Field | What to write |
| --- | --- |
| `project`, `scope` | The name of the game and the scope of application. Paths are read relative to this file. |
| `references` | The `context` path and `version` for each role. Check the actual score, audio and approval status in that record. |
| `decisions` | What the user decided, its scope, and the round it is based on. Separate the choice of a single asset from a policy for the whole work. |
| `observations` | Common points and exceptions actually confirmed across several pieces of audio. Include the roles they are based on. |
| `proposals` | Hypotheses for new sounds, the conditions for applying them, sounds they could be confused with, and how to compare. |
| `checks` | Combinations already heard, conditions not yet tested, and the listening records concerned. |

Record new feedback first, in its original wording, in the [record of the scene or action concerned](feedback.en.md). If it recurs under the same conditions, state the scope and raise it to a hypothesis at the level of the work. If the user asks for it to be applied across the board, link the evidence to a decision. If a counterexample appears, narrow that scope and preserve the earlier choice. When you carry something over to another game, judge it afresh from that game's own record.

If the reaction is "I can't hear the pickup sound well in battle," for example, compare the same sound again in the battle mix. Whether the village has the same problem, and whether the pickup sound itself needs to change, are separate judgments.
