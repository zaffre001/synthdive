from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import fm, preset, render, vcsl
from synthdive.audio import RATE
from synthdive.engine import hz, mix_project
from synthdive.instruments import BANKS
from synthdive.parts import expand

BASS = "lately_bass_dexed"


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class FmTests(unittest.TestCase):
    def test_recordings_and_sources(self):
        data = fm.BANK.catalog()
        self.assertEqual(Counter(m["voice"] for m in data.values()), {
            "tx81z_init_ea1": 40, "tx81z_dirty_grand": 33, "tx81z_drums": 23,
            "tx81z_percussion": 16, "tx81z_fx": 15, BASS: 11})
        self.assertEqual(len({m["file"] for m in data.values()}), len(data))
        self.assertEqual(set(fm.BANK.zones()), {(v, a) for v, styles in fm.BANK.styles.items() for a in styles})
        banks = defaultdict(dict)
        for name, m in data.items():
            banks[m["bank"]][name] = m
            if m["voice"] == BASS:
                self.assertIn("freepats/lately-bass/", m["source"])
            elif m["voice"] in fm.EA1:
                self.assertIn("freesound.org/people/Anillogic/", m["source"])
            else:
                self.assertIn("frequency303.com/samples/tx81z-drums", m["source"])
        self.assertEqual({f.stem for f in BANKS.glob("fm_*.npz")}, set(banks))
        for bank, entries in banks.items():
            with np.load(BANKS/(bank+".npz")) as samples:
                self.assertEqual(set(samples.files), set(entries))
                for key, m in entries.items():
                    x = samples[key]
                    self.assertEqual(x.dtype, np.int16)
                    self.assertEqual(x.shape, (m["frames"], 2))
                    self.assertGreater(abs(x).max(), 500)
                    self.assertEqual("midi" in m, m["voice"] in fm.PITCHED)

    def test_sfz_regions_pitch_and_decay(self):
        self.assertEqual(fm.BANK.limits_for(BASS, "hit"), (21, 103))
        for key in range(21, 104):
            names, step = fm.BANK.select({"voice": BASS}, 440*2**((key-69)/12), 86)
            self.assertEqual(len(names), 1)
            m = fm.BANK.catalog()[names[0]]
            root = min(84, 24+6*((key-21)//6))
            self.assertEqual(m["midi"], root)
            self.assertLessEqual(m["lokey"], key)
            self.assertGreaterEqual(m["hikey"], key)
            self.assertAlmostEqual(step, 32000/RATE*2**((key-root)/12))
        e = dict(voice=BASS, pitch="A1", duration=.8)
        y = mix_project(sfx(e)).mean(axis=1)
        self.assertAlmostEqual(np.argmax(abs(np.fft.rfft(y[:RATE]))), hz("A1"), delta=1)
        self.assertTrue(y[round(.8*RATE):RATE].any())
        self.assertFalse(y[RATE:].any())
        natural = mix_project(sfx(dict(e, duration=7), length=8))
        self.assertFalse(natural[6*RATE:].any())

    def test_bass_layer_and_round_robin(self):
        score = sfx(dict(part="tx81z_bass", pitch="E1", duration=.35, velocity=93))
        layers = expand(score)[0]["events"]
        self.assertEqual(tuple(e["voice"] for e in layers), fm.EA1)
        takes = set()
        mix_project(score, fm_takes=takes)
        self.assertEqual({fm.BANK.catalog()[k]["voice"] for k in takes}, set(fm.EA1))
        events = [dict(voice="tx81z_dirty_grand", pitch="C2", duration=.4, at=i) for i in range(3)]
        x = mix_project(sfx(*reversed(events), length=3))
        self.assertFalse(np.array_equal(x[:RATE], x[RATE:2*RATE]))
        np.testing.assert_array_equal(x[:RATE], x[2*RATE:])

    def test_cli_and_validation(self):
        listing = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        self.assertEqual(set(listing["tx81z_patches"]), set(vcsl.TX81Z+fm.EA1) | set(fm.UNPITCHED))
        self.assertNotIn(BASS, listing["tx81z_patches"])
        self.assertEqual(listing["midi_ranges"][BASS], [21, 103])
        self.assertEqual(set(listing["fm_articulations"]), set(fm.BANK.styles))
        for event in (dict(voice=BASS), dict(voice=BASS, pitch="G#0"), dict(voice=BASS, pitch="G#7"),
                      dict(voice="tx81z_fx", pitch="E4"), dict(voice="tx81z_drums", articulation="alarm"),
                      dict(voice="tx81z_init_ea1", pitch="C#6"), dict(voice="tx81z_percussion", release=.2)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(event))

    def test_demos_and_mixed_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"preview.wav"
            for voice, styles in fm.UNPITCHED.items():
                report = render(preset(voice), path)
                self.assertEqual({fm.BANK.catalog()[k]["articulation"] for k in report["fm_takes"]}, set(styles))
            report = render(sfx(dict(voice=BASS, pitch="D2"), dict(voice="tx81z_fm_piano", pitch="D4")), path)
            self.assertEqual(len(report["fm_takes"]), 1)
            self.assertEqual(len(report["vcsl_takes"]), 1)
            self.assertNotIn("vsco_takes", report)
            self.assertTrue(Path(report["credits"]).is_file())
            loop = render(preset("fm_drive", bars=4), path)
            self.assertTrue(loop["loop"])
            self.assertEqual(loop["frames"], 8*RATE)
            self.assertTrue(set(fm.PITCHED) <= {fm.BANK.catalog()[k]["voice"] for k in loop["fm_takes"]})
