from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.marimba import ARTICULATIONS, catalog


def stroke(style, **options):
    return dict(voice="marimba", pitch="C4", articulation=style) | options


def score(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class MarimbaTests(unittest.TestCase):
    def test_recording_map_and_closing_pairs(self):
        bank = "marimba_techniques"
        data = catalog()
        self.assertEqual(names(bank), {m["sample"] for m in data.values()})
        self.assertEqual(Counter(m["articulation"] for m in data.values()),
                         dict(single_stroke=30, double_stroke=25, roll=30, dead_stroke=25))
        for name, m in data.items():
            x = sample(bank, m["sample"])[m.get("offset", 0):]
            self.assertEqual(x.shape, (m["frames"], 2))
            self.assertTrue(x.any(), name)
            target = 440*2**((m["root"]-69)/12)
            self.assertAlmostEqual(m["hz"]/target, 1, delta=.05)
            if m["articulation"] == "double_stroke":
                roll = data[m["sample"]]
                self.assertEqual(roll["articulation"], "roll")
                self.assertEqual(m["file"], roll["file"])
                self.assertEqual(m["start_ms"]+m["last_ms"], roll["start_ms"]+roll["last_ms"])
                # Mallet noise above the fundamentals identifies both transients.
                windows = np.lib.stride_tricks.sliding_window_view(x[:9000].mean(axis=1), 384)[::32]
                energy = abs(np.fft.rfft(windows*np.hanning(384), axis=1))[:, 34:].sum(axis=1)
                self.assertAlmostEqual(energy[50:].argmax()+50-energy[:25].argmax(),
                                       m["gap_ms"], delta=6, msg=name)

    def test_timing_moves_the_second_hit_with_its_tail(self):
        def pair(gap):
            return mix_project(score(stroke("double_stroke", gap_ms=gap)))
        early, late = pair(65), pair(160)
        np.testing.assert_array_equal(early[:RATE//40], late[:RATE//40])
        shift = round(.095*RATE)
        start = round(.07*RATE)
        np.testing.assert_array_equal(early[start:-shift], late[start+shift:])
        self.assertGreater(early[start:RATE//4].std(), .005)
        self.assertFalse(np.array_equal(early, late))

    def test_stopping_the_bar_and_dynamic_layers(self):
        dead = mix_project(score(stroke("dead_stroke")))
        normal = mix_project(score(stroke("single_stroke")))
        self.assertGreater(normal[RATE//4:RATE//3].std(), 4*dead[RATE//4:RATE//3].std())
        self.assertFalse(dead[RATE//2:].any())
        used = set()
        for level in (50, 85, 103):
            mix_project(score(stroke("single_stroke", velocity=level)), marimba_takes=used)
        self.assertEqual(used, {"single_stroke_60_pp", "single_stroke_60_mf", "single_stroke_60_ff"})
        for style in ARTICULATIONS:
            for pitch in ("F2", "C7"):
                self.assertTrue(mix_project(score(stroke(style, pitch=pitch))).any())

    def test_short_and_extended_rolls(self):
        for duration in (.42, 8.3):
            e = stroke("roll", pitch="C5", duration=duration, release=.4)
            sound = mix_project(score(e, length=9))
            end = round(duration*RATE)
            self.assertGreater(sound[end-RATE//5:end].std(), .005)
            self.assertGreater(sound[end:end+RATE//15].std(), .001)
            self.assertFalse(sound[end+round(.4*RATE):].any())
            self.assertTrue(np.isfinite(sound).all())
        dry = mix_project(score(stroke("roll", duration=.3, release=0)))
        self.assertFalse(dry[round(.3*RATE):].any())

    def test_wrap_parts_and_report(self):
        event = stroke("double_stroke", at=.8, duration=.4, gap_ms=134, release=.1)
        continuous = mix_project(score(event))
        loop = mix_project(dict(kind="bgm", bpm=60, length=1, events=[event]))
        np.testing.assert_array_equal(loop[:RATE//2], continuous[RATE:RATE+RATE//2])
        layered = score(dict(part="pair", at=.8, pitch="C3", duration=.4))
        layered["parts"] = {"pair": {"layers": [dict(voice="marimba", octave=1,
            articulation="double_stroke", gap_ms=134, release=.1)]}}
        np.testing.assert_array_equal(continuous, mix_project(layered))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"demo.wav"
            report = render(preset("raindrops", bars=4), path)
            self.assertEqual({catalog()[name]["articulation"] for name in report["marimba_takes"]},
                             set(ARTICULATIONS))
            self.assertIn("double_stroke", report["marimba_adaptations"][0])
            self.assertNotIn("marimba_takes", render(score(
                dict(voice="marimba", pitch="A4", duration=.2)), path))

    def test_reject_invalid_strokes(self):
        for event in (stroke("roll", pitch="E2"), stroke("dead_stroke", pitch="C#7"),
                      stroke("roll", gap_ms=100), stroke("single_stroke", release=.2),
                      stroke("double_stroke", gap_ms=59), stroke("double_stroke", gap_ms=181),
                      stroke("double_stroke", gap_ms=True), stroke("glissando"),
                      dict(voice="marimba", articulation="single_stroke")):
            with self.subTest(event=event), self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(score(event))
