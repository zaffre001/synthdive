"""Fetch CC0 everyday recordings from Freesound and pack the foley bank (requires ffmpeg).

Usage: python3 tools/build_foley.py [cache_dir]
Missing files are downloaded as the high-quality Ogg preview after the sound page
is confirmed to carry the CC0 dedication. Cached files are reused as they are.
"""
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

import numpy as np

RATE = 32000
DEST = Path(__file__).resolve().parents[1] / "synthdive" / "banks"
CC0 = "creativecommons.org/publicdomain/zero/1.0"
AMBIENT = {"wind", "leaves", "rain", "crickets", "cicada", "birds", "stream", "fire",
           "seashore", "swarm", "shower", "applause", "police"}
# One-shots that need more than the usual three seconds.
LONG = {"thunder", "phone_ring", "phone_tone", "heartbeat", "helicopter", "bomb", "rainmaker"}
# Sub categories of the Yamaha MODX "Sound FX" main category. Sci-Fi is left to the synth voices.
CATEGORY = {
    "nature": "wind leaves rain crickets cicada birds stream fire seashore thunder swarm drip "
              "pebble rainmaker heartbeat",
    "ambient": "shower applause",
    "moving": "door_latch door_open door_creak door_knock keys drawer glass pen paper footstep "
              "wood_creak match zipper coin wood_tap bottle_cap helicopter police gunshot bomb "
              "tape_rewind",
    "electronic": "switch_on switch_off mouse key_press phone_ring phone_tone",
}
# name, Freesound sound id, uploader id, uploader | original title
SOURCES = """
door_latch 213404 3156517 chewiesmissus | WoodDoorCloseLatch.wav
door_open 333249 5790014 Barnface | Door Open:Close, Weather Stripping.wav
door_creak 475485 7009965 o_ciz | Door_wood_creak_1.wav
door_knock 629987 12715066 Flem0527 | Knocking on Wood Door (1)
switch_on 348225 482507 tbrook | Switch Light 05.wav
switch_off 440499 4629347 ChrisTutorials | Light Switch Turn Off Sound
keys 145383 2578041 timgormly | KeyJingle.aif
drawer 50735 179538 RutgerMuller | Kitchen Drawer Close 3.wav
glass 835833 18186550 BogumilaMerc | wine-glasses-clinking
pen 365512 5407590 Caitlin_100 | Pen click.mp3
paper 181774 3153523 keweldog | rustling paper.wav
footstep 340983 4978149 SoundsAreGr8 | Footstep on wood
wood_creak 502505 4921277 Rudmer_Rotteveel | Wood Creak Single V1
drip 612596 11206457 diogorusso | water dripping short 48000 Hz 24 bit Stereo.wav
match 423811 2549846 scalywhale | Match strike 03
zipper 63519 398161 florian_reinke | zipper5.wav
coin 630018 12715066 Flem0527 | Singular Coin Dropping.wav
wood_tap 704935 13867041 AidanSounds | Wooden Tap
mouse 534104 11830391 pbimal | mouse-click-double-00.flac
key_press 119134 1990695 esperri | Keyboard Key.wav
pebble 843547 14469752 kevinklang | ROCK_IMPACT_GALETS_OUTDOORS_260128 48
bottle_cap 661724 14516003 Crovic | Cap flicked off bottle; Large.wav
wind 767148 15595729 paf60 | Wind howling
leaves 546759 9250976 Nox_Sound | Ambiance_Wind_Trees_Leaves_Moderate_Loop_Stereo.wav
rain 877437 19333452 RadioWaffle | Rain on Window
crickets 561326 12398429 cyberthilop | Crickets at night (1)
cicada 562838 12494184 LinaManjarrez | Cicada - calm
birds 558730 556505 Gerent | birds-nature-outdoors-190512_0058S12 091-098 072-091.wav
stream 394304 6163147 dankri2 | Bubble, murmur of small stream in Sweden, Spring (01)
fire 565304 12502916 chloeg830 | Fire Crackling.wav
seashore 587127 13207139 jake.lee | Ocean Waves
thunder 436794 3206727 roboroo | Thunder Clap2
swarm 421726 2845145 Frederik_Sunne | Bees swarming
shower 235624 4028838 vmgraw | Shower
phone_ring 275163 476277 robotjay | Phone Old Landline Ringing
phone_tone 770125 11133212 Anonio82 | dial_tone
heartbeat 860298 1038806 unfa | ECG real human heartbeat
helicopter 723158 15687969 Wonko_7 | Helicopter Flyby
police 746302 9713112 TitanKaempfer | Police Siren
applause 334941 1708499 Kubuzz | Applause
gunshot 371440 5937039 morganpurkis | Single Pistol Gunshot 2.wav
bomb 482993 8836484 V-ktor | large explosion 1
tape_rewind 679970 13632374 Hajisounds | Tape Rewind #1
rainmaker 687094 8107409 Guitarrantul | Rainstick_17_sec.wav
"""


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(request, timeout=60).read()


def envelope(x):
    hop = RATE // 200
    return np.abs(x[:len(x)//hop*hop]).reshape(-1, hop).max(axis=1), hop


def prepare(path, ambient, seconds):
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-af", "highpass=f=40",
        "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"])
    x = np.frombuffer(raw, "<f4").copy()
    if ambient:
        # Skip handling noise at the start of long takes.
        x = x[2*RATE:] if len(x) > 12*RATE else x
        x = x[:8*RATE]
    else:
        onset = np.argmax(np.abs(x) > .1*np.abs(x).max())
        x = x[max(0, onset - RATE//200):][:seconds*RATE]
        # Drop the silence some uploads leave after the sound.
        x = x[:np.nonzero(np.abs(x) > .004*np.abs(x).max())[0][-1] + RATE//50]
    edge = RATE // 100
    x[:edge if ambient else 16] *= np.linspace(0, 1, edge if ambient else 16)
    x[-edge:] *= np.linspace(1, 0, edge)
    x *= .9 / np.abs(x).max()
    # Hit times let a score start playback right on a transient.
    env, hop = envelope(x)
    hits, quiet = [], 99
    for i, level in enumerate(env):
        if level > .25 and quiet >= 12:
            hits.append(round(i*hop/RATE, 3))
        quiet = quiet+1 if level < .08 else 0
    return np.rint(x * 32767).astype("<i2"), ([] if ambient else hits[:16])


def build(cache):
    cache.mkdir(parents=True, exist_ok=True)
    bank, catalog = {}, {}
    for line in SOURCES.strip().splitlines():
        head, title = line.split(" | ")
        name, sound, uid, user = head.split()
        page = f"https://freesound.org/people/{user}/sounds/{sound}/"
        path = cache / f"{name}.ogg"
        if not path.exists():
            if CC0 not in get(page).decode():
                raise SystemExit(f"{name}: {page} is no longer CC0")
            path.write_bytes(get(
                f"https://cdn.freesound.org/previews/{int(sound)//1000}/{sound}_{uid}-hq.ogg"))
            time.sleep(2)
        ambient = name in AMBIENT
        bank[name], hits = prepare(path, ambient, 6 if name in LONG else 3)
        category = next(k for k, v in CATEGORY.items() if name in v.split())
        catalog[name] = dict(seconds=round(len(bank[name])/RATE, 3), ambient=ambient, hits=hits,
                             category=category,
                             title=title, author=user, source=page, license="CC0 1.0")
    DEST.mkdir(exist_ok=True)
    np.savez_compressed(DEST / "foley.npz", **bank)
    (DEST / "foley.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False)+"\n",
                                     encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1] if len(sys.argv) > 1 else "build/foley"))
