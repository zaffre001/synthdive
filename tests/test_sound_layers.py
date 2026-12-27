import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

from synthdive.engine import mix_project
from synthdive.parts import expand
from synthdive.sample_bank import build_bank
from synthdive.sampler import detect_pitch
from synthdive.sound import sound_plan


class SoundTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)

    def save(self, filename, freq, level=.2, partial=0, rise=0, fall=0, delay=0):
        t = np.arange(12000)/16000
        x = np.sin(2*np.pi*freq*t)+partial*np.sin(4*np.pi*freq*t)
        if rise:
            x *= np.minimum(1, t/rise)
        y = np.r_[np.zeros(int(16000*delay)), level*x*np.exp(-fall*t)]
        path = self.path/filename
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), 'wb') as wav:
            wav.setparams((1, 2, 16000, 0, 'NONE', ''))
            wav.writeframes((32767*y).astype('<i2').tobytes())
        return dict(file=filename)

    def test_sound_request_matrix(self):
        recipe = dict(instrument="electric guitar", notes=["E2", "G2"], round_robin=2, seed=123,
                      articulations=["pick", "palm_mute"], dynamics=["soft", "medium", "hard"])
        plan = sound_plan(recipe)
        self.assertEqual(plan, sound_plan(recipe))
        takes = plan["takes"]
        self.assertEqual(len(takes), 24)
        self.assertEqual(len({t["file"] for t in takes}), 24)
        self.assertEqual({t["request"]["seed"] for t in takes}, set(range(123, 147)))
        pair = [t for t in takes if (t["note"], t["articulation"], t["dynamic"]) == ("E2", "palm_mute", "hard")]
        self.assertEqual([t["take"] for t in pair], [1, 2])
        self.assertEqual(pair[0]["request"]["caption"], pair[1]["request"]["caption"])
        prompt = pair[0]["request"]["caption"]["description"]
        for term in ("82.41", "palm-muted", "emphatic", "electric guitar"):
            self.assertIn(term, prompt)
        custom = sound_plan(dict(instrument="cello", notes=["A3"], articulations={"snap": "snap pizzicato"}))
        self.assertIn("snap pizzicato", custom["takes"][0]["request"]["caption"]["description"])
        for bad in (dict(notes=[]), dict(notes=["C#4", "Db4"]), dict(round_robin=1.1),
                    dict(articulations=["bad"]), dict(dynamics=["ffff"]), dict(seconds=.15)):
            with self.assertRaises(ValueError):
                sound_plan({**recipe, **bad})

    def test_rotation_in_playback_order_per_key_and_layer(self):
        layers = [dict(voice="sampler", round_robin=["a", "b"], velocity_limit=[1, 80]),
                  dict(voice="sampler", round_robin=["c", "d"], velocity_limit=[81, 127])]
        events = [dict(part="raw", at=at, velocity=v, pitch=p)
                  for at, v, p in [(4, 50, "A4"), (1, 45, "A4"), (2, 80, "B4"),
                                   (3, 100, "A4"), (5, 80, 440), (6, 100, "A4")]]
        score = dict(events=events, parts=dict(raw=dict(layers=layers)))
        for _ in range(2):
            mapped, sources, _ = expand(score)
            self.assertEqual(sources, list(range(6)))
            self.assertEqual([e["sample"] for e in mapped["events"]], ["b", "a", "a", "c", "a", "d"])
        self.assertNotIn("sample", events[0])
        for bad in (dict(voice="sine"), dict(round_robin=[]), dict(round_robin=["a", "a"]), dict(sample="a")):
            with self.assertRaisesRegex(ValueError, "round_robin"):
                expand(dict(events=[], parts=dict(raw=dict(layers=[{**layers[0], **bad}]))))
        events[0]["sample"] = "c"
        with self.assertRaisesRegex(ValueError, "override"):
            expand(score)

    def test_measured_roots_zones_gain_and_tuning(self):
        takes = [dict(self.save("a.wav", 442, .1, delay=.15), note="B4"),
                 self.save("b.wav", 438, .4), self.save("c.wav", 523),
                 dict(self.save("d.wav", 441), dynamic="soft"),
                 dict(self.save("e.wav", 443), dynamic="hard")]
        score, report = build_bank(dict(takes=takes), self.path, self.path)
        self.assertEqual(report["accepted"], 5)
        row = report["takes"][0]
        self.assertEqual(row["root_note"], "A4")
        self.assertAlmostEqual(row["start"], .145, places=3)
        self.assertAlmostEqual(row["detune_cents"], 7.85, delta=.1)
        self.assertAlmostEqual(row["gain_db"]-report["takes"][1]["gain_db"], 12.04, delta=.1)
        notes = [("A4", 60), ("A4", 61), ("A4", 96), ("A4", 97), ("A#4", 80), ("B4", 80)]
        score["events"] = [dict(part="normal", pitch=p, velocity=v) for p, v in notes]
        self.assertEqual([e["sample"] for e in expand(score)[0]["events"]],
                         [f"take_{i:04}" for i in (4, 1, 2, 5, 1, 3)])
        score["events"] = [dict(at=i, part="normal", pitch="A4", velocity=80, duration=.6) for i in range(2)]
        score["length"] = 2
        parts = np.split(mix_project(score, base_dir=self.path), 2)
        for x in parts:
            self.assertAlmostEqual(detect_pitch(x, 48000), 440, delta=.1)
        self.assertAlmostEqual(parts[0].std()/parts[1].std(), 1, delta=.01)

    def test_screen_timbre_and_silence_without_crossing_articulations(self):
        for change in [dict(partial=3), dict(rise=.25), dict(fall=26)]:
            with self.subTest(change=change):
                takes = [self.save(f"{i}.wav", 440+i) for i in range(3)]
                takes += [self.save("odd.wav", 440, **change), self.save("silent.wav", 0),
                          dict(self.save("alt.wav", 439, **change), articulation="pizzicato"), takes[0]]
                score, report = build_bank(dict(takes=takes), self.path, self.path)
                self.assertEqual(report["accepted"], 4)
                self.assertEqual([r["reject"] for r in report["takes"] if "reject" in r],
                                 ["timbre outlier", "silence", "duplicate recording"])
                self.assertEqual(len(score["parts"]["normal"]["layers"][0]["round_robin"]), 3)
                self.assertEqual(score["parts"]["pizzicato"]["layers"][0]["sample"], "take_0006")

    def test_cli_plan_to_playback_and_missing_take(self):
        def run(*args, success=True):
            p = subprocess.run([sys.executable, "-m", "synthdive", *args], text=True, capture_output=True)
            self.assertEqual(p.returncode, 0 if success else 1, p.stderr)
            return json.loads(p.stdout if success else p.stderr)

        recipe, plan, bank, wav = [self.path/p for p in ("recipe.json", "plan.json", "nested/score.json", "demo.wav")]
        recipe.write_text(json.dumps(dict(instrument="cello", notes=["A3"], articulations=["arco", "pizzicato"])))
        self.assertEqual(run("sound", "plan", recipe, "-o", plan)["requests"], 2)
        self.assertIn("WAV", run("sound", "build", plan, "-o", bank, success=False)["error"])
        self.assertFalse(bank.exists())
        for i, t in enumerate(json.loads(plan.read_text())["takes"]):
            self.save(t["file"], 220+i)
        self.assertIn("exists", run("sound", "plan", recipe, "-o", plan, success=False)["error"])
        self.assertEqual(run("sound", "build", plan, "-o", bank)["accepted"], 2)
        self.assertEqual(len(run("render", bank, "-o", wav)["samples"]), 2)
        self.assertGreater(wav.stat().st_size, 44)
