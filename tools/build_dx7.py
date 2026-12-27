"""Build DX7-related banks from the local CC0 sources listed in banks/CREDITS.txt."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

import numpy as np

from build_vsco import DEST, RATE, power, read

# The producer's pack also contains Juno takes. Only use the DX7-labelled files.
BASS = {34: 711461, 35: 711459, 36: 711465, 37: 711463, 38: 711467, 39: 711471,
        40: 711469, 41: 711475, 42: 711473, 43: 711479, 44: 711477}
FREEPATS = {
    "fm-piano1": ("89a92d10b47aea841597408f5cf2e9c8164ecb00", "dx7_epiano_1_hexter", 36),
    "fm-piano2": ("2e1241f5db3ff6b938b1645a2f2f82f7e510c708", "dx7_epiano_bright_hexter", 12),
    "synth-bass-2": ("66e5cee74977d2b7804ce9820c1667e7aaf3737f", "dx7_bass_1_hexter", 9),
    "synth-brass-2": ("d62f2c8af4553fb3282cb7509ac5dbc2c429937b", "dx7_brass_7_dexed", 10),
}


def freepats(folder, repo):
    """Read global dynamics and per-region overrides in these four fixed SFZ programs."""
    revision, voice, expected = FREEPATS[repo]
    sfz, = (folder/repo).glob("*.sfz")
    groups = sfz.read_text(encoding="utf8").split("<global>")[1:]
    count = 0
    for group in groups:
        header, *regions = group.split("<region>")
        defaults = dict(re.findall(r"(\w+)=([^\s]+)", header))
        for region in regions:
            params = defaults | dict(re.findall(r"(\w+)=([^\s]+)", region))
            filename = params["sample"]
            if not re.fullmatch(r"samples/[CF]#?\d(?:v\d+)?\.flac", filename):
                raise ValueError(f"Unexpected sample path in {sfz}: {filename}")
            m = dict(voice=voice, bank=voice, articulation="hit", origin=voice.split("_")[-1],
                     midi=int(params["pitch_keycenter"]), dynamic=int(params.get("lovel", 1)),
                     hivel=int(params.get("hivel", 127)), release=float(params["ampeg_release"]),
                     lokey=int(params["lokey"]), hikey=int(params["hikey"]),
                     source=f"https://github.com/freepats/{repo}/blob/{revision}/{quote(filename)}")
            if params.get("loop_mode") == "loop_continuous":
                # BRASS 7 is 44.1 kHz. SFZ's end index is inclusive.
                m.update(loop_start=round(int(params["loop_start"])*RATE/44100),
                         loop_end=round((int(params["loop_end"])+1)*RATE/44100))
            yield folder/repo/filename, m
            count += 1
    if count != expected:
        raise ValueError(f"Unexpected region count for {sfz}: {count}")


def sources(folder):
    for root, uid in BASS.items():
        # Extend the short sampled register by less than an octave on either side.
        yield folder/f"{uid}.mp3", dict(
            voice="dx7_bass", bank="dx7_recordings", articulation="hit", origin="freesound",
            midi=root, dynamic=1, lokey=24 if root == 34 else root, hikey=55 if root == 44 else root,
            source=f"https://freesound.org/people/oceansonmars/sounds/{uid}/")
    for author, filename, style in (("9voltplasma", "721535.mp3", "flange"), ("cottager", "90059.ogg", "echo")):
        yield folder/filename, dict(
            voice="dx7_fx", bank="dx7_recordings", articulation=style, origin="freesound", dynamic=1,
            source=f"https://freesound.org/people/{author}/sounds/{Path(filename).stem}/")
    for repo in FREEPATS:
        yield from freepats(folder, repo)


def bass_offset(x, root):
    # These one-shots fall in pitch during the decay. Estimate a single correction
    # from the main body, leaving the pitch movement within each note untouched.
    y = x[RATE//20:round(.42*RATE)].mean(axis=1)
    z = abs(np.fft.rfft(y*np.hanning(len(y)), RATE*10))
    expected = 440*2**((root-69)/12)
    start, stop = round(9.5*expected), round(10.5*expected)
    peak = (start+np.argmax(z[start:stop]))/10
    return round(1200*np.log2(peak/expected))


def prepare(item):
    path, spec = item
    m = spec.copy()
    x = read(path, 10).copy()
    if m["voice"] == "dx7_bass":
        m["cents"] = bass_offset(x, m["midi"])
    if "loop_start" in m:
        if not 0 < m["loop_start"] < m["loop_end"] <= len(x):
            raise ValueError(f"Invalid loop in {path}")
        x = x[:m.pop("loop_end")]
        # Blend into the material just ahead of the loop, smoothing rounding
        # errors in the 44.1 to 32 kHz conversion without moving the attack.
        start = m["loop_start"]
        fade = RATE//100
        w = np.linspace(0, 1, fade)[:, None]
        x[-fade:] = x[-fade:]*(1-w)+x[start-fade:start]*w
    else:
        fade = RATE//20
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    gain = min(.94/abs(x).max(), .105/power(x, RATE//20).max())
    m.update(frames=len(x), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return m, np.rint(x*(gain*32767)).astype("<i2")


def build(folder):
    items = list(sources(folder))
    banks, catalog = defaultdict(dict), {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for (path, _), (m, pcm) in zip(items, pool.map(prepare, items)):
            name = m["voice"]+"_"+(str(m["midi"])+"_"+str(m["dynamic"]) if "midi" in m else m["articulation"])
            if name in catalog:
                raise ValueError(f"Duplicate recording: {name}")
            catalog[name] = dict(m, file=path.relative_to(folder).as_posix())
            banks[m["bank"]][name] = pcm
    for bank, sounds in banks.items():
        np.savez_compressed(DEST/(bank+".npz"), **sounds)
        print(bank, len(sounds))
    rows = [f'  "{key}": {json.dumps(m)}' for key, m in catalog.items()]
    (DEST/"dx7.json").write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
