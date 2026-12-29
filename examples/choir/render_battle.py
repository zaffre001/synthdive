"""Build The Black Gate as a concert track and a sample-aligned game loop."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from synthdive.audio import RATE, equalize, export
from synthdive.engine import mix_project
from synthdive.instruments import BANKS

from .battle import GROUPS, score

HERE = Path(__file__).resolve().parent
OUT = HERE/"output"/"v3"


def master(x, loop):
    """Fixed tonal balance. Preserve headroom and the recorded dynamics.

    Circular filter for game stems. The one-shot has a silent guard interval.
    Keep the lowest octaves centred while leaving upper strings wide.
    """
    def tone(freq):
        freq = np.maximum(1, freq)

        def bell(center, width):
            return np.exp(-.5*(np.log2(freq/center)/width)**2)

        db = (2.4*bell(68, .62)-1.5*bell(288, .54)-.97*bell(585, .39)
              +1.8*bell(2100, .85)+2.5*bell(6150, .7))
        return 10**(db/20) / np.sqrt(1+(27/freq)**6)

    def width(freq):
        return tone(freq)*(1.07-1.03/(1+(np.maximum(1, freq)/83)**4))

    y = x if loop else np.pad(x, ((0, RATE), (0, 0)))
    mid = equalize((y[:, :1]+y[:, 1:])*.5, tone)
    side = equalize((y[:, :1]-y[:, 1:])*.5, width)
    return np.hstack((mid+side, mid-side))[:len(x)]


def build(project, folder=OUT):
    folder.mkdir(parents=True, exist_ok=True)
    loop = project["kind"] == "bgm"
    name = "black-gate-loop" if loop else "black-gate-boss"
    (folder/(name+".json")).write_text(json.dumps(project, indent=2)+"\n", encoding="utf8")
    stems = {}
    if loop:
        for group, voices in GROUPS.items():
            events = [e for e in project["events"] if e["voice"] in voices]
            stems[group] = master(mix_project(dict(project, events=events)), True)
        audio = sum(stems.values())
    else:
        audio = master(mix_project(project), False)
    peak = project["peak_db"]
    print(export(audio, folder/(name+".wav"), peak), flush=True)
    for group, stem in stems.items():
        # Match all exports to the same reference. Unity gains reproduce the
        # full mix to within the independent rounding of the five PCM files.
        level = peak+20*np.log10(np.max(np.abs(stem))/np.max(np.abs(audio)))
        if level >= 0:
            raise ValueError("Lower the master level before printing stems")
        export(stem, folder/"stems"/(group+".wav"), level)


def package():
    credits = OUT/"CREDITS.txt"
    credits.write_text((BANKS/"CREDITS.txt").read_text(encoding="utf8"), encoding="utf8")
    with ZipFile(OUT/"Black-Gate.zip", "w", ZIP_DEFLATED, compresslevel=5) as z:
        for f in (HERE/"battle.py", HERE/"render_battle.py", HERE/"score.py",
                  HERE/"context.json", HERE/"BATTLE.md", credits,
                  OUT/"black-gate-loop.json", OUT/"black-gate-boss.json",
                  OUT/"black-gate-loop.wav", OUT/"black-gate-boss.wav",
                  *(OUT/"stems"/(group+".wav") for group in GROUPS)):
            z.write(f, Path("Black-Gate")/f.relative_to(HERE))


if __name__ == "__main__":
    build(score(concert=True))
    build(score())
    package()
