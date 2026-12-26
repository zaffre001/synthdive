from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.electric import catalog
from synthdive.engine import mix_project
from synthdive.instruments import sample


def note(**options):
    return dict(voice="electric_guitar", duration=1, release=.1) | options


def play(*events):
    return mix_project(dict(kind="sfx", length=3, events=list(events)))


class RecordedElectricTests(unittest.TestCase):
    def test_recorded_bank(self):
        counts = Counter(m["articulation"] for m in catalog().values())
        self.assertEqual(counts, dict(palm_mute=61, bend=55, tremolo_picking=18))
        for name, meta in catalog().items():
            x = sample("electric_techniques", name)
            self.assertEqual(name+".wav", meta["file"])
            self.assertGreater(np.std(x), 100)
            if meta["articulation"] != "palm_mute":
                self.assertTrue(0 < meta["loop_start"] < len(x)-2)

    def test_bend_motion_and_sustained_arrival(self):
        for delta, pitch, start in [(2, "D4", 294), (-2, "E4", 330), (1, "C4", 262),
                                    (-1, "C#4", 277), (3, "B4", 494)]:
            with self.subTest(bend=delta):
                x = play(note(articulation="bend", pitch=pitch, bend_semitones=delta,
                              duration=2.5))[:, 0]
                for t, f in [(.003, start), (.78, start*2**(delta/12)), (2.2, start*2**(delta/12))]:
                    # The wide bend is already moving after the first 30 ms.
                    window = .030 if t < .1 else .075
                    data = x[round(RATE*t):round(RATE*(t+window))]
                    amp = abs(np.fft.rfft(data*np.hanning(len(data)), RATE))
                    candidates = np.arange(round(.9*f), round(1.1*f))
                    peak = candidates[np.argmax(amp[candidates]+amp[2*candidates])]
                    self.assertLess(abs(peak-f), f*.025)

    def test_prebend_fret_uses_destination(self):
        event = note(articulation="bend", bend_semitones=-2)
        a = play(dict(event, string=3, fret=7))
        b = play(dict(event, pitch="E4"))
        np.testing.assert_allclose(a, b, atol=1e-10)

    def test_palm_mute_alias_and_alternation(self):
        muted = note(pitch="E2", articulation="palm_mute", duration=.33)
        hit = play(muted)
        np.testing.assert_array_equal(hit, play(note(string=6, fret=0, muted=True, duration=.33)))
        self.assertLess(np.std(hit[RATE//3:]), .05*np.std(hit[:RATE//6]))
        x = play(*(dict(muted, at=i*.5) for i in reversed(range(4))))
        a, b, c, repeat = x[:2*RATE, 0].reshape(4, -1)
        np.testing.assert_array_equal(a, repeat)
        self.assertFalse(np.array_equal(a, b))
        self.assertFalse(np.array_equal(b, c))

    def test_tremolo_sustain_and_stop(self):
        x = play(note(pitch="E4", articulation="tremolo_picking", duration=2.5, release=5))
        self.assertGreater(np.std(x[2*RATE:round(2.45*RATE)]), .005)
        self.assertFalse(np.any(x[round(2.53*RATE):]))

    def test_report_and_validation(self):
        with tempfile.TemporaryDirectory() as d:
            result = render(preset("overdrive", bars=4), Path(d)/"score.wav")
            self.assertEqual({catalog()[k]["articulation"] for k in result["electric_takes"]},
                             {"bend", "palm_mute", "tremolo_picking"})
        for options in (dict(voice="acoustic_guitar"), dict(bend_semitones=True),
                        dict(bend_semitones=0), dict(bend_semitones=-3), dict(muted=True),
                        dict(pitch="E2"), dict(vibrato_cents=15), dict(articulation=[]),
                        dict(articulation="palm_mute", bend_semitones=1)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(note(articulation="bend", pitch="D4") | options)
