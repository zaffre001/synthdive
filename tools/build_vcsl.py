"""Build the VCSL banks from a checkout of sgossner/VCSL. Requires FFmpeg and NumPy."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys

import numpy as np

from build_vsco import DEST, RATE, power, read, tuning

REVISION = "7f9e4b50cf48d03092cbcb8091c77bc67cd81409"
TX = {"Clavisynth": ("tx81z_clavisynth", 12), "FM Piano": ("tx81z_fm_piano", -12),
      "Piano 1": ("tx81z_piano_1", 0)}
PLUCKS = {"Folk Harp": "folk_harp", "Strumstick": "strumstick", "Kalimba, Kenya": "kalimba",
          "Kalimba, Tanzania": "kalimba_tanzania", "Mbira Mavembe (Gandanga), Zimbabwe, Low G": "mbira_mavembe",
          "Mbira dzaVadzimu Nyamaropa, Zimbabwe, Low B": "mbira_nyamaropa",
          "Nyunga Nyunga, Mozambique, Low F": "nyunga_nyunga"}
WINDS = {"Tenor Saxophone": "tenor_sax", "Saxello": "saxello", "Ocarina, Small": "small_ocarina",
         "Ocarina, Typical": "ocarina", "Harmonica-Hohner-Special20-C": "harmonica_c",
         "Harmonica-Hohner-Special20-F": "harmonica_f", "Harmonica-Hohner-Super64": "chromatic_harmonica",
         **{f"Baroque {size} Recorder": size.lower()+"_recorder" for size in ("Soprano", "Alto", "Tenor", "Bass")}}
HARPSI = {f"Harpsichord, {kind}": kind.lower()+"_harpsichord"
          for kind in ("English", "Flemish", "French", "Italian")}
STYLES = {"Sus": "sustain", "Sustain": "sustain", "Non-Vibrato": "sustain", "Normal": "sustain",
          "Vib": "vibrato", "SusVib": "vibrato", "Vibrato": "vibrato", "Stac": "staccato",
          "Staccato": "staccato", "Soft": "soft", "HandVib": "hand_vibrato", "Accented": "accented"}


def key(name):
    note, octave = re.search(r"(?:^|_)([A-G]#?)([0-7])(?:_|$)", name[0].upper()+name[1:]).groups()
    return 24+int(octave)*12+"C D EF G A B".index(note[0])+int("#" in note)


def percussion(group, name, layer):
    if group == "Frame Drum":
        drum = "large" if name.startswith("HDrumL") else "small"
        hit = {"Hand": "hand", "HitMuted": "mute", "Hit": "hit"}[name.split("_")[1]]
        return "frame_drum", drum+"_"+hit, 80 if layer == 3 else 1
    if group == "Darbuka":
        return "darbuka", "hit_"+name.split("_")[1], 80 if layer == 2 else 1
    if group == "Snare Drum, Rope Tension":
        style = {"hi_sn": "high", "low_ns": "low_snares_off", "low_sn": "low",
                 "low_tsn": "low_tight", "stick": "stick", "sidestick": "sidestick"}
        return "rope_snare", style[name.split("_Main")[0].removeprefix("RopeSnare_")], (1, 45, 77, 104)[layer-1]
    if group == "Claps":
        return ("handclap", "solo", (1, 45, 77, 104)[layer-1]) if "Solo" in name else ("handclap", "group", 1)
    if group == "Woodblock":
        style = {"click": "hit", "click2": "block_2", "click3": "block_3"}[name.split("_")[1]]
        level = {"pp": 1, "mp": 54, "f": 84, "ff": 108, "vl1": 1, "vl2": 75}[name.split("_")[2]]
        return "woodblock", style, level
    if group == "Hand Bells, Nepalese":
        return "nepalese_bells", "bell_"+name[-1], 1
    if group == "Ocean Drum":
        return "ocean_drum", "swell", 1
    if group == "Siren":
        return "siren_whistle", "blow", 1
    if group == "Ball Whistle":
        return "ball_whistle", name.split("_")[-1].split("-")[0].lower(), 1
    if group == "Train Whistle, Toy":
        style = name.split("_")[-1].split("-")[0].lower()
        return "train_whistle", "mid_short" if "TrainMed" in name else "low_"+style, 1
    if group == "Didgeridoo" and "Phrase" not in name:
        style = {"Sus": "drone", "Bark": "bark", "BarkDown": "bark_down", "Short": "short", "Tap": "tap"}
        return "didgeridoo", style[re.sub("[0-9]", "", name.split("_")[1])], 1


def identify(path):
    """Return voice, playing style, velocity floor, sounding root, loopable."""
    if len(path.parts) < 4:
        return
    group, name = path.parts[2], path.stem
    v = re.search(r"_vl?(\d)(?:_|$)", name)
    layer = int(v[1]) if v else 1
    level = (1, 54, 95)[layer-1] if layer <= 3 else 1
    if path.parts[:2] == ("Electrophones", "TX81Z"):
        # The soft C0 in Piano 1 contains exactly the PCM of FMPiano_C7_vl3.
        if name == "Piano 1_C0_vl1":
            return
        voice, shift = TX[group]
        return voice, "hit", level, key(name)+shift, False
    if group in WINDS:
        style = STYLES[path.parent.name]
        if group in ("Tenor Saxophone", "Saxello"):
            level = 80 if layer == (2 if style == "staccato" else 3) else 1
        return WINDS[group], style, level, key(name), style != "staccato"
    if group == "Renaissance Organ":
        style = {"4'": "four_foot", "8'": "eight_foot", "Full": "full"}[path.parent.name]
        return "renaissance_organ", style, 1, key(name)+(12 if style == "four_foot" else 0), True
    if group in HARPSI:
        style = {"Lute": "lute", "High": "high", "Low": "low"}.get(path.parent.name, "normal")
        return HARPSI[group], style, 1, key(name), False
    if group == "Upright Piano, Yamaha":
        return "yamaha_upright", "hit", level, key(name), False
    if group in PLUCKS:
        # Some of the very short outer tines produce only a percussive buzz.
        if group == "Kalimba, Tanzania" and re.search(r"_k(1|24|25|26|27)_", name):
            return
        if group == "Kalimba, Kenya" and "_B4_k15_" in name:
            return
        if group == "Folk Harp":
            level = 80 if layer == 3 else 1
        return PLUCKS[group], "pluck", level if group in ("Folk Harp", "Strumstick") else 1, key(name), False
    if group == "Psaltery, Bowed and Plucked":
        style = {"LongBow": "bow", "Pluck": "pluck", "Spiccato": "spiccato"}[path.parent.name]
        return "psaltery", style, 1, key(name), style == "bow"
    if group == "Dan Tranh":
        if path.parent.name == "FX":
            return
        if path.parent.name == "Gliss":
            _, direction, speed, dyn, _ = name.split("_")
            style = ("up" if direction == "Up" else "down")+"_"+{"Med": "medium", "Slw": "slow", "Swl": "swell"}[speed]
            return "dan_tranh_gliss", style, 80 if dyn == "ff" else 1, None, False
        style = {"Normal": "pluck", "Vibrato": "vibrato", "Tremolo": "tremolo"}[path.parent.name]
        level = 95 if "_ff_" in name else 54 if "_f_" in name and style == "pluck" else 1
        return "dan_tranh", style, level, key(name), style == "tremolo"
    if group == "Wine Glasses":
        return "wine_glass", path.parent.name.lower(), 1, key(name), True
    if group == "Vibraphone":
        style = name.split("_")[1]
        level = 78 if layer == (3 if style == "hard" else 2) else 1
        return "vibraphone", style, level, key(name), style == "bowed"
    if group == "Balafon":
        style = {"hardM": "hard", "softM": "soft", "tradM": "traditional"}[name.split("_")[1]]
        return "balafon", style, level, key(name), False
    if group == "Hand Chimes":
        return "hand_chimes", "hit", 1, key(name), False
    if group == "Tubular Glockenspiel":
        level = {"quiet": 1, "medium": 54, "loud": 95}[name.split("_")[1][:-1]]
        return "tubular_glockenspiel", "hit", level, key(name)+60, False
    hit = percussion(group, name, layer)
    if hit:
        return *hit, None, False


def sources(folder):
    attacks, releases = [], {}
    for path in sorted(folder.rglob("*.wav")):
        rel = path.relative_to(folder)
        spec = identify(rel)
        if spec:
            # The upright has separately indexed releases for each repeated note.
            pair = (spec, path.stem.split("_")[-1] if spec[0] == "yamaha_upright" else None)
            if "Releases" in rel.parts:
                if pair in releases:
                    raise ValueError(f"Ambiguous note-off for {spec}")
                releases[pair] = path
            else:
                attacks.append((path, pair))
    for path, pair in attacks:
        yield path, *pair[0], releases.get(pair)


def upright_bass_tuning(x):
    # On the five lowest-key takes the fundamental is very weak. The fourth
    # partial is 117–128 Hz across takes, outside the ordinary fine-tune search.
    y = x[RATE//10:2*RATE].mean(axis=1)
    spectrum = abs(np.fft.rfft(y*np.hanning(len(y)), 4*RATE))
    partial = (460+np.argmax(spectrum[460:535]))/4
    return round(1200*np.log2(partial/(4*440*2**((24-69)/12))))


def prepare(item):
    path, voice, style, level, root, held, release = item
    tx = voice.startswith("tx81z_")
    cutoff = min(190, 440*2**((root-69)/12)*.45) if root else 30
    x = read(path, cutoff)
    hop = RATE//100
    rms = power(x, hop)
    start = max(0, int(np.argmax(rms > rms.max()*(.085 if held else .04)))*hop-RATE//60)
    x = x[start:]
    meta = dict(voice=voice, articulation=style, dynamic=level, offset=start)
    if root is not None:
        # FM sidebands need not be harmonics. Keep the original hardware tuning.
        cents = 0 if tx else tuning(x, root, held)
        if voice == "yamaha_upright" and root == 24:
            cents = upright_bass_tuning(x)
        meta.update(midi=root, cents=cents)
    if held:
        # Keep the original attack and a stable body. For instruments without
        # separate releases, cut the actual note end out of the same take.
        levels = power(x, hop)
        body = np.median(levels[len(levels)//5:len(levels)*3//5])
        last = int(np.flatnonzero(levels >= max(.36*body, .06*levels.max()))[-1])*hop
        end = max(RATE//2, last-RATE//12)
        gate = min(end, round(2.65*RATE))
        if release is None:
            meta.update(gate=gate, release_offset=start+end)
            x = np.concatenate([x[:gate], x[end:end+RATE]])
        else:
            x = x[:gate]
    else:
        limit = 14 if tx else 6 if voice in HARPSI.values() else 9 if voice == "yamaha_upright" else 12
        x = x[:limit*RATE]
        levels = power(x, hop)
        last = int(np.flatnonzero(levels > levels.max()*(.006 if tx else .012))[-1])*hop
        x = x[:last+RATE//3]
    if release:
        ending = read(release, cutoff)[:RATE]
        # Preserve the relative level of key noises. A separate close mic
        # should never overpower the original note.
        cap = .32 if not held else 1.1
        ending = ending*min(1., cap*power(x, hop).max()/max(1e-9, power(ending, hop).max()))
        meta.update(gate=len(x), key_off=True, loop=held)
        x = np.concatenate([x, ending])
    gate = meta.get("gate", 0)
    if len(x) <= gate or not np.any(x[gate:]):
        raise ValueError(f"Missing samples for {path}")
    fade = min((len(x)-gate)//4, RATE//5 if gate else RATE//2)
    target = .078 if held or tx or voice in ("hand_chimes", "tubular_glockenspiel", "vibraphone") else .105
    gain = min(.94/abs(x).max(), target/power(x, RATE//20).max())
    x = x.astype(float)
    if release and not held:
        # A note may outlast the recorded string. Fade only the end of the
        # decaying body, leaving the separate key release intact.
        end_fade = min(gate//4, RATE//4)
        x[gate-end_fade:gate] *= np.linspace(1, 0, end_fade)[:, None]
    if fade:
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    meta["frames"] = len(x)
    return meta, np.rint(x*(gain*32767)).astype("<i2")


def bank_name(voice):
    if voice.startswith("tx81z_") or voice in ("tenor_sax", "renaissance_organ", "yamaha_upright",
                                              "dan_tranh", "folk_harp", "strumstick", "vibraphone"):
        return voice
    if voice in HARPSI.values():
        return voice
    if voice in WINDS.values():
        if "harmonica" in voice:
            return "harmonicas"
        return "recorders" if "recorder" in voice else "winds"
    if voice in PLUCKS.values():
        return "mbiras"
    if voice in ("tubular_glockenspiel", "hand_chimes", "nepalese_bells", "wine_glass", "balafon"):
        return "idiophones"
    if voice in ("psaltery", "dan_tranh_gliss"):
        return "zithers"
    return "percussion"


def build(folder):
    banks, counts, catalog = defaultdict(list), Counter(), {}
    for item in sources(folder):
        banks["vcsl_"+bank_name(item[1])].append(item)
    total = sum(map(len, banks.values()))
    releases = {item[-1] for items in banks.values() for item in items if item[-1]}
    if total != 1599 or len(releases) != 369:
        raise ValueError(f"Expected 1599 takes and 369 releases from VCSL {REVISION}, "
                         f"found {total} and {len(releases)}")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for bank, items in sorted(banks.items()):
            samples = {}
            for item, (meta, pcm) in zip(items, pool.map(prepare, items)):
                path, voice, style, level, root, _, release = item
                prefix = f"{voice}_{style}_{root or 0}_{level}"
                name = f"{prefix}_{counts[prefix]}"
                counts[prefix] += 1
                meta.update(file=path.relative_to(folder).as_posix(), bank=bank)
                if release:
                    meta["release_file"] = release.relative_to(folder).as_posix()
                samples[name] = pcm
                catalog[name] = meta
            output = DEST/(bank+".npz")
            np.savez_compressed(output, **samples)
            print(bank, len(samples), output.stat().st_size, flush=True)
    rows = [f'  "{key}": {json.dumps(value)}' for key, value in catalog.items()]
    (DEST/"vcsl.json").write_text('{\n'+',\n'.join(rows)+'\n}\n', encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
