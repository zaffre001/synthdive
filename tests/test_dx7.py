from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import dx7, preset, render
from synthdive.audio import RATE
from synthdive.dx7 import BANK
from synthdive.dx7_presets import DEMOS
from synthdive.engine import mix_project
from synthdive.instruments import BANKS


def note(voice, pitch, length=2, **options):
    return dict(kind="sfx", length=length, events=[dict(voice=voice, pitch=pitch, **options)])


def region(voice, midi, velocity=80):
    names, _ = BANK.select({"voice": voice}, 440*2**((midi-69)/12), velocity)
    return BANK.catalog()[names[0]]


class DX7Tests(unittest.TestCase):
    def test_sources_and_pcm(self):
        data = BANK.catalog()
        self.assertEqual(Counter(m["origin"] for m in data.values()), {"freesound": 13, "hexter": 57, "dexed": 10})
        self.assertEqual(len({m["sha256"] for m in data.values()}), len(data))
        banks = defaultdict(dict)
        for name, m in data.items():
            banks[m["bank"]][name] = m
            if m["voice"] in dx7.RECORDINGS:
                self.assertIn("freesound.org/people/", m["source"])
            else:
                self.assertIn("github.com/freepats/", m["source"])
                self.assertTrue(m["voice"].endswith("_"+m["origin"]))
        self.assertEqual(set(banks), {p.stem for p in BANKS.glob("dx7_*.npz")})
        for bank, entries in banks.items():
            with np.load(BANKS/(bank+".npz")) as samples:
                self.assertEqual(set(samples.files), set(entries))
                for name, m in entries.items():
                    x = samples[name]
                    self.assertEqual(x.dtype, np.int16)
                    self.assertEqual(x.shape, (m["frames"], 2))
                    self.assertGreater(abs(x).max(), 500)
                    if "loop_start" in m:
                        start = m["loop_start"]
                        self.assertTrue(0 < start < len(x))
                        self.assertLess(abs(x[-1]-x[start]).max(), abs(np.diff(x[-4000:], axis=0)).max())

    def test_cli_and_region_coverage(self):
        listing = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        self.assertEqual(listing["dx7_patches"], list(dx7.RECORDINGS))
        self.assertEqual(listing["dx7_recreations"], {"hexter": list(dx7.HEXTER), "dexed": list(dx7.DEXED)})
        self.assertEqual(set(listing["dx7_articulations"]), set(BANK.styles))
        for voice, limits in zip(dx7.PITCHED, [(24, 55), (27, 98), (26, 103), (28, 88), (36, 100)]):
            lo, hi = limits
            self.assertEqual(listing["midi_ranges"][voice], list(limits))
            for key in range(lo, hi+1):
                for velocity in (1, 69, 70, 109, 110, 127):
                    m = region(voice, key, velocity)
                    self.assertTrue(m["lokey"] <= key <= m["hikey"])
                    self.assertTrue(m["dynamic"] <= velocity <= m.get("hivel", 127))
            for key in (lo-1, hi+1):
                with self.assertRaises(ValueError):
                    region(voice, key)

    def test_electric_piano_changes_timbre_and_release(self):
        voice, bright, _ = dx7.HEXTER
        self.assertEqual([region(voice, 60, v)["dynamic"] for v in (69, 70, 109, 110)], [1, 70, 70, 110])
        notes = [mix_project(note(voice, "C4", velocity=v, duration=.5)) for v in (60, 90, 115)]
        self.assertFalse(notes[0][round(.9*RATE):].any())
        for soft, loud in zip(notes, notes[1:]):
            self.assertGreater(loud.std(), soft.std())
            self.assertFalse(np.allclose(soft/soft.std(), loud/loud.std()))
        x = mix_project(note(bright, "C4", duration=.5))
        self.assertGreater(x[RATE:RATE+2400].std(), .0001)

    def test_bass_tuning_and_natural_decay(self):
        self.assertEqual([region("dx7_bass", m)["midi"] for m in (24, 33, 40, 45, 55)], [34, 34, 40, 44, 44])
        for key in range(34, 45):
            f = 440*2**((key-69)/12)
            y = mix_project(note("dx7_bass", f, duration=2)).mean(axis=1)
            body = y[2400:20160]
            spectrum = abs(np.fft.rfft(body*np.hanning(len(body)), 4*RATE))
            self.assertAlmostEqual(np.argmax(spectrum)/4, f, delta=.35)
            self.assertFalse(y[round(1.5*RATE):].any())

    def test_brass_loops_and_obeys_region_and_user_releases(self):
        voice = dx7.DEXED[0]
        held = mix_project(note(voice, "C4", length=6, duration=5))
        self.assertGreater(held[4*RATE:5*RATE].std(), .001)
        self.assertGreater(held[5*RATE:5*RATE+2000].std(), .001)
        self.assertFalse(held[round(5.42*RATE):].any())
        for release in (0, .8):
            x = mix_project(note(voice, "C7", duration=.8, release=release))
            self.assertFalse(x[round((.8+release)*RATE):].any())
            if release:
                self.assertTrue(x[round(1.2*RATE):].any())

    def test_all_demos_and_reports(self):
        heard = set()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"demo.wav"
            for demo in DEMOS:
                report = render(preset(demo), out)
                self.assertNotIn("fm_takes", report)
                self.assertTrue(Path(report["credits"]).is_file())
                for k in report["dx7_takes"]:
                    m = BANK.catalog()[k]
                    heard.add((m["voice"], m["articulation"]))
            self.assertEqual(heard, set(BANK.zones()))
            loop = render(preset("blue_hour", bars=8), out)
            self.assertTrue(loop["loop"])
            self.assertEqual(loop["frames"], 20*RATE)
            self.assertIn("fm_takes", loop)
            self.assertIn("dx7_takes", loop)
