import unittest

import numpy as np

from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import PROGRAMS, WINDS


def strike(voice="piano", **kwargs):
    pitch = "C2" if voice.endswith("_bass") else "A2" if voice in ("tuba", "timpani") else "A4"
    if voice == "glockenspiel":
        pitch = "A6"
    event = dict(voice=voice, pitch=pitch, duration=.35) | kwargs
    return mix_project(dict(kind="sfx", length=1, events=[event]))


class InstrumentTests(unittest.TestCase):
    def test_same_register_and_stereo(self):
        for voice in PROGRAMS:
            with self.subTest(voice=voice):
                mix = strike(voice)
                spectrum = np.abs(np.fft.rfft(mix.mean(axis=1)))
                if voice.endswith("_bass"):
                    # Mono DI recordings, with a prominent second harmonic.
                    np.testing.assert_allclose(mix[:, 0], mix[:, 1])
                    self.assertGreater(spectrum[64:68].max(), .1*spectrum.max())
                elif voice == "timpani":
                    # The principal tone sounds with its fifth and octave partials.
                    self.assertGreater(spectrum[107:114].max(), .3*spectrum.max())
                    self.assertFalse(np.allclose(mix[:, 0], mix[:, 1]))
                elif voice in WINDS:
                    # A blown note can carry more energy in an overtone than in its fundamental.
                    ratio = np.argmax(spectrum) / (110 if voice == "tuba" else 440)
                    self.assertGreaterEqual(round(ratio), 1)
                    self.assertLess(abs(ratio - round(ratio)), .02)
                    self.assertFalse(np.allclose(mix[:, 0], mix[:, 1]))
                else:
                    fundamental = 1760 if voice == "glockenspiel" else 440
                    self.assertLess(abs(np.argmax(spectrum) - fundamental), 6)
                    if voice == "electric_guitar":
                        np.testing.assert_allclose(mix[:, 0], mix[:, 1])
                    elif voice != "acoustic_guitar":
                        self.assertFalse(np.allclose(mix[:, 0], mix[:, 1]))

    def test_velocity_changes_timbre_and_level(self):
        for voice in PROGRAMS:
            with self.subTest(voice=voice):
                soft = strike(voice, velocity=39)
                hard = strike(voice, velocity=115)
                self.assertGreater(np.std(hard), 2*np.std(soft))
                self.assertLess(np.corrcoef(soft.ravel(), hard.ravel())[0, 1], .99)

    def test_release_wraps_multiple_times(self):
        event = dict(voice="piano", pitch="E4", duration=.1, release=.6, at=.15)
        loop = mix_project(dict(kind="bgm", bpm=60, length=.2, events=[event]))
        linear = mix_project(dict(kind="sfx", length=1, events=[event]))
        self.assertGreater(np.std(linear[RATE//4:]), 0)
        np.testing.assert_allclose(loop, linear.reshape(5, -1, 2).sum(axis=0))

    def test_room_is_circular(self):
        event = dict(voice="harp", duration=.1, release=0, pitch="D4")
        def play(start):
            return mix_project(dict(kind="bgm", bpm=60, length=.5, room=.25,
                                    events=[dict(event, at=start)]))
        np.testing.assert_allclose(play(.4), np.roll(play(0), int(.4*RATE), axis=0), atol=1e-10)

    def test_validation(self):
        for bad in [dict(pitch="C0"), dict(velocity=128), dict(velocity=2.5),
                    dict(release=-1), dict(end_pitch="C4"), dict(voice="pluck", velocity=32)]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                strike(**bad)
