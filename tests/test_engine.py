import json
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import hz, mix_project
from synthdive.presets import BGM, SFX


class EngineTests(unittest.TestCase):
    def test_presets(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.wav"
            for name in SFX + BGM:
                with self.subTest(name=name):
                    score = preset(name, bars=4)
                    report = render(score, path)
                    self.assertAlmostEqual(report["peak_dbfs"], -1, places=2)
                    seconds = score["length"] * 60 / score.get("bpm", 60)
                    with wave.open(str(path)) as wav:
                        self.assertEqual(wav.getparams()[:4], (2, 2, RATE, round(seconds*RATE)))
                    if name in SFX:
                        self.assertEqual(report["boundary_delta"], 0)
                    self.assertTrue(np.array_equal(mix_project(score), mix_project(preset(name, bars=4))))
                    self.assertFalse(np.array_equal(mix_project(score), mix_project(preset(name, 1, bars=4))))

    def test_wrap_matches_continuous_note(self):
        event = dict(voice="sine", pitch=332, at=.75, duration=.5)
        loop = mix_project(dict(kind="bgm", length=1, bpm=60, events=[event]))
        full = mix_project(dict(kind="sfx", length=1.25, events=[event]))
        np.testing.assert_array_equal(loop[:RATE//4], full[RATE:])
        np.testing.assert_array_equal(loop[RATE//4:], full[RATE//4:RATE])

    def test_pitch(self):
        self.assertEqual(hz("A4"), 440)
        self.assertEqual(hz("Db4"), hz("C#4"))

    def test_reject_invalid(self):
        for bad in [dict(at=1), dict(voice="typo"), dict(duration=-1),
                    dict(pan=float("nan")), dict(pitch="Z7"), dict(vol=1)]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(dict(kind="sfx", length=1,
                                 events=[dict(voice="sine", duration=.3) | bad]))

    def test_stdin(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.wav"
            cmd = [sys.executable, "-m", "synthdive", "render", "-", "-o", str(path)]
            result = subprocess.run(cmd, input=json.dumps(preset("laser")), capture_output=True,
                                    check=True, text=True)
            self.assertEqual(json.loads(result.stdout)["frames"], round(.302*RATE))
            data = path.read_bytes()
            render(preset("laser"), path)
            self.assertEqual(data, path.read_bytes())
