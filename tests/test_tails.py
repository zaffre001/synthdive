from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.harmonics import takes
from synthdive.instruments import sample


class LongTails(unittest.TestCase):
    def test_harmonic_bank_and_report(self):
        for name, meta in takes().items():
            raw = sample("harmonics", name)
            self.assertTrue(0 < meta["loop_start"] < len(raw)-2)
            self.assertGreater(np.std(raw), 100)
        first = dict(voice="electric_guitar", pitch="B5", duration=.35,
                     articulation="pinch_harmonic")
        with tempfile.TemporaryDirectory() as folder:
            events = [first, dict(first, at=.4),
                      dict(first, voice="pick_bass", pitch="D4", at=.8)]
            report = render(dict(kind="sfx", length=1.5, events=events), Path(folder)/"a.wav")
            ids = sorted(takes()[key]["freesound_id"] for key in report["harmonic_takes"])
            self.assertEqual(ids, [133998, 133998, 275364])
            self.assertIn("n_audioman", Path(report["credits"]).read_text())

    def test_dry_release_and_late_reverb(self):
        for name in ("pinch", "bass_pinch", "long_slide", "bass_slide"):
            score = preset(name)
            dry = mix_project(dict(score, room=0))
            wet = mix_project(score)
            self.assertGreater(np.std(dry[4*RATE:5*RATE]), .0001)
            self.assertFalse(np.any(dry[8*RATE:]))
            self.assertGreater(np.std(wet[8*RATE:9*RATE]), .00001)
            self.assertLess(np.std(wet[-RATE//2:]), .001)
            self.assertLess(np.max(np.abs(wet[[0, -1]])), 1e-10)

    def test_multi_pass_reverb(self):
        # A short loop must contain all passes of both the release and the hall.
        event = dict(voice="finger_bass", articulation="pinch_harmonic", pitch="G4",
                     at=.35, duration=.1, release=3.5)
        params = dict(events=[event], room=.41, reverb_seconds=4)
        loop = mix_project(dict(params, kind="bgm", bpm=60, length=.5))
        linear = mix_project(dict(params, kind="sfx", length=9))
        np.testing.assert_allclose(loop, linear.reshape(18, -1, 2).sum(axis=0), atol=1e-10)

    def test_vibrato_only_on_landing(self):
        score = preset("long_slide")
        score["room"] = 0
        score["events"][0]["release"] = 10
        vibrato = mix_project(score)
        score["events"][0]["vibrato_cents"] = 0
        still = mix_project(score)
        np.testing.assert_allclose(vibrato[:RATE//2], still[:RATE//2], rtol=0, atol=1e-12)
        self.assertGreater(np.std(vibrato[RATE:2*RATE]-still[RATE:2*RATE]), .01)
        self.assertGreater(np.std(still[8*RATE:9*RATE]), 1e-6)

    def test_invalid_settings(self):
        score = preset("pinch")
        for value in (0, True, 12.1, None):
            with self.assertRaisesRegex(ValueError, "reverb_seconds"):
                mix_project(dict(score, reverb_seconds=value))
        for patch in (dict(pitch="A2"), dict(articulation="unknown"), dict(voice="piano"),
                      dict(release=12.1), dict(muted=True), dict(string=1, fret=5),
                      dict(vibrato_cents=22)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(dict(score, events=[score["events"][0] | patch]))
