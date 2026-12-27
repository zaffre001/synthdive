from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.harp import catalog
from synthdive.instruments import BANK_RATE, names, sample
from synthdive.parts import expand


def harp(style, **kwargs):
    return dict(voice="harp", articulation=style, **kwargs)


def score(*events):
    return dict(kind="sfx", length=2, events=list(events))


class HarpTests(unittest.TestCase):
    def test_sources_and_sounding_octave(self):
        data = catalog()
        self.assertEqual(names("harp_techniques"), set(data))
        self.assertEqual(sum(m["file"] == "Etouffer.ogg" for m in data.values()), 8)
        self.assertEqual(sum(m["file"].endswith(".oga") for m in data.values()), 2)
        for name, meta in data.items():
            x = sample("harp_techniques", name)
            self.assertEqual(x.shape, (meta["frames"], 2))
            self.assertTrue(x.any())
            self.assertEqual(len(x), (meta["end_ms"]-meta["start_ms"])*BANK_RATE//1000)
            if "root" in meta:
                mono = x[:BANK_RATE//3].mean(axis=1)
                peak = abs(np.fft.rfft(mono*np.hanning(len(mono)), BANK_RATE)).argmax()
                self.assertAlmostEqual(peak, meta["hz"], delta=.6, msg=name)
                target = 440*2**((meta["root"]-69)/12)
                rendered = mix_project(score(harp(name.split("_")[0], pitch=target, duration=.5,
                                                  velocity=90 if name.endswith("loud") else 70)))
                note = rendered[:RATE//3].mean(axis=1)
                tuned = abs(np.fft.rfft(note*np.hanning(len(note)), RATE)).argmax()
                self.assertAlmostEqual(tuned, target, delta=1, msg=name)

    def test_direction_rotation_and_speed(self):
        slow = harp("glissando", duration=.8, direction="down")
        fast = dict(slow, speed=1.4)
        used = set()
        result = mix_project(score(dict(fast, at=1), slow), harp_takes=used)
        self.assertEqual(used, {"glissando_down_0", "glissando_down_1"})
        np.testing.assert_array_equal(result[:RATE], mix_project(score(slow))[:RATE])
        self.assertFalse(np.array_equal(result[:RATE], mix_project(score(fast))[:RATE]))
        self.assertFalse(result[round(.8*RATE):RATE].any())
        used.clear()
        mix_project(score(harp("glissando", direction="up_down"), harp("arpeggio")), harp_takes=used)
        self.assertEqual(used, {"glissando_up_down_0", "arpeggio"})

    def test_piano_and_harp_sweeps_keep_separate_takes(self):
        piano = dict(voice="piano", articulation="glissando", duration=.1)
        sweep = harp("glissando", duration=.1)
        both = mix_project(score(piano, sweep))
        np.testing.assert_allclose(both, mix_project(score(piano))+mix_project(score(sweep)))
        self.assertFalse(np.array_equal(mix_project(score(piano)), mix_project(score(sweep))))

    def test_rolled_chord_timing_and_parts(self):
        roll = harp("arpeggio", duration=1, pitches=["G4", "C3"], spread=.25, release=0)
        low = dict(voice="harp", duration=1, pitch="C3", velocity=73, release=0)
        high = dict(low, pitch="G4", velocity=80, duration=.75, at=.25)
        actual = mix_project(score(roll))
        np.testing.assert_allclose(actual, mix_project(score(low, high))/np.sqrt(2), atol=1e-14)
        self.assertFalse(np.array_equal(actual, mix_project(score(dict(roll, direction="down")))))
        project = score(dict(part="h", duration=1, pitches=["G3", "C2"]))
        project["parts"] = {"h": {"layers": [dict(voice="harp", octave=1, articulation="arpeggio",
                                                   spread=.25, release=0)]}}
        self.assertNotIn("pitch", expand(project)[0]["events"][0])
        np.testing.assert_array_equal(actual, mix_project(project))
        loop = dict(kind="bgm", length=4, bpm=120, events=[dict(roll, spread=.5, duration=2)])
        np.testing.assert_array_equal(actual, mix_project(loop))

    def test_recorded_damping_and_harmonic_layers(self):
        used = set()
        muted = mix_project(score(harp("mute", pitch="D3")), harp_takes=used)
        self.assertGreater(muted[RATE//8:RATE//4].std(), 5*muted[round(.39*RATE):RATE//2].std())
        self.assertFalse(muted[RATE//2:].any())
        self.assertEqual(used, {"mute_50"})
        used.clear()
        note = harp("harmonic", pitch="A4", duration=.8)
        for v in (82, 83):
            x = mix_project(score(dict(note, velocity=v)), harp_takes=used)
            self.assertGreater(x[RATE//2:3*RATE//4].std(), .001)
            mono = x[:RATE].mean(axis=1)
            peak = abs(np.fft.rfft(mono*np.hanning(RATE))).argmax()
            self.assertAlmostEqual(peak, 440, delta=3)
        self.assertEqual(used, {"harmonic_soft", "harmonic_loud"})

    def test_loop_wrap_and_provenance(self):
        event = harp("glissando", at=.75, duration=.5)
        loop = mix_project(dict(kind="bgm", length=1, bpm=60, events=[event]))
        np.testing.assert_array_equal(loop[:RATE//4], mix_project(score(event))[RATE:5*RATE//4])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"harp.wav"
            report = render(score(harp("arpeggio")), path)
            self.assertEqual(report["harp_adaptations"], [])
            self.assertEqual(report["harp_takes"], ["arpeggio"])
            report = render(preset("waterlily", bars=4), path)
            self.assertEqual({a.split()[0] for a in report["harp_adaptations"]},
                             {"arpeggio"})
            self.assertTrue(Path(report["credits"]).is_file())

    def test_reject_incompatible_controls(self):
        for event in (harp("mute"), harp("mute", pitch="C1"), harp("harmonic", pitch="B6", duration=1),
                      harp("glissando", pitch="C4"), harp("glissando", direction="left"),
                      harp("glissando", speed=0), harp("arpeggio", direction="down"),
                      harp("arpeggio", pitches=["C4"], duration=1), harp("arpeggio", pitches=["D3", "D4"]),
                      harp("arpeggio", pitches=["C4", "G4"], spread=.5, duration=.5),
                      harp("arpeggio", pitches=["C1", "G4"], duration=.8), harp("pedal_noise")):
            with self.subTest(event=event), self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(score(event))
