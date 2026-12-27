import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.house import PATCHES, patch as waveform


def score(name, **params):
    return dict(kind="sfx", length=1, events=[dict(voice="sampler", sample=name, **params)])


class HouseTests(unittest.TestCase):
    def test_catalog_and_standalone_example(self):
        catalog = subprocess.check_output([sys.executable, "-m", "synthdive", "list"], text=True)
        self.assertEqual(json.loads(catalog)["sampler_patches"], PATCHES)
        example = Path(__file__).resolve().parents[1]/"examples"/"house.json"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"song.wav"
            data = subprocess.check_output(
                [sys.executable, "-m", "synthdive", "render", "-", "-o", str(path)],
                input=example.read_text(), text=True)
            report = json.loads(data)
            self.assertEqual(report["samples"], {name: {"builtin": name} for name in PATCHES})
            self.assertEqual(report["frames"], round(32*60/124*RATE))
            self.assertTrue(report["loop"])
            self.assertLess(report["peak_dbfs"], 0)

    def test_patches_are_offline_and_independent_of_song_seed(self):
        with patch("synthdive.sampler.read_region", side_effect=AssertionError("read WAV")):
            for name, info in PATCHES.items():
                with self.subTest(name=name):
                    signal = waveform(name)
                    self.assertEqual(len(signal), round(info["seconds"]*RATE))
                    self.assertFalse(signal.flags.writeable)
                    self.assertTrue(np.isfinite(signal).all())
                    self.assertAlmostEqual(np.max(abs(signal))/32768, .95, places=5)
                    project = score(name)
                    dry = mix_project(project)
                    self.assertGreater(dry.std(), .00001)
                    np.testing.assert_array_equal(dry, mix_project(dict(project, seed=55)))

    def test_relative_and_pitched_bass_and_alias(self):
        for name in ("house.rubber", "house.growl"):
            original = mix_project(score(name))
            np.testing.assert_array_equal(original, mix_project(score(name, pitch="A1")))
            raised = mix_project(score(name, pitch="A2"))
            np.testing.assert_array_equal(raised, mix_project(score(name, transpose=12)))
            self.assertEqual(np.max(abs(raised[round(.39*RATE):])), 0)
            alias = dict(score("sub", pitch="A1"), samples={"sub": dict(builtin=name, transpose=12)})
            np.testing.assert_array_equal(raised, mix_project(alias))
        sub = mix_project(score("house.rubber", pitch="E1"))
        spectrum = abs(np.fft.rfft(sub[:, 0]*np.hanning(RATE), 4*RATE))
        self.assertAlmostEqual(np.argmax(spectrum)/4, 41.2, delta=.4)
        np.testing.assert_allclose(sub[:, 0], sub[:, 1], atol=1e-12)
        growl = mix_project(score("house.growl"))
        self.assertGreater(np.std(growl[:, 0]-growl[:, 1]), .01)

    def test_sliced_fx_and_loop_wrap(self):
        samples = {"fx": dict(builtin="house.spray", start=6.7, end=7.5, reverse=True)}
        shot = dict(score("fx", velocity=90), samples=samples)
        x = mix_project(shot)
        expected = waveform("house.spray")[::-1][:round(.8*RATE)]/32768
        np.testing.assert_allclose(x[400:len(expected)-400], expected[400:-400]/np.sqrt(2), atol=1e-7)
        self.assertEqual(np.max(abs(x[len(expected):])), 0)
        event = dict(voice="sampler", sample="fx", mode="stretch", duration=1, at=1.5)
        project = dict(kind="bgm", bpm=120, length=2, samples=samples, events=[event])
        loop = mix_project(project)
        linear = mix_project(dict(kind="sfx", length=2, samples=samples,
                                  events=[dict(event, at=.75, duration=.5)]))
        np.testing.assert_array_equal(loop, linear[:RATE]+linear[RATE:])
        self.assertGreater(loop[:RATE//4].std(), .01)
        self.assertEqual(np.max(abs(loop[RATE//4:3*RATE//4])), 0)

    def test_local_name_precedence_and_mixed_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with wave.open(str(folder/"custom.wav"), "wb") as wav:
                wav.setparams((1, 2, RATE, 0, "NONE", ""))
                wav.writeframes(bytes(2*RATE))
            samples = {"house.anchor": {"file": "custom.wav"}}
            project = dict(score("house.anchor"), samples=samples)
            self.assertFalse(mix_project(project, base_dir=folder).any())
            project["events"].append(dict(voice="sampler", sample="house.rubber", pitch="F1"))
            result = render(project, folder/"out.wav", base_dir=folder)
            self.assertEqual(result["samples"], {**samples, "house.rubber": {"builtin": "house.rubber"}})
            self.assertEqual(list(samples), ["house.anchor"])

    def test_unknown_or_conflicting_inputs_fail_with_context(self):
        for spec in (dict(builtin="house.bogus"), dict(builtin=[]),
                     dict(builtin="house.anchor", file="kick.wav"),
                     dict(builtin="house.anchor", end=.8)):
            with self.subTest(spec=spec), self.assertRaisesRegex(ValueError, "samples.hit"):
                mix_project(dict(score("hit"), samples={"hit": spec}))
        with self.assertRaisesRegex(ValueError, r"events\[0\]: sample"):
            mix_project(score("house.bogus"))
