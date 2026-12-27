import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from synthdive import preset, render
from synthdive.engine import mix_project
from synthdive.sfx_styles import ACTIONS, STYLES


class StyledSounds(unittest.TestCase):
    def test_all_style_action_pairs_are_repeatable_editable_and_distinct(self):
        self.assertEqual(set(STYLES), {"cartoon", "realistic", "sci-fi"})
        self.assertEqual(set(ACTIONS), {"move", "confirm", "cancel", "pickup", "attack", "hurt"})
        sounds = set()
        for style in STYLES:
            for action in ACTIONS:
                with self.subTest(style=style, action=action):
                    score = preset(action, seed=7, style=style)
                    self.assertEqual(score["kind"], "sfx")
                    self.assertNotIn("bpm", score)
                    self.assertEqual(score, preset(action, seed=7, style=style))
                    sound = mix_project(json.loads(json.dumps(score)))
                    self.assertTrue(np.isfinite(sound).all())
                    self.assertGreater(np.abs(sound).max(), .01)
                    self.assertTrue(np.allclose(sound[[0, -1]], 0, atol=1e-7))
                    self.assertFalse(np.array_equal(sound, mix_project(preset(action, seed=9, style=style))))
                    # Ignore trailing silence and gain when checking for reused sounds.
                    key = np.round(sound / np.abs(sound).max(), 5).astype('<f4').tobytes().rstrip(b'\0')
                    self.assertNotIn(key, sounds)
                    sounds.add(key)

    def test_legacy_defaults_and_errors(self):
        for name, voices in (("confirm", ["pluck", "bell"]), ("pickup", ["bell"]*3)):
            self.assertEqual([e["voice"] for e in preset(name)["events"]], voices)
        for name, style in [("trail", "cartoon"), ("laser", "realistic"), ("attack", "bad"),
                            ("move", None), ("hurt", []), ("other", "sci-fi")]:
            with self.subTest(name=name, style=style), self.assertRaises(ValueError):
                preset(name, style=style)
        for params in ({"bpm": 100}, {"seed": -1}):
            with self.assertRaises(ValueError):
                preset("attack", style="realistic", **params)

    def test_cli_discovery_and_score_replay(self):
        cmd = [sys.executable, "-m", "synthdive"]
        info = json.loads(subprocess.check_output(cmd+["list"]))
        self.assertEqual(info["sfx_styles"], {s: list(ACTIONS) for s in STYLES})
        with tempfile.TemporaryDirectory() as tmp:
            wav, score = Path(tmp)/"swing.wav", Path(tmp)/"swing.json"
            subprocess.run(cmd+["sfx", "attack", "--style", "realistic", "--seed", "3",
                                "--score-out", str(score), "-o", str(wav)], check=True, capture_output=True)
            data = json.loads(score.read_text())
            self.assertEqual(data, preset("attack", seed=3, style="realistic"))
            again = Path(tmp)/"again.wav"
            render(data, again)
            self.assertEqual(wav.read_bytes(), again.read_bytes())
            bad = subprocess.run(cmd+["sfx", "laser", "--style", "cartoon", "-o", str(again)],
                                 capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("error", json.loads(bad.stderr))
            self.assertEqual(wav.read_bytes(), again.read_bytes())
