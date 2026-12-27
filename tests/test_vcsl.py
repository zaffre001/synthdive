from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import preset, render, vcsl
from synthdive.audio import RATE
from synthdive.engine import hz, mix_project
from synthdive.instruments import BANKS
from synthdive.parts import expand
from synthdive.vcsl import BANK, TX81Z
from synthdive.vcsl_presets import DEMOS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class VcslTests(unittest.TestCase):
    def test_banks_and_release_pairs(self):
        data = BANK.catalog()
        self.assertEqual(len(data), 1599)
        self.assertEqual(len({m["file"] for m in data.values()}), len(data))
        self.assertEqual(len({m["release_file"] for m in data.values() if m.get("key_off")}), 369)
        self.assertEqual(set(BANK.zones()), {(v, s) for v, styles in vcsl.STYLES.items() for s in styles})
        banks = defaultdict(dict)
        for key, m in data.items():
            banks[m["bank"]][key] = m
        self.assertEqual({p.stem for p in BANKS.glob("vcsl_*.npz")}, set(banks))
        for bank, entries in banks.items():
            with np.load(BANKS/(bank+".npz")) as source:
                self.assertEqual(set(entries), set(source.files))
                for key, m in entries.items():
                    with self.subTest(key=key):
                        x = source[key]
                        self.assertEqual(x.shape, (m["frames"], 2))
                        self.assertEqual(x.dtype, np.int16)
                        self.assertGreater(abs(x).max(), 500)
                        self.assertEqual(m["voice"] in vcsl.PITCHED, "midi" in m)
                        if "gate" in m:
                            self.assertTrue(0 < m["gate"] < len(x))
                            self.assertTrue(x[m["gate"]:].any())
                            if m.get("key_off"):
                                self.assertIn("/Releases/", m["release_file"])
                                self.assertIsInstance(m["loop"], bool)
                            else:
                                self.assertGreaterEqual(m["release_offset"], m["offset"]+m["gate"])

    def test_patch_layers_and_sounding_pitch(self):
        data = BANK.catalog()
        counts = Counter(m["voice"] for m in data.values() if m["voice"] in TX81Z)
        self.assertEqual(counts, dict(zip(TX81Z, (57, 66, 65))))
        for voice, limits in zip(TX81Z, ((36, 108), (12, 96), (24, 108))):
            self.assertEqual(BANK.limits_for(voice, "hit"), limits)
            for root, layers in BANK.zones()[voice, "hit"].items():
                if voice == "tx81z_piano_1" and root == 24:
                    self.assertEqual(set(layers), {54, 95})
                else:
                    self.assertEqual(set(layers), {1, 54, 95})
            for velocity, floor in ((1, 1), (53, 1), (54, 54), (94, 54), (95, 95), (127, 95)):
                with self.subTest(voice=voice, velocity=velocity):
                    used = set()
                    event = dict(voice=voice, pitch="A4", velocity=velocity, duration=.72)
                    y = mix_project(sfx(event), vcsl_takes=used).mean(axis=1)
                    self.assertEqual([data[k]["dynamic"] for k in used], [floor])
                    spectrum = abs(np.fft.rfft(y[:RATE]))
                    self.assertGreater(spectrum[438:443].max(), spectrum.max()*.09)
                    if voice == "tx81z_clavisynth":
                        self.assertFalse(y[round(.786*RATE):].any())
        # The upstream soft C0 is a duplicate high note from FM Piano.
        keys, _ = BANK.select(dict(voice="tx81z_piano_1"), hz("C1"), 24)
        self.assertEqual([Path(data[k]["file"]).name for k in keys], ["Piano 1_C0_vl2.wav"])

    def test_cli_ranges_and_edges(self):
        result = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        self.assertEqual(result["tx81z_patches"][:len(TX81Z)], list(TX81Z))
        self.assertEqual(set(result["vcsl_articulations"]), set(vcsl.STYLES))
        self.assertTrue(set(vcsl.STYLES) <= set(result["voices"]))
        for voice, styles in vcsl.PITCHED.items():
            for style in styles:
                bounds = BANK.limits_for(voice, style)
                self.assertEqual(result["articulation_midi_ranges"][style][voice], list(bounds))
                for k in bounds:
                    e = dict(voice=voice, pitch=440*2**((k-69)/12), articulation=style, duration=.41)
                    self.assertGreater(abs(mix_project(sfx(e, length=.66))).max(), .001, e)

    def test_held_winds_and_real_key_release(self):
        for voice in ("harmonica_c", "ocarina", "english_harpsichord", "yamaha_upright"):
            with self.subTest(voice=voice):
                used = set()
                e = dict(voice=voice, pitch="C5", duration=.31, release=.54)
                x = mix_project(sfx(e), vcsl_takes=used)
                self.assertTrue(BANK.catalog()[next(iter(used))]["key_off"])
                stop = round(.31*RATE)
                self.assertGreater(x[stop+RATE//10:stop+RATE//6].std(), .00001)
                self.assertFalse(x[round(.85*RATE):].any())
                self.assertFalse(mix_project(sfx(dict(e, release=0)))[stop:].any())
        for voice in ("harmonica_f", "tenor_sax", "renaissance_organ"):
            e = dict(voice=voice, pitch="G4", duration=6, release=.35)
            x = mix_project(sfx(e, length=7))
            self.assertGreater(x[5*RATE:6*RATE].std(), .001)
            self.assertGreater(x[6*RATE:6*RATE+1200].std(), .0001)
        x = mix_project(sfx(dict(voice="english_harpsichord", pitch="E4", duration=9), length=10))
        self.assertFalse(x[7*RATE:9*RATE].any())
        self.assertTrue(x[9*RATE:].any())

    def test_layers_validation_and_wrapping(self):
        split = sfx(dict(part="tx81z_split", pitch="B2", duration=.3),
                    dict(part="tx81z_split", pitch="C3", duration=.3, at=.4))
        self.assertEqual(tuple(e["voice"] for e in expand(split)[0]["events"]), TX81Z)
        layers = [dict(voice="tx81z_fm_piano", octave=-1), dict(voice="vibraphone"),
                  dict(voice="soprano_recorder"), dict(voice="handclap")]
        score = dict(sfx(dict(part="group", pitch="E4", velocity=66, duration=.44)),
                     parts={"group": dict(layers=layers)})
        bass, lead, clap = expand(score)[0]["events"]
        self.assertEqual((bass["pitch"], lead["velocity"]), ("E3", 66))
        self.assertNotIn("pitch", clap)
        self.assertTrue(mix_project(score).any())
        for e in (dict(voice=TX81Z[0]), dict(voice=TX81Z[0], pitch="C1"),
                  dict(voice=TX81Z[2], pitch="D5", articulation="staccato"),
                  dict(voice="harmonica_c", pitch="G4", release=1),
                  dict(voice="frame_drum", pitch=220), dict(voice="saxello", pitch="G4", velocity=0)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(e))
        e = dict(voice=TX81Z[1], pitch="C4", at=.25, duration=.5, release=1.25)
        loop = mix_project(dict(kind="bgm", bpm=120, length=1, events=[dict(e, at=.5, duration=1)]))
        np.testing.assert_allclose(loop, mix_project(sfx(e)).reshape(4, RATE//2, 2).sum(axis=0), atol=1e-10)

    def test_all_styles_and_game_loop_report(self):
        played = set()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.wav"
            for name, voices in DEMOS.items():
                report = render(preset(name), path)
                self.assertNotIn("vsco_takes", report)
                self.assertTrue(Path(report["credits"]).is_file())
                for key in report["vcsl_takes"]:
                    m = BANK.catalog()[key]
                    self.assertIn(m["voice"], voices)
                    played.add((m["voice"], m["articulation"]))
            self.assertEqual(played, set(BANK.zones()))
            report = render(preset("nightbus"), path)
            self.assertTrue(report["loop"])
            self.assertTrue(set(TX81Z) <= {BANK.catalog()[k]["voice"] for k in report["vcsl_takes"]})
