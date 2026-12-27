from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import hz, mix_project
from synthdive.instruments import names, sample
from synthdive.orchestral_percussion import BRIGHT_ARTICULATIONS, GLOCK_RANGES, bright_catalog
from synthdive.parts import expand
from synthdive.presets import BRIGHT_DEMOS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class BrightPercussionTests(unittest.TestCase):
    def test_real_takes_and_markers(self):
        data = bright_catalog()
        self.assertEqual(names("bright_percussion"), set(data))
        self.assertEqual(Counter(m["voice"] for m in data.values()),
                         dict(timbales=16, cowbell=29, claves=18, glockenspiel=53, wind_chimes=9))
        self.assertEqual(len({(m["file"], m["offset"]) for m in data.values()}), len(data))
        for key, m in data.items():
            with self.subTest(key=key):
                pcm = sample(m["bank"], key)
                self.assertEqual(pcm.shape, (m["frames"], 2))
                self.assertEqual(pcm.dtype, np.int16)
                self.assertGreater(abs(pcm).max(), 500)
                self.assertEqual(m["license"], "CC0-1.0")
                self.assertTrue(m.get("source") or m.get("library"))
                style = m["articulation"]
                self.assertIn(style, BRIGHT_ARTICULATIONS[m["voice"]])
                if m["voice"] == "glockenspiel":
                    self.assertEqual("hz" in m, style in GLOCK_RANGES)
                    self.assertEqual("sweep_end" in m, style not in GLOCK_RANGES)
                if "sweep_end" in m:
                    self.assertTrue(0 < m["sweep_end"] < len(pcm))
                    self.assertGreater(pcm[m["sweep_end"]:].std(), 10)

    def test_measured_bar_tuning_and_velocity_layers(self):
        for style, notes in [("hit", ("G5", "A6", "F#7", "C8")), ("plastic_mallet", ("C6", "F6", "G7"))]:
            for note in notes:
                with self.subTest(style=style, note=note):
                    event = dict(voice="glockenspiel", pitch=note, articulation=style)
                    x = mix_project(sfx(event))
                    spectrum = abs(np.fft.rfft(x[:RATE].mean(axis=1)))
                    target = round(hz(note))
                    self.assertGreater(spectrum[target-2:target+3].max(), .12*spectrum.max())
        for velocity, level in [(57, 1), (58, 58), (95, 58), (96, 96)]:
            used = set()
            mix_project(sfx(dict(voice="glockenspiel", pitch="C7", velocity=velocity)), percussion_takes=used)
            self.assertEqual([bright_catalog()[k]["dynamic"] for k in used], [level])

    def test_chronological_round_robin(self):
        for voice, style, count in (("timbales", "high_short", 4), ("claves", "side", 6),
                                    ("cowbell", "hit", 2), ("glockenspiel", "fast_glissando_down", 4)):
            events = [dict(at=i, voice=voice, articulation=style, duration=.4, release=0)
                      for i in range(count+1)]
            used = set()
            x = mix_project(sfx(*reversed(events), length=count+1), percussion_takes=used)
            self.assertEqual(len(used), count)
            self.assertFalse(np.array_equal(x[:RATE], x[RATE:2*RATE]))
            np.testing.assert_array_equal(x[:RATE], x[-RATE:])

    def test_retimed_sweeps_keep_the_same_decay(self):
        for voice, style in (("glockenspiel", "glissando_up"), ("wind_chimes", "fast_up"),
                             ("wind_chimes", "long_down")):
            event = dict(voice=voice, articulation=style, release=.6)
            x = mix_project(sfx(dict(event, duration=.5)))
            y = mix_project(sfx(dict(event, duration=1.5), length=3))
            self.assertGreater(x[RATE//2:RATE].std(), .0001)
            self.assertFalse(x[round(1.1*RATE):].any())
            np.testing.assert_array_equal(x[RATE//2:], y[3*RATE//2:])

    def test_ring_wraps_many_times(self):
        e = dict(voice="wind_chimes", articulation="up", at=.25, duration=.5, release=2)
        x = mix_project(sfx(e, length=3))
        loop = mix_project(dict(kind="bgm", bpm=120, length=1, events=[dict(e, at=.5, duration=1)]))
        np.testing.assert_allclose(loop, x.reshape(6, RATE//2, 2).sum(axis=0), atol=1e-10)

    def test_parts_handle_pitched_and_fixed_gestures(self):
        events = [dict(part="bells", pitch="C5", velocity=94),
                  dict(part="bells", at=.5, articulation="pentatonic_down", velocity=73)]
        layers = [dict(voice="glockenspiel", octave=1), dict(voice="cowbell", velocity_limit=[90, 127])]
        score = dict(sfx(*events), parts={"bells": dict(layers=layers)})
        pitched, bell, sweep = expand(score)[0]["events"]
        self.assertEqual(pitched["pitch"], "C6")
        self.assertNotIn("pitch", bell)
        self.assertNotIn("pitch", sweep)
        self.assertTrue(mix_project(score).any())

    def test_invalid_fields_and_ranges(self):
        for event in (dict(voice="glockenspiel"), dict(voice="glockenspiel", pitch="F#5"),
                      dict(voice="glockenspiel", articulation="plastic_mallet", pitch="G#7"),
                      dict(voice="glockenspiel", articulation="glissando_up", pitch="C6"),
                      dict(voice="claves", pitch="A5"), dict(voice="timbales", velocity=130),
                      dict(voice="cowbell", articulation="rimshot"), dict(voice="wind_chimes", release=1)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(event))

    def test_presets_cover_all_voices_and_articulations(self):
        data = bright_catalog()
        with tempfile.TemporaryDirectory() as tmp:
            for voice in BRIGHT_DEMOS:
                report = render(preset(voice), Path(tmp)/"demo.wav")
                self.assertTrue(Path(report["credits"]).exists())
                takes = [data[k] for k in report["percussion_takes"]]
                self.assertEqual({m["articulation"] for m in takes}, set(BRIGHT_ARTICULATIONS[voice]))
                self.assertTrue(all(m["voice"] == voice for m in takes))
            report = render(preset("lanterns", bars=1), Path(tmp)/"loop.wav")
            self.assertEqual({data[k]["voice"] for k in report["percussion_takes"]}, set(BRIGHT_DEMOS))
