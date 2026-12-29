**English** · [한국어](AGENTS.md)

This is an English translation for people. Agents read [AGENTS.md](AGENTS.md), which is written in Korean.

# Installing optional skills

When the user asks to install or activate the Splice skill, run `python3 -m synthdive skill install splice` from the repository root. `python3 -m synthdive skill status splice` only checks whether it is installed. If it conflicts with an existing skill, keep that file and tell the user.

Do not install skills during a first install or when processing ordinary WAVs. If only the installation was requested, do not initialize a project registry, connect to an account or use credits. When the installation is done, tell the user that `$manage-splice-sounds` can be called from the next turn.

When the user asks to install the DAW export skill, run `python3 -m synthdive skill install daw` and tell them that `$export-to-daw` can be called from the next turn. If only the installation was requested, do not export a score.

# When asked to move a piece to a DAW

A single `python3 -m synthdive daw <score.json> -o <folder> --daw <DAW>` writes the MIDI, a stem per track and the reference mix. Do not copy notes by hand or write new conversion code. This command works without installing the skill. Pass the `import` steps of the JSON result and the [things to know](docs/reference.en.md#exporting-to-a-daw) on to the user.

# When working with OpenAI Sound

Before you start, read [Making game music with OpenAI Sound and SynthDive](docs/composition/openai-sound.en.md). Refer to the steps and checks for the task at hand: generating single notes, choosing and correcting samples, extracting a melody, or arranging by scene.

## When a multisample is requested

- Refer to the [Sound example](examples/sound_layers/README.en.md). For velocity layers, round robins and special articulations, generate a new performance for each in Sound. Skip this step for work with local WAVs or for playing built-in instruments.
- Make a plan in a new output folder with `python3 -m synthdive sound plan`. Following the `audiogen:generate-audio` skill, pass each `request` in `takes` once to Sound's `generate_audio` tool. For each response, save the original to its `file` and follow the skill's steps for saving, checking and recovery. Do not fill in failed takes with copies or synthesis.
- Use `python3 -m synthdive sound build` to check the measured pitch, the tone, the assigned zones and the number accepted, and verify the performance with `render`. State in the result any manual correction that differs from the automatic detection, and any missing takes.

# When making or changing game music and sound effects with SynthDive

- Refer to the [per-project audio guide](docs/composition/project-audio.en.md), and if the target game has an `audio-context.json`, check the existing sounds and how far its decisions apply. Do not carry records or listening experiments from another game over as defaults for a new project.
- Read the [composition guide](docs/composition/README.en.md), and find the existing scores of the target game and the `context.json` of the scene. Use the [conventions by scene](docs/composition/scenes.en.md) as a starting point when there is no context.
- When a new piece or loop is requested, the agent writes the motif and rests, the bass, and the actual notes and change points of the chords directly in the score, following [writing the melody and chord progression by hand](docs/composition/melody.en.md). A melody, progression or way of working that was specified comes first. Presets and seed searches are optional, and the number of candidates or the difference between them is no measure of quality.
- When writing several independent pieces or loops, [design the meter, tempo and form differently for each](docs/composition/melody.en.md#forms), even if the mood and instruments are the same. Keep to the conditions the user set and to the game's synchronization needs. Check that the accents of the first phrase and the course of one loop can be told apart by ear.
- When refining one piece, check the key phrase with a thin instrumentation before arranging. Keep either the melody or the harmony while revising the other, and record what can now be heard in which bar. Keep intended repetition and the space the scene needs.
- Following the [feedback steps](docs/composition/feedback.en.md), record the drafts and the reasons for changes next to the score. If there is no answer, leave it open. When new feedback comes, revise from that version and update how far it applies to later work.
- If the user named the result they want or where to keep it, follow that request. Do not take the made-up examples in the documents as the user's preferences.

# When changing rendering code or the mastering of an example

- Read the [rendering speed guide](docs/rendering-speed.en.md) first. Do not write filters and mastering by hand with `np.fft`. Use `synthdive.audio.equalize`. If the loop length has a large prime factor, a full FFT becomes several times slower.
- The result must be the same for any number of threads. Values that depend on order, such as round robins and random numbers, are decided in score order before the notes are handed to the threads.
- After the change, compare with the WAVs of the previous code and tell the user the share of samples that changed and the largest difference.
