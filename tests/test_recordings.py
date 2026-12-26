import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.engine import mix_project
from synthdive.instruments import BANKS, FRETTED
from synthdive.transitions import zones, select_take


class RecordedTakes(unittest.TestCase):
    def test_manifest_and_recordings(self):
        names = json.loads((BANKS/"sources.json").read_text())
        for archive, count in [("transitions", 43), ("electric_guitar", 25)]:
            with np.load(BANKS/f"{archive}.npz") as data:
                self.assertEqual(len(data.files), count)
                for name in data.files:
                    self.assertIn(archive+"/"+name, names)
                    self.assertGreater(np.std(data[name]), 50)
        for name, family, kind, origin, target in zones():
            voice = "finger_bass" if family == "bass" else "electric_guitar"
            self.assertEqual(select_take(voice, kind, origin, target)[0], name)

    def test_source_selection(self):
        for voice in FRETTED:
            for kind, a, b in [("slide", 3, 6), ("slide", 6, 3), ("hammer_on", 3, 5), ("pull_off", 5, 3)]:
                event = dict(voice=voice, string=2, fret=a, duration=.8,
                             moves=[dict(technique=kind, at=.3, fret=b)])
                used = set()
                mix = mix_project(dict(kind="sfx", length=1, events=[event]), used)
                family = "bass" if voice.endswith("_bass") and kind != "pull_off" else "guitar"
                self.assertEqual(len(used), 1)
                self.assertTrue(used.pop().startswith(f"{family}-{kind}-"))
                self.assertTrue(np.isfinite(mix).all())

    def test_electric_and_nylon_play_independent_strings(self):
        acoustic = dict(voice="acoustic_guitar", string=2, fret=4, duration=.75)
        clean = dict(acoustic, voice="electric_guitar")
        def mix(*events):
            return mix_project(dict(kind="sfx", length=1, events=list(events)))
        np.testing.assert_allclose(mix(acoustic, clean), mix(acoustic)+mix(clean))
        self.assertFalse(np.array_equal(mix(clean), mix(acoustic)))
        self.assertFalse(np.array_equal(mix(clean), mix(dict(clean, drive=.7))))
        with self.assertRaises(ValueError):
            mix(dict(acoustic, drive=.2))
        with self.assertRaises(ValueError):
            mix(dict(clean, drive=1.1))

    def test_report_discloses_transposition(self):
        with tempfile.TemporaryDirectory() as d:
            info = render(preset("electric", bars=1), Path(d)/"duet.wav")
            self.assertEqual(info["adaptations"], ["finger_bass: pull_off from electric_guitar"])
            self.assertTrue(Path(info["credits"]).is_file())
            self.assertIn("guitar-pull_off-48-45", info["transition_takes"])
