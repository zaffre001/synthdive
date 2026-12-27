"""Build the CC0 TX81Z and FreePats banks from local sources (see banks/CREDITS.txt)."""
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

FREEPATS = "e27530dec05161ec3b661e86f4feb2065e0675aa"
KIT = "TX81Z-Drums-AllanLegemaate"
# Freesound IDs increase in this order. Anillogic recorded extra takes on C.
KEYS = {
    "tx81z_dirty_grand": (122389, "gp", """
        A1 A2 A3 A4 B1 B2 B3 B4 C1-2 C1 C2-2 C2 C3-1 C3-2 C4-1 C4-2 C5
        D1 D2 D3 D4 E1 E2 E3 E4 F1 F2 F3 F4 G1 G2 G3 G4"""),
    "tx81z_init_ea1": (122442, "IniT_", """
        A1 A2 A3 A4 A5 B1 B2 B3 B4 B5 C1 C2-1 C2 C3-1 C3 C4-1 C4 C5-1 C5 C6
        D1 D2 D3 D4 D5 E1 E2 E3 E4 E5 F1 F2 F3 F4 F5 G1 G2 G3 G4 G5"""),
}


def kit_voice(path):
    group, label = path.stem.split(" - ")
    style = label.lower().replace(" ", "_")
    if group == "FX":
        return "tx81z_fx", style
    style = re.sub(r"_hi(?=_|$)", "_high", style)
    style = re.sub(r"_lo(?=_|$)", "_low", style)
    if group == "Perc":
        return "tx81z_percussion", style
    if group == "Kick":
        style = style.replace("bass_drum", "kick")
    elif group == "Hat":
        style = style.replace("fm_hi-hats", "hat")
    elif group == "Snare" and path.parent.name == "Additional":
        style = style.replace("snare_", "extra_snare_")
    return "tx81z_drums", style


def sources(folder):
    for voice, (first, prefix, notes) in KEYS.items():
        for uid, note in enumerate(notes.split(), first):
            root = (int(note[1])+1)*12+"C D EF G A B".index(note[0])
            yield folder/f"{uid}.mp3", dict(
                voice=voice, articulation="hit", bank="fm_ea1", midi=root,
                title=prefix+note+".WAV", source=f"https://freesound.org/people/Anillogic/sounds/{uid}/")
    hits = sorted((folder/KIT).glob("*/*.wav"))
    if len(hits) != 54:
        raise ValueError(f"Expected 54 WAVs in {KIT}")
    for path in hits:
        voice, style = kit_voice(path)
        yield path, dict(voice=voice, articulation=style, bank="fm_fx" if voice == "tx81z_fx" else "fm_drums",
                         source="https://www.frequency303.com/samples/tx81z-drums/")
    # These are Dexed renders. Keep FreePats' original zone boundaries,
    # especially the two endpoints that extend beyond the sampled roots.
    folder = folder/"lately-bass"
    sfz = (folder/"LatelyBass 20240409.sfz").read_text(encoding="utf8")
    regions = re.findall(r"<region>\s+lokey=(\d+) hikey=(\d+)\s+pitch_keycenter=(\d+)\s+"
                         r"sample=(samples/[A-G]#?\d\.wav)", sfz)
    if len(regions) != 11 or "loop_mode=no_loop" not in sfz or "ampeg_release=0.2" not in sfz:
        raise ValueError("Unexpected FreePats Lately Bass mapping")
    for low, high, center, name in regions:
        yield folder/name, dict(voice="lately_bass_dexed", articulation="hit", bank="fm_lately_bass_dexed",
                                midi=int(center), lokey=int(low), hikey=int(high),
                                source=f"https://github.com/freepats/lately-bass/blob/{FREEPATS}/{quote(name)}")


def prepare(item):
    path, meta = item
    # Preserve the subharmonics of the low FM keys and the chorus on the
    # processed patches. The EA-1 takes have variable leading silences.
    x = read(path, 10 if "midi" in meta else 18)
    hop = RATE//500
    levels = power(x, hop)
    # The first few milliseconds of some low grand notes still contain
    # ringing from a previous note. Locate the new strike above that bleed.
    threshold = .32 if meta["voice"] == "tx81z_dirty_grand" else .08
    first = np.flatnonzero(levels > threshold*levels.max())
    if not len(first):
        raise ValueError(f"Silent source {path}")
    start = max(0, int(first[0])*hop-RATE//200) if meta["bank"] == "fm_ea1" else 0
    x = x[start:].copy()
    target = .1 if "midi" in meta else .125
    gain = min(.94/abs(x).max(), target/power(x, RATE//20).max())
    fade = min(len(x)//6, RATE//25)
    x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return dict(meta, offset=start, frames=len(x), dynamic=1,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest()), np.rint(x*(32767*gain)).astype("<i2")


def build(folder):
    items = list(sources(folder))
    banks, catalog = defaultdict(dict), {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for (path, _), (meta, pcm) in zip(items, pool.map(prepare, items)):
            name = meta["voice"]+"_"+(path.stem if "midi" in meta else meta["articulation"])
            if name in catalog:
                raise ValueError(f"Duplicate sound {name}")
            catalog[name] = dict(meta, file=path.relative_to(folder).as_posix())
            banks[meta["bank"]][name] = pcm
    for bank, sounds in banks.items():
        np.savez_compressed(DEST/(bank+".npz"), **sounds)
        print(bank, len(sounds))
    rows = [f'  "{key}": {json.dumps(m)}' for key, m in catalog.items()]
    (DEST/"fm.json").write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
