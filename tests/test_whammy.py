import unittest

import numpy as np

from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.whammy import motion


def note(**options):
    return dict(voice="electric_guitar", articulation="pinch_harmonic", pitch="B5",
                duration=1.2, release=0) | options


def play(event):
    return mix_project(dict(kind="sfx", length=2, events=[event]))


class WhammyTests(unittest.TestCase):
    def test_arm_stops_at_reversals_and_holds_the_last_value(self):
        points = [[0, 0], [.12, -6], [.37, -36], [.4, -35], [.69, 7], [.74, 1]]
        curve = motion(points, 1, RATE)
        for (a, start), (b, end) in zip(points, points[1:]):
            segment = curve[round(a*RATE):round(b*RATE)+1]
            self.assertEqual(segment[0], start)
            self.assertEqual(segment[-1], end)
            self.assertTrue(np.all(np.diff(segment)*np.sign(end-start) >= -1e-10))
        self.assertTrue(np.all(curve[round(.74*RATE):] == 1))

    def test_neutral_bar_preserves_attack_sustain_and_release(self):
        for style, pitch in (("picking", "A4"), ("pinch_harmonic", "B5")):
            event = note(articulation=style, pitch=pitch, release=.18)
            flat = dict(event, whammy=[[0, 0], [1, 0]])
            np.testing.assert_array_equal(play(event), play(flat))

    def test_a_single_attack_dives_two_octaves_and_returns(self):
        points = [[0, 0], [.21, 0], [.42, -24], [.67, -24], [.93, 0]]
        for style, pitch, hz in (("pinch_harmonic", "B5", 988), ("picking", "A4", 440)):
            event = note(articulation=style, pitch=pitch)
            x = play(dict(event, whammy=points))
            attack = round(.21*RATE)
            np.testing.assert_array_equal(x[:attack], play(event)[:attack])
            for time, target in ((.05, hz), (.45, hz/4), (.99, hz)):
                i = round(time*RATE)
                block = x[i:i+7200, 0]
                spec = abs(np.fft.rfft(block*np.hanning(len(block)), RATE))
                # The fourth partial can dominate the picked string.
                lo, hi = round(.6*target), round(1.4*target)
                peak = lo+np.argmax(spec[lo:hi])
                self.assertAlmostEqual(peak, target, delta=.07*target)
                self.assertGreater(spec[peak], .08*spec.max())

    def test_bgm_uses_relative_beats_through_the_loop_boundary(self):
        points = [[0, 0], [.2, -32], [.65, 3], [1, 0]]
        linear = play(note(whammy=points))
        event = note(at=3, duration=2.4, whammy=[[2*t, p] for t, p in points])
        loop = mix_project(dict(kind="bgm", length=4, bpm=120, events=[event]))
        np.testing.assert_array_equal(loop, np.roll(linear, -RATE//2, axis=0))

    def test_invalid_controls_and_articulations(self):
        for bad in (None, [], [[0, 0]], [[0, 1], [.5, -1]], [[.1, 0], [.5, 1]],
                    [[0, 0], [.5, 8]], [[0, 0], [.5, -37]], [[0, 0], [.5, True]],
                    [[0, 0], [.5, float("nan")]], [[0, 0], [.8, 1], [.5, 2]],
                    [[0, 0], [1.3, 1]], [[0, 0], [1e-8, -2]], [[0, 0], [.1]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                play(note(whammy=bad))
        points = [[0, 0], [.5, -12]]
        picked = dict(voice="electric_guitar", articulation="picking", string=2,
                      fret=12, duration=1.2, whammy=points)
        for event in (note(voice="pick_bass", pitch="A3", whammy=points),
                      dict(picked, articulation="power_chord", string=6),
                      dict(picked, vibrato_cents=20),
                      dict(picked, moves=[dict(at=.5, technique="hammer_on", fret=13)])):
            with self.subTest(event=event), self.assertRaises(ValueError):
                play(event)
