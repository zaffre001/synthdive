"""Run python3 -m examples.sfx_styles.render from the repository root."""
import base64
import html
import json
import wave
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.foley import catalog
from synthdive.sfx_styles import ACTIONS, STYLES

HERE = Path(__file__).resolve().parent
OUT = HERE/"output"
SEED = 7
STEP = round(.8*RATE)
GROUP = round(2.65*RATE)


def reel(path, frames, placements):
    audio = np.zeros((frames, 2), dtype="<i2")
    for start, clip in placements:
        # Leave an audible break between groups. Never rescale the source clips.
        audio[start:start+len(clip)] = clip
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, RATE, 0, "NONE", ""))
        f.writeframes(audio.tobytes())


def main():
    sounds, player, files, clips = {}, {}, [], set()
    for j, style in enumerate(STYLES):
        dest = OUT/style
        dest.mkdir(parents=True, exist_ok=True)
        for i, action in enumerate(ACTIONS):
            score = preset(action, seed=SEED, style=style)
            clips.update(e["clip"] for e in score["events"] if "clip" in e)
            wav, source = dest/(action+".wav"), dest/(action+".json")
            render(score, wav)
            source.write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
            files.extend([wav, source])
            with wave.open(str(wav), "rb") as f:
                audio = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
            if len(audio) > STEP:
                raise ValueError(f"{action} would overlap the next sound")
            sounds[i, j] = audio
            peaks = np.abs(audio.astype(float)).max(axis=1)
            shape = [round(100*part.max()/peaks.max()) for part in np.array_split(peaks, 48)]
            player[f"{i}-{j}"] = dict(wav=base64.b64encode(wav.read_bytes()).decode(),
                                      name=f"{style}-{action}.wav", shape=shape,
                                      ms=round(len(audio)*1000/RATE))
        preview = dest/"preview.wav"
        reel(preview, RATE*len(ACTIONS), [(i*RATE+RATE//10, sounds[i, j]) for i in range(len(ACTIONS))])
        files.append(preview)
    all_sounds = OUT/"compare.wav"
    reel(all_sounds, GROUP*len(ACTIONS),
         [(i*GROUP+j*STEP+RATE//10, clip) for (i, j), clip in sounds.items()])

    credits = OUT/"credits.txt"
    sources = [
        "마림바 · Versilian Studios · VCSL · CC0 1.0 · https://github.com/sgossner/VCSL",
        "피치카토 · Versilian Studios · VSCO 2 CE · CC0 1.0 · https://github.com/sgossner/VSCO-2-CE",
    ]
    recordings = catalog()
    for key in sorted(clips):
        clip = recordings[key]
        sources.append(f"{key} · {clip['title']} · {clip['author']} · {clip['license']} · {clip['source']}")
    credits.write_text("\n".join(sources)+"\n", encoding="utf8")
    template = (HERE/"player.html").read_text(encoding="utf8")
    board = OUT/"SynthDive-SFX.html"
    board.write_text(template.replace("{{AUDIO}}", json.dumps(player)).replace(
        "{{CREDITS}}", html.escape(credits.read_text(encoding="utf8"))), encoding="utf8")
    files.extend([all_sounds, credits, board, HERE/"README.md", HERE/"context.json"])
    archive = OUT/"SynthDive-SFX-Styles.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as package:
        for path in files:
            package.write(path, Path("SynthDive-SFX-Styles")/path.relative_to(HERE))
    print(board, all_sounds, archive, sep="\n")


if __name__ == "__main__":
    main()
