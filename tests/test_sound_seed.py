import json
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from examples.sound_seed.extract import extract
from examples.sound_seed.station import compose
from synthdive import render


THEME = Path(__file__).resolve().parents[1] / "examples" / "sound_seed" / "motif.json"


class SoundSeedTests(unittest.TestCase):
    def test_marimba_round_trip(self):
        # Include repeated pitches, rests, and a fifth with audible decay.
        score = json.loads(THEME.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "marimba.wav"
            render(score, path)
            result, measurements = extract(path, 96, 4)
        self.assertEqual([(e["at"], e["pitch"]) for e in result["events"]],
                         [(e["at"], e["pitch"]) for e in score["events"]])
        self.assertEqual(len(measurements), 13)

    def test_ignore_pickup_of_following_bar_and_reject_silence(self):
        rate = 16000
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "strike.wav"
            sound = np.zeros(2*rate)
            for offset in [None, 0, 1.90]:
                if offset is not None:
                    n = round(rate*offset)
                    t = np.arange(min(rate//4, len(sound)-n))/rate
                    sound[n:n+len(t)] = np.sin(2*np.pi*440*t) * np.exp(-14*t)
                with wave.open(str(path), "wb") as f:
                    f.setparams((1, 2, rate, 0, "NONE", ""))
                    f.writeframes((sound*10000).astype("<i2").tobytes())
                if offset is None:
                    with self.assertRaisesRegex(ValueError, "No clear pitched"):
                        extract(path, 120, 1)
                else:
                    score, _ = extract(path, 120, 1)
                    self.assertEqual([e["pitch"] for e in score["events"]], ["A4"])

    def test_both_arrangements_follow_an_edited_seed_without_sampling_audio(self):
        score = json.loads(THEME.read_text(encoding="utf-8"))
        score["events"][0]["pitch"] = "G4"
        for night, voice in [(False, "marimba"), (True, "piano")]:
            arranged = compose(score, night)
            self.assertEqual(arranged["length"], 64)
            self.assertNotIn("samples", arranged)
            notes = {(e["at"], e["pitch"]) for e in arranged["events"] if e["voice"] == voice}
            for e in score["events"]:
                self.assertIn((e["at"], e["pitch"]), notes)
