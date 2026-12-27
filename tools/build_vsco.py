"""Build SynthDive's extra VSCO 2 CE banks from the original repository tree.

Run with the VSCO-2-CE directory as the argument. Requires FFmpeg and NumPy.
Only the WAVs selected by sources() are read. The repository revision and
the exact input file names are included in the generated manifest.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from build_banks import DEST, RATE

REVISION = "440300901dfe9275fd84e0b7763af1f8443ae62e"
STRINGS = {"Cello Section": "cello_section", "Viola Section": "viola_section",
           "Violin Section": "violin_section", "Solo Violin": "solo_violin",
           "Solo Contrabass": "solo_contrabass"}
BOWS = {"susvib": "vibrato", "arco vib": "vibrato", "susnv": "sustain",
        "pizz": "pizzicato", "pizzt": "pizzicato", "spic": "spiccato", "trem": "tremolo"}
DYNAMICS = {"ppp": 1, "pp": 23, "p": 40, "mp": 55, "mf": 70, "f": 87, "ff": 104, "fff": 118}


def key(name, middle_c=3):
    note, octave = re.search(r"_([A-G]#?)([0-7])_", name).groups()
    return 60 + 12*(int(octave)-middle_c) + "C D EF G A B".index(note[0]) + int("#" in note)


def sources(folder):
    """Yield (path, voice, articulation, velocity floor, MIDI root, sustained)."""
    for path in sorted(folder.rglob("*.wav")):
        rel = path.relative_to(folder)
        parent = rel.parent.as_posix()
        name = path.stem
        v = re.search(r"_v([1-4])(?:_|$)", name)
        layer = int(v[1]) if v else 1
        dyn = re.search(r"_(p{1,3}|m[pf]|f{1,3})(?:_|$)", name)
        mark = DYNAMICS[dyn[1]] if dyn else 1
        if parent.startswith("Strings/") and rel.parts[1] in STRINGS:
            voice = STRINGS[rel.parts[1]]
            style = BOWS[rel.parts[2].lower()]
            written = voice == "solo_violin" and style in ("vibrato", "pizzicato")
            root = key(name, 4 if written else 3)
            level = 80 if layer > 1 or mark >= 87 else 1
            yield path, voice, style, level, root, style in ("vibrato", "sustain", "tremolo")
        elif parent.startswith("Brass/"):
            if parent == "Brass/F Horn/mute":
                voice, style = "muted_horn", "mute"
            elif parent in ("Brass/Trumpet/harmonM-sus", "Brass/Trumpet/straightM-sus"):
                voice = "muted_trumpet"
                style = "harmon" if "harmonM" in name else "straight"
            else:
                continue
            yield path, voice, style, 80 if layer > 1 else 1, key(name), True
        elif parent.startswith("Woodwinds/Piccolo/"):
            held = parent.endswith("/Sus")
            yield path, "piccolo", "sustain" if held else "staccato", 1, key(name), held
        elif parent in ("Keys/Organ/Loud", "Keys/Organ/Quiet"):
            quiet = parent.endswith("Quiet")
            pedal = "Pedal" in name
            # These numbers are sequential recording indices, not MIDI notes.
            first = (64 if pedal else 122) if quiet else 1
            root = 36+int(name.split("_")[2])-first
            style = ("pedal_" if pedal else "")+("quiet" if quiet else "full")
            yield path, "pipe_organ", style, 1, root, True
        elif parent == "Keys/Upright Nr1":
            if name == "UR1_G7_pp_RR1":
                # Dominant mechanical knock and room noise. Use the cleaner second take.
                continue
            level = {"pp": 1, "mf": 54, "f": 95}[name.split("_")[2]]
            yield path, "upright_piano", "hit", level, key(name, 4), False
        elif parent == "Keys/Upright Piano":
            root = min(108, 21+int(name.split("_")[-1])*2)
            level = (1, 54, 95)[int(name.split("_")[1][-1])-1]
            yield path, "player_piano", "hit", level, root, False
        elif parent == "Percussion/Xylo":
            yield path, "xylophone", "hit", 1, key(name), False
        elif parent == "Percussion" and name.startswith("TB_hit_"):
            yield path, "tubular_bells", "hit", 1, key(name), False
        else:
            item = percussion(parent, name, layer, mark)
            if item:
                yield path, *item, None, False


def percussion(parent, name, layer, mark):
    if parent == "Percussion":
        level = (1, 59, 94)[layer-1] if layer <= 3 else 1
        if name.startswith("Anvil_"):
            return "anvil", "hit", level
        if name.startswith("BrakeDrum"):
            return "brake_drum", "hammer", level
        if name.startswith("BellTree_Stroke"):
            return "bell_tree", "stroke", 1
        if name.startswith("Guiro-"):
            kind = name.split("-")[1].split("_")[0]
            return "guiro", {"M": "scrape", "Fast": "fast", "Slow": "slow", "Hit": "hit"}[kind], 1
        if name.startswith("LogDrum"):
            return "log_drum", "high" if "Hi" in name else "low", level
        if name.startswith("Ratchet1-"):
            return "ratchet", name.split("-")[1].split("_")[0].lower(), 1
        if name.startswith("Sleighbells_"):
            return "sleigh_bells", "hit", 1
        if name.startswith("gongHit"):
            return "gong", "hit", {"p": 1, "mf": 55, "f": 84, "fff": 110}[name.split("_")[1]]
        if name.startswith("gongscrape"):
            return "gong", "scrape", 1 if name.endswith("pp") else 80
    elif parent == "VSCO 1 Percussion/varWood":
        if name.startswith("guiro_"):
            return "guiro", "short" if "short" in name else "long", 1
        if name.startswith("maraca"):
            return "maracas", "shake" if "shake" in name else "hit", 1
        if name.startswith("slapstick"):
            return "slapstick", "snap", 1 if "quiet" in name else 74
        if name.startswith("vibraslap"):
            return "vibraslap", "hit", 1
    elif parent == "VSCO 1 Percussion/varMetal/various":
        if name.startswith("agogoBell"):
            return "agogo", {"agogoBell": "bell_1", "agogoBell2": "bell_2",
                             "agogoBell3": "bell_3"}[name.split("_")[0]], mark
        if name.startswith("bell_tree"):
            tool = "metal" if "metal" in name else "wood" if "wood" in name else "scrape"
            return "bell_tree", tool, 1
        if name.startswith("cabasa"):
            return "cabasa", "roll" if "roll" in name else "shake", 1
        if name.startswith("sleighbell"):
            if "shake" in name:
                return "sleigh_bells", "shake", 1
            return "sleigh_bells", "jingle", 1 if "quiet" in name else 95 if "loud" in name else 53
        if name.startswith("flexatone"):
            style = next((k for k in ("slap", "fast", "long") if k in name), "shake")
            return "flexatone", style, 1
        if name == "Fing_Cymb":
            return "finger_cymbals", "hit", 1
    elif parent.startswith("VSCO 1 Percussion/drums/tenor/"):
        return "tenor_drum", "high" if "tenorH" in name else "low", mark
    elif parent.startswith("VSCO 1 Percussion/drums/other/ethnic/giant"):
        style = next((k for k in ("brush", "rimshot", "hand", "mallet", "sticks") if k in name.lower()))
        return "large_drum", style, mark


def tuning(x, root, sustained):
    """Estimate small offsets, looking for harmonics rather than the loudest partial."""
    start = RATE//5 if sustained else RATE//80
    y = x[start:start+(RATE//6 if root >= 93 and not sustained else RATE)].mean(axis=1)
    spectrum = abs(np.fft.rfft(y*np.hanning(len(y)), 4*RATE))
    fundamental = 440*2**((root-69)/12)
    cents = np.arange(-72, 73)
    freqs = fundamental*2**(cents/1200)
    score = np.zeros(len(cents))
    for h in range(1, min(9, int(15000/fundamental)+1)):
        score += spectrum[np.rint(freqs*4*h).astype(int)]**.7 / h**.6
    offset = int(cents[np.argmax(score)])
    # Avoid tuning a noisy attack or inharmonic partial to the search limit.
    return offset if abs(offset) < 60 else 0


def read(path, cutoff):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", f"highpass=f={cutoff},highpass=f={cutoff}",
        "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def power(x, hop):
    return np.sqrt(np.mean(x[:len(x)//hop*hop].reshape(-1, 2*hop)**2, axis=1))


def prepare(item):
    path, voice, style, level, root, held = item
    cutoff = min(190, 440*2**((root-69)/12)*.52) if root else 65
    if voice == "gong" or voice == "large_drum":
        cutoff = 28
    if voice in ("upright_piano", "player_piano") and root >= 88:
        cutoff = min(1250, 440*2**((root-69)/12)*.43)
    x = read(path, cutoff)
    hop = RATE//100
    rms = power(x, hop)
    # Leave a few milliseconds of leading material, especially for quiet consonants.
    start = max(0, int(np.argmax(rms > rms.max()*(.115 if held else .044)))*hop-RATE//60)
    x = x[start:]
    meta = dict(voice=voice, articulation=style, dynamic=level, offset=start)
    if root is not None:
        meta.update(midi=root, cents=tuning(x, root, held))
    if held:
        # Keep the start and a loopable middle, plus the actual end of this note.
        # The two pieces are stored together but resampled independently.
        levels = power(x, hop)
        body = np.median(levels[len(levels)//5:len(levels)*3//5])
        end = np.flatnonzero(levels >= max(.36*body, .06*levels.max()))[-1]*hop
        release = max(RATE//2, int(end)-RATE//12)
        # The five piccolo sustains have audible breath and pitch movement.
        # Retain the full phrase so ordinary held notes never need a loop.
        gate = release if voice == "piccolo" else min(release, int(2.65*RATE))
        if gate < RATE//2:
            raise ValueError(f"Missing sustain for {path}")
        meta.update(gate=gate, release_offset=start+release)
        x = np.concatenate([x[:gate], x[release:release+RATE]]).astype(float)
        fade = min(RATE//5, (len(x)-gate)//2)
    else:
        if voice == "gong":
            limit = 23
        elif voice == "tubular_bells":
            limit = 14
        elif voice in ("upright_piano", "player_piano"):
            limit = 6.2 if root < 78 else 4
            if root >= 96:
                limit = 1.1 if root < 100 else .72
        elif style in ("spiccato", "staccato"):
            limit = 1.15
        elif style == "pizzicato":
            limit = 2.5
        else:
            limit = 12
        x = x[:round(limit*RATE)]
        levels = power(x, hop)
        # Avoid amplifying residual hiss in the tails of the very soft piano takes.
        threshold = .032 if voice in ("upright_piano", "player_piano") else .009
        last = int(np.flatnonzero(levels > levels.max()*threshold)[-1])*hop
        x = x[:last+RATE//3].astype(float)
        fade = min(len(x)//4, RATE//2)
    target = .080 if held else .105
    if voice in ("tubular_bells", "xylophone", "piccolo", "finger_cymbals"):
        target = .065
    peak = abs(x).max()
    gain = min(.94/peak, target/power(x, RATE//20).max())
    if fade:
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    meta["frames"] = len(x)
    return meta, np.rint(x*(gain*32767)).astype("<i2")


def bank_name(voice):
    # Separate banks keep a note lookup cheap and each file small.
    if voice in STRINGS.values() or voice in ("upright_piano", "player_piano", "pipe_organ"):
        return "vsco_"+voice
    if voice in ("piccolo", "muted_trumpet", "muted_horn"):
        return "vsco_winds"
    if voice in ("xylophone", "tubular_bells", "gong", "bell_tree", "flexatone"):
        return "vsco_bells"
    return "vsco_rhythm"


def build(folder):
    items = list(sources(folder))
    if len(items) != 1207:
        raise ValueError(f"Expected 1207 instrument WAVs from VSCO-2-CE {REVISION}, found {len(items)}")
    banks, catalog, counts = {}, {}, Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for item, (meta, pcm) in zip(items, pool.map(prepare, items)):
            path, voice, style, level, root, held = item
            bank = bank_name(voice)
            prefix = f"{voice}_{style}_{root or 0}_{level}"
            name = f"{prefix}_{counts[prefix]}"
            counts[prefix] += 1
            meta.update(file=path.relative_to(folder).as_posix(), bank=bank)
            banks.setdefault(bank, {})[name] = pcm
            catalog[name] = meta
    for bank, samples in banks.items():
        output = DEST/(bank+".npz")
        np.savez_compressed(output, **samples)
        print(bank, len(samples), output.stat().st_size, flush=True)
    rows = [f'  "{key}": {json.dumps(value)}' for key, value in catalog.items()]
    (DEST/"vsco.json").write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
