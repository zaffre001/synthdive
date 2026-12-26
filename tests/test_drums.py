import tempfile
import unittest
from pathlib import Path

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import DRUMS, drum, drum_catalog, flam_take, sample


def hit(piece, **kwargs):
    return dict(voice="drums", piece=piece) | kwargs


class KitTechniques(unittest.TestCase):
    def test_manifest_and_flam_spacing(self):
        expected = {f"{piece}_{layer}_{take}"
                    for piece, (key, layers, count) in DRUMS.items() if key is None
                    for layer in range(layers) for take in range(count)}
        self.assertEqual(expected, set(drum_catalog()))
        for name, meta in drum_catalog().items():
            x = sample("drum_techniques", name)
            self.assertEqual(x.shape, (meta["end_frame"]-meta["start_frame"], 2))
            self.assertTrue(np.all(x[[0, -1]] == 0))
            if meta["piece"] == "flam":
                # Detect both attacks in the recording, with 1 ms stereo windows.
                energy = np.mean((x[:3200].astype(float).reshape(-1, 64))**2, axis=1)
                peaks = [i for i, v in enumerate(energy)
                         if v > .05*max(energy) and v == max(energy[max(0, i-15):i+16])]
                self.assertGreaterEqual(len(peaks), 2)
                self.assertAlmostEqual(peaks[1]-peaks[0], meta["gap_ms"], delta=5)

    def test_spacing_selection_and_report(self):
        self.assertNotEqual(flam_take(41, 0), flam_take(41, 1))
        with tempfile.TemporaryDirectory() as d:
            result = render(dict(kind="sfx", length=1, events=[hit("flam", flam_ms=54)]),
                            Path(d)/"flam.wav")
            take, = result["drum_takes"]
            self.assertEqual(drum_catalog()[take]["gap_ms"], 52)
            self.assertIn("Ludwig", Path(result["credits"]).read_text())
        for event in [hit("flam", flam_ms=63), hit("snare", flam_ms=40),
                      hit("flam", flam_ms=True), dict(voice="noise", duration=.1, flam_ms=41)]:
            with self.assertRaisesRegex(ValueError, "flam_ms"):
                mix_project(dict(kind="sfx", length=1, events=[event]))

    def test_ghost_is_a_separate_performance(self):
        quiet = drum("snare_ghost", 48, 0, RATE//8)
        normal = drum("snare", 48, 0, RATE//8)
        self.assertLess(np.std(quiet), np.std(normal))
        self.assertLess(abs(np.corrcoef(quiet.ravel(), normal.ravel())[0, 1]), .8)

    def test_natural_and_extended_roll(self):
        base = dict(kind="sfx", length=10)
        natural = mix_project(dict(base, events=[hit("snare_roll")]))
        extended = mix_project(dict(base, events=[hit("snare_roll", duration=10)]))
        self.assertGreater(np.std(natural[5*RATE:6*RATE]), .005)
        self.assertFalse(np.any(natural[9*RATE:]))
        self.assertGreater(np.std(extended[9*RATE:]), .005)
        self.assertFalse(np.any(extended[-1]))
        for v in (45, 91):
            swell = drum("roll_build", v, 0, 6*RATE)
            self.assertGreater(np.std(swell[-RATE:-RATE//4]), 2*np.std(swell[:RATE//3]))

    def test_hat_closure_across_loop(self):
        for piece in ("loose_hat", "open_close_hat", "open_hat"):
            a, b = hit(piece, at=.96), hit("pedal_hat", at=.05, duration=.07)
            project = dict(kind="bgm", bpm=60, length=1)
            x = mix_project(dict(project, events=[a, b]))
            np.testing.assert_array_equal(x, mix_project(dict(project, events=[b, a])))
            self.assertGreater(np.std(x[:RATE//30]), .001)
            self.assertFalse(np.any(x[RATE//8:RATE//2]))

    def test_roll_loop(self):
        score = dict(kind="bgm", bpm=120, length=2, events=[hit("snare_roll", at=1.5, duration=1)])
        x = mix_project(score)
        full = mix_project(dict(kind="sfx", length=2, events=[hit("snare_roll", at=.75, duration=.5)]))
        np.testing.assert_array_equal(x, sum(np.split(full, 2)))
