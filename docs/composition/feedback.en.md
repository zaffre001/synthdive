**English** · [한국어](feedback.md)

# Carrying listening feedback into the next score

[Composition guide](README.en.md) · [Musical conventions by scene](scenes.en.md) · [Empty template](context.template.json) · [Fictional example](example.context.json) (in Korean)

For each scene, the composing agent keeps **the score, the audio that was played to the user, and the reasons for each judgment** together. In the next session it must be possible to open the C in "C was good" and see how far that choice held. The agent reads and updates the files itself. SynthDive receives only the score JSON.

<a id="resume"></a>
## 1. When a new request or feedback arrives

1. Find the existing music folder and the scene ID in the game project. If the scene has a `context.json`, read `current` first, then check the actual words and scores in the matching `rounds` and `versions`. `source: project` marks a real record and `source: example` marks practice material.
2. Compare the current request with the scope of the record. Do not carry a decision about a puzzle into a chase just because both take place in a forest. If you borrow a theme from another scene, note the source scene ID, version and bar in the change history.
3. If a new instruction differs from an earlier decision, follow the new one. Preserve the earlier approval and record the changed condition in a new round. If it is "an exception for this festival only," split off a separate scene for the festival.
4. If there is a `current.resume_from`, copy that version's score and start from it. If the user pointed to a particular draft, that draft comes first. If the file is missing, see whether it can be recovered from the remaining scores and generation scripts, and write down any difference you could not reproduce. Do not overwrite the original.
5. If this is the first time, copy the [empty template](context.template.json). When the project has no rule of its own, the recommended location is `<game project>/music-context/<scene ID>/`. Write the paths in the record relative to `context.json`, so that everything still opens when that one folder is moved.

```text
music-context/forest-puzzle/
  context.json
  A.json        A.wav
  B.json        B.wav
  C.json        C.wav
```

Keep the scores and the decision records where the project preserves its files. If the WAVs are stored elsewhere, note the location and the conditions for generating them again. This repository's `output/` is excluded from Git, so it suits experiments. If the user only wants a temporary draft, keep the record next to that draft and do not merge it into the preferences of another project.

## 2. Listen in a way that fits the purpose of the comparison

Treat **request → hypothesis → draft → reaction → new score → recheck in the same scene → update the scope** as one flow. You do not have to make two pieces every time from the start. If a draft exists and the intended revision is clear, revise it right away and check the result.

- Settle on one question based on the action in the scene. "Which one is better?" and "In which one is it easier to read the dialogue?" ask different things. Use the goal stated in the prompt.
- **When narrowing down a problem in one piece** and the cause is unclear, copy the score of A and change one musical decision in B. Keep the other conditions the same as far as possible.
- **When comparing several independent pieces**, write the requested mood and instruments they share in `fixed`, and the meter, tempo and the bars where each piece unfolds differently in `versions[].change`. If you changed several elements at once, record only a preference for the overall direction, apart from the parts the user pointed to specifically.
- Even with the same seed, deleting events can change the order of the noise or the alternating samples. Check the score diff and the actual sound together. `peak_db` sets the peak. When comparing, match the perceived loudness as well and record the correction.
- If possible, explain what A and B were meant to do only after listening. Accept answers such as "both feel awkward," "I can't tell the difference" or "only this part is good" as they are. If comparisons repeat, try changing the playback order.

| What the user says | Possible cause | First experiment, and the action to check |
| --- | --- | --- |
| "It's too hurried" | The bass keeps urging the player to walk | Keep the BPM and remove only the bass notes that fill the space between beats. Is it comfortable to stop and look at the map? |
| "It's chaotic" | The melody and the answering line are heard on top of each other | Move only the start of the answer later. Can you concentrate on what the NPC says? |
| "It's boring" | The same phrase returns in the same way every time | Add a short answer only at the end of the second repeat. Is there now a cue for remembering the place? |
| "The melodies and progressions are all alike" | Other pieces also leap on the same beat, and the bass changes at the same rate | As in the [comparison of Window Seat](melody.en.md), revise only the melody over the same accompaniment, or rewrite only the bass and inner notes under the same melody. When does the expression of the phrase change? |
| "The pieces sound alike even with different melodies and chords" | The accents and accompaniment repeat at the same intervals, and the theme returns at the same point | Set the [meter, tempo and form](melody.en.md#forms) again for each piece. What difference do you hear when tapping the beat of the first phrase, and when following how one pass unfolds? |
| "It's childish" | The short, clipped playing is overdone | Keep the instruments and the starting beats, and lengthen only the notes of the melody. Does it suit the character's age? |
| "It's scary, but it sounds like a battle" | Regular accents suggest having been spotted | Keep the uneasy harmony and remove only the hits on the strong beats. Can you tell before being spotted from after? |
| "It's good at first, but I get tired of it" | The opening jumps out again on every repeat | Play the intro only once and listen to two passes of the main part. Is the second boundary natural too? |

<a id="record"></a>
## 3. Record and revise together

Follow the structure of the [example JSON](example.context.json). `versions` is **the lineage of the files**, `rounds` is **the history of listening and judgment**, and `current` is **a summary ready to use in the next session**.

| Location | What to record |
| --- | --- |
| `project`, `cue`, `prompt` | The project, an ID that identifies the scene and state, and the original wording of the first request. Later change requests go into the rounds. |
| `scene` | `facts` confirmed from the material, `assumptions` filled in by the agent, the action to encourage `goal`, fixed conditions `constraints`, and how it enters, loops and exits `playback`. Leave anything unconfirmed empty. |
| `renderer`, `versions[]` | The engine version and the conditions for reproducing the result. For each new file, write a unique `id`, the `parent` it was copied from, `score`, `wav`, and in `change` the passages and values that changed and the round that prompted them. The parent of the first draft is `null`. |
| `rounds[]` | `id`, the versions presented `presented`, the playback conditions `setting`, `hypothesis`, what was held constant `fixed`, `question`, the actual words `feedback`, the chosen version `choice`, `status`, and the agent's interpretation and action `decision`. If the user points to a passage, record the time or bar too. |
| `current` | The currently approved version `accepted`, the starting point of the next revision `resume_from`, the scope and its exceptions `scope`, what to preserve `keep`, what to avoid `avoid`, and the remaining experiments `next`. Where there is no evidence, leave an empty array or `null`. |

**How to update the record for each reaction**

- **No answer yet**: `pending`, `feedback: []`, `choice: null`. The question and the versions presented are enough to continue from. When the answer comes, fill in that open round. Leave completed rounds in place.
- **Only part of it is liked, or a revision is requested**: `revise`. If there is a preferred version, write it in `choice`, and separate the settled elements from the complaints. Change the actual score under a new ID, render it, and write the round that caused it in `change`. Record the version played back to the user in a new round.
- **Both are disliked / there is no difference**: `rejected` / `inconclusive` respectively, with `choice: null`. For the former, go back to the interpretation of the scene first. For the latter, check whether the difference could be heard well enough. Preserve the existing approved version until the user withdraws it.
- **The user said to use it as is**: `accepted`. Link that version to `current.accepted`. The approval covers that result only. Do not infer "dislikes the harp" from "chose C."

Update `current` after every round. If a follow-up draft is still open, `resume_from` and `accepted` can differ. If the user reverses a decision, note in a new round which decision was replaced and why. Widen the scope only when a similar reaction is seen in several scenes, or when the user asks for it to be used across the whole project. Point to the scenes and rounds involved.

### When reusing it in another piece

When you manage BGM and sound effects together across scenes, link the scene and round concerned in the [project record](project-audio.en.md). Write what several scores have in common separately from the judgments the user has said to apply to the whole work.

Within the same project, look for neighboring scenes and scenes with similar actions. As records pile up, keep an **index of conditions and evidence** like the one below in the `README.md` of the music folder. In the new piece's `scene.assumptions`, note the judgment you brought in and its source, and record the reactions to that piece in rounds of their own. If an exception appears, narrow the scope in the index. Leave the original words in each scene as they are.

| Judgment to bring in | When to apply it | When to leave it out | Evidence, and where to listen again |
| --- | --- | --- | --- |
| Try keeping the harp only at the start of the bar | A puzzle in the forest of Moss Island where the player reads with no time limit | Travel on foot, timed puzzles | r2 of the fictional example `forest-puzzle/context.json`, C bars 1–2 |

<a id="example"></a>
## 4. One full round on a forest puzzle

The following is **fictional feedback**. The [full record](example.context.json) (in Korean) shows which file a new agent would start from.

| Round | The difference presented | Fictional reaction and next step |
| --- | --- | --- |
| r1 | A has five harp notes in every bar. B has no harp. | The hints were easier to read with B, but the sparkle of the forest was gone too. Instead of making B final, copy A and make C, which keeps only the first two notes. |
| r2 | Compare A and C on the same hint screen. | C was chosen for this forest puzzle only. `current.accepted` and `resume_from` are C. When a field for travel on foot is made later, the decision to reduce the harp is not applied. |

Run the code below from the repository root to create a new folder under `output/` with the example record, the three scores and their WAVs. To reduce the loudness difference between the drafts, it uses `peak_db` corrections measured for this example. Measure again for other scores.

```sh
python3 - <<'PY'
import json
from pathlib import Path
from tempfile import mkdtemp
from synthdive import preset, render

root = Path("output")
root.mkdir(exist_ok=True)
dest = Path(mkdtemp(prefix="forest-puzzle-", dir=root))
example = Path("docs/composition/example.context.json")
(dest / "context.json").write_bytes(example.read_bytes())

original = preset("grove", seed=7, bars=8)
for name, cutoff, peak in [("A", 4, -5.4), ("B", 0, -5.1), ("C", 1.25, -5.4)]:
    # Keep only the harp notes that start less than cutoff beats into the bar.
    events = [e for e in original["events"]
              if e["voice"] != "harp" or e["at"] % 4 < cutoff]
    score = dict(original, events=events, peak_db=peak)
    (dest / f"{name}.json").write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    report = render(score, dest / f"{name}.wav")
    print(name, report["seconds"], report["rms_dbfs"], report["boundary_delta"])
print(dest)
PY
```

**Final check**: can you open the files of every version in the record? Do the parents and the chosen IDs actually exist? The three scores should have 40 harp events in A, 0 in B and 16 in C, and the events of the other instruments should be the same. Listen again under the same conditions and check the approval status and any remaining questions. Until the user has reacted, do not fill in listening results on their behalf.
