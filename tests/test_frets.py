import unittest

import numpy as np

from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import FRETTED


def phrase(**kwargs):
    return dict(voice="acoustic_guitar", string=2, fret=3, duration=1.2) | kwargs


def render(*events):
    return mix_project(dict(kind="sfx", length=2, events=list(events)))


def window(x, start, end):
    return x[round(start*RATE):round(end*RATE)].mean(axis=1)


def spectrum(x, start, end):
    mono = window(x, start, end)
    return abs(np.fft.rfft(mono*np.hanning(len(mono)), RATE))


class FretTests(unittest.TestCase):
    def test_slide_crosses_intermediate_frets_in_both_directions(self):
        for origin, target in [(3, 7), (7, 3)]:
            move = dict(at=.3, fret=target, technique="slide", slide_ms=300)
            x = render(phrase(fret=origin, moves=[move]))
            pitches = [np.argmax(spectrum(x, a, b)) for a, b in
                       [(.1, .26), (.427, .473), (.72, .93)]]
            expected = [294, 330, 370]
            np.testing.assert_allclose(pitches, expected if origin == 3 else expected[::-1], atol=5)

    def test_legato_changes_pitch_without_new_pick(self):
        for voice in FRETTED:
            guitar = voice.endswith("_guitar")
            string = 2 if guitar else 3
            first = phrase(voice=voice, string=string)
            moves = [dict(at=.32, fret=5, technique="hammer_on"),
                     dict(at=.78, fret=3, technique="pull_off")]
            x = render(dict(first, moves=moves))
            y = render(first)
            np.testing.assert_array_equal(x[:int(.32*RATE)], y[:int(.32*RATE)])
            for start, hz in [(.1, 294 if guitar else 65), (.45, 330 if guitar else 73),
                              (.86, 294 if guitar else 65)]:
                spec = spectrum(x, start, start+.18)
                # The bass DI's strongest partial can be a harmonic.
                self.assertLess(abs(np.argmax(spec)/hz-round(np.argmax(spec)/hz)), .055)
                self.assertGreater(spec[hz-2:hz+3].max(), spec.max()*.07)
            repicked = render(dict(first, duration=.32), dict(first, at=.32, fret=5))
            self.assertLess(np.std(window(x, .32, .38)), np.std(window(repicked, .32, .38)))

    def test_loop_and_relative_beat_timing(self):
        e = phrase(at=1.5, duration=1.5, moves=[dict(at=.6, fret=5, technique="slide", slide_ms=100)])
        loop = mix_project(dict(kind="bgm", bpm=120, length=2, events=[e]))
        # The next pass strikes the same string at 1.75s, limiting release to .25s.
        s = dict(e, at=.75, duration=.75, release=.25, moves=[dict(e["moves"][0], at=.3)])
        full = render(s)
        np.testing.assert_allclose(loop, full[:RATE]+full[RATE:])

    def test_double_stop(self):
        x = phrase(string=1, moves=[dict(at=.3, technique="slide", fret=5)])
        y = phrase(string=2, moves=[dict(at=.3, technique="slide", fret=5)])
        together = render(x, y)
        spec = spectrum(together, .58, .88)
        for target in (330, 440):
            self.assertGreater(spec[target-4:target+5].max(), .1*spec.max())

    def test_open_string_and_limits(self):
        x = render(phrase(fret=0, moves=[dict(at=.2, technique="hammer_on", fret=3),
                                        dict(at=.53, technique="pull_off", fret=0)]))
        self.assertLess(abs(np.argmax(spectrum(x, .7, 1))-247), 4)
        for bad in [dict(string=7), dict(fret=-1), dict(pitch="D4"), dict(voice="piano"),
                    dict(voice="finger_bass", string=1, fret=6)]:
            with self.assertRaises(ValueError):
                render(phrase(**bad))
        for bad in [dict(technique="pull_off"), dict(technique="slide", fret=0),
                    dict(fret=3), dict(technique="hammer_on", fret=2),
                    dict(slide_ms=0), dict(at=1.19), dict(technique="unknown")]:
            move = dict(at=.25, technique="slide", fret=5) | bad
            with self.assertRaisesRegex(ValueError, r"moves\[0\]"):
                render(phrase(moves=[move]))

    def test_same_string_and_moves_do_not_overlap(self):
        with self.assertRaises(ValueError):
            render(phrase(), phrase(at=.45))
        with self.assertRaises(ValueError):
            render(phrase(moves=[dict(at=.25, technique="slide", fret=7, slide_ms=150),
                                 dict(at=.32, technique="pull_off", fret=5)]))
        with self.assertRaises(ValueError):
            render(phrase(voice="finger_bass"), phrase(voice="pick_bass"))
