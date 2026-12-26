import unittest

import numpy as np

from synthdive import preset
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.foley import BANKS, NOISE, catalog, hit


def play(length=1, **kwargs):
    event = dict(voice="foley", clip="mouse") | kwargs
    return mix_project(dict(kind="sfx", length=length, events=[event]))


def centroid(mix):
    spectrum = np.abs(np.fft.rfft(mix.mean(axis=1)))
    return (spectrum * np.fft.rfftfreq(len(mix), 1/RATE)).sum() / spectrum.sum()


class FoleyTests(unittest.TestCase):
    def test_every_clip_is_credited_and_plays(self):
        with np.load(BANKS / "foley.npz") as bank:
            self.assertEqual(set(bank.files), set(catalog()) - set(NOISE))
        for name, info in catalog().items():
            with self.subTest(clip=name):
                self.assertEqual(info["license"], "CC0 1.0")
                self.assertIn(info["category"], ("nature", "ambient", "moving", "electronic"))
                self.assertIn("generated" if name in NOISE else "freesound.org", info["source"])
                mix = play(10, clip=name)
                end = np.nonzero(np.abs(mix).max(axis=1) > 1e-4)[0][-1] / RATE
                self.assertAlmostEqual(end, info["seconds"], delta=.08)

    def test_covers_the_modx_recorded_waveforms(self):
        # Seashore, Stream, RainLoop, Rainmaker, Thunder, Bird, Swarm, Shower, Door Squeak, Glass,
        # Telephone, TelRing, Heart Beat, Helicopter, Police, Applause, Gunshot, Bomb, Tape Rewind.
        modx = ("seashore stream rain rainmaker thunder birds swarm shower door_creak glass "
                "phone_tone phone_ring heartbeat helicopter police applause gunshot bomb tape_rewind")
        self.assertLessEqual(set(modx.split()), set(catalog()))

    def test_start_lands_on_a_hit(self):
        for index in range(4):
            mix = play(start=hit("mouse", index), duration=.03)
            self.assertLess(np.abs(mix).max(axis=1).argmax(), .012*RATE)

    def test_rate_and_filters_reshape_the_sound(self):
        plain = play(clip="door_latch")
        fast = play(clip="door_latch", rate=2)
        self.assertGreater(centroid(fast), 1.3*centroid(plain))
        self.assertLess(centroid(play(clip="door_latch", lowpass=600)), .5*centroid(plain))
        self.assertGreater(centroid(play(clip="door_latch", highpass=3000)), 1.5*centroid(plain))
        short = play(clip="door_latch", decay=.01)
        self.assertLess(np.std(short[RATE//10:]), .05*np.std(plain[RATE//10:]))
        for reverse, low, high in ((False, 0, .02), (True, .1, .12)):
            peak = np.abs(play(duration=.1, reverse=reverse)).max(axis=1).argmax() / RATE
            self.assertTrue(low <= peak <= high, peak)

    def test_ambient_beds_repeat_without_gaps(self):
        mix = play(20, clip="crickets", duration=20, release=0)
        level = mix.reshape(40, -1).std(axis=1)
        self.assertGreater(level.min(), .4*np.median(level))
        self.assertLess(np.abs(play(5, clip="door_latch", duration=5)[RATE:]).max(), 1e-9)

    def test_cutoff_glides_and_resonates(self):
        def halves(**kwargs):
            mix = play(2, clip="white_noise", duration=2, release=0, **kwargs)
            return centroid(mix[:RATE]), centroid(mix[RATE:])
        first, second = halves(lowpass=8000, lowpass_end=300)
        self.assertGreater(first, 3*second)
        first, second = halves(highpass=200, highpass_end=6000)
        self.assertGreater(second, 1.1*first)
        ring = play(1, clip="white_noise", duration=1, lowpass=1000, resonance=1)
        flat = play(1, clip="white_noise", duration=1, lowpass=1000)
        band = lambda mix: np.abs(np.fft.rfft(mix[:, 0]))[900:1100].mean() / np.abs(np.fft.rfft(mix[:, 0]))[100:500].mean()
        self.assertGreater(band(ring), 5*band(flat))
        # A constant cutoff gives the same sound through either filter path.
        np.testing.assert_allclose(play(clip="door_latch", lowpass=900, resonance=1e-9)[4800:-4800],
                                   play(clip="door_latch", lowpass=900)[4800:-4800], atol=.02)

    def test_swell_rolls_level_and_brightness(self):
        mix = play(4, clip="pink_noise", duration=4, release=0, attack=0, lowpass=500,
                   swell=.25, swell_depth=.9, swell_cutoff=3)
        parts = mix.reshape(8, -1, 2)
        level = parts.std(axis=(1, 2))
        self.assertGreater(level[3:5].mean(), 4*level[[0, 7]].mean())
        self.assertGreater(centroid(parts[4]), 1.5*centroid(parts[0]))
        for name in ("gust", "surf"):
            sound = mix_project(preset(name, 2))
            self.assertGreater(len(sound), 3*RATE)
            self.assertGreater(sound[len(sound)//3:len(sound)//2].std(), 3*sound[:RATE//4].std())

    def test_loop_wraps(self):
        event = dict(voice="foley", clip="door_latch", at=.3)
        loop = mix_project(dict(kind="bgm", bpm=60, length=.5, events=[event]))
        linear = mix_project(dict(kind="sfx", length=1.5, events=[event]))
        np.testing.assert_allclose(loop, linear.reshape(3, -1, 2).sum(axis=0), atol=1e-12)

    def test_layers_with_synth_voices_and_presets(self):
        blip = dict(voice="sine", pitch=1800, duration=.04, gain=.2)
        both = mix_project(dict(kind="sfx", length=.2, events=[
            dict(voice="foley", clip="switch_on", duration=.1), blip]))
        only = mix_project(dict(kind="sfx", length=.2, events=[blip]))
        self.assertGreater(np.std(both - only), 0)
        click = mix_project(preset("click", 5))
        self.assertLess(len(click), .15*RATE)
        self.assertLess(np.abs(click).max(axis=1).argmax(), .01*RATE)
        self.assertFalse(np.array_equal(click, mix_project(preset("click", 6))))
        for name in ("toggle", "latch"):
            self.assertGreater(np.abs(mix_project(preset(name))).max(), .1)

    def test_validation(self):
        for bad in [dict(clip="laser_sword"), dict(clip=None), dict(pitch=440), dict(rate=5),
                    dict(start=9), dict(reverse=1), dict(lowpass=5), dict(decay=0),
                    dict(duration=2), dict(at=1), dict(resonance=2),
                    dict(swell_depth=.5), dict(lowpass_end=0), dict(swell=0)]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(**bad)
