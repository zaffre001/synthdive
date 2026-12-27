from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.orchestral_percussion import HAND_ARTICULATIONS, hand_catalog
from synthdive.parts import expand
from synthdive.presets import HAND_DEMOS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class HandPercussionTests(unittest.TestCase):
    def test_samples_and_markers(self):
        data = hand_catalog()
        self.assertEqual(names("hand_percussion"), set(data))
        self.assertEqual(Counter(m["voice"] for m in data.values()),
                         dict(tambourine=18, orchestral_triangle=13, shaker=25))
        self.assertEqual(len({(m["file"], m["offset"]) for m in data.values()}), len(data))
        for key, m in data.items():
            with self.subTest(key=key):
                x = sample(m["bank"], key)
                self.assertEqual(x.shape, (m["frames"], 2))
                self.assertGreater(abs(x).max(), 500)
                self.assertIn(m["articulation"], HAND_ARTICULATIONS[m["voice"]])
                self.assertEqual("peak" in m, m["articulation"] == "crescendo")
                self.assertEqual("end" in m, m["articulation"].endswith("roll"))
                for marker in ("peak", "end"):
                    if marker in m:
                        self.assertTrue(0 < m[marker] < len(x))
                        self.assertTrue(x[m[marker]:].any())

    def test_triangle_wave_and_instrument(self):
        synth = dict(voice="triangle", pitch="A4", duration=.5)
        takes = set()
        x = mix_project(sfx(synth, length=1), percussion_takes=takes)
        self.assertFalse(takes)
        self.assertEqual(abs(np.fft.rfft(x[:, 0])).argmax(), 440)
        alias = dict(voice="triangle", articulation="open")
        y = mix_project(sfx(alias), percussion_takes=takes)
        self.assertEqual(len(takes), 1)
        np.testing.assert_array_equal(y, mix_project(sfx(dict(voice="orchestral_triangle"))))
        damped = mix_project(sfx(dict(alias, articulation="damped")))
        muted = mix_project(sfx(dict(alias, articulation="muted")))
        self.assertGreater(y[RATE:].std(), 10*damped[RATE:].std())
        self.assertGreater(damped[4800:9600].std(), 3*muted[4800:9600].std())

    def test_triangle_grip_stops_earlier_ring_even_across_loop(self):
        for style in ("open", "roll"):
            for grip in ("damped", "muted"):
                with self.subTest(style=style, grip=grip):
                    e = dict(voice="orchestral_triangle", articulation=style, at=.75)
                    stop = dict(voice="triangle", articulation=grip, at=1.25)
                    linear = mix_project(sfx(e, stop))
                    alone = mix_project(sfx(stop))
                    np.testing.assert_array_equal(linear[5*RATE//4:], alone[5*RATE//4:])
                    # Isolate the ring, subtracting the repeated grip itself.
                    loop = dict(kind="bgm", bpm=60, length=1, events=[dict(stop, at=.25), e])
                    ring = mix_project(loop)-mix_project(dict(loop, events=loop["events"][:1]))
                    self.assertGreater(ring[:RATE//5].std(), .0001)
                    self.assertFalse(ring[RATE//4:3*RATE//4].any())

    def test_shaker_direction_and_take_order_survive_velocity_changes(self):
        events = [dict(voice="shaker", at=i*.25, velocity=v)
                  for i, v in enumerate((95, 60, 65, 93, 95, 60, 65, 93))]
        explicit = [dict(event, articulation=("down", "up")[i%2]) for i, event in enumerate(events)]
        used = set()
        auto = mix_project(sfx(*reversed(events)), percussion_takes=used)
        np.testing.assert_array_equal(auto, mix_project(sfx(*explicit)))
        self.assertEqual(len(used), 8)
        self.assertFalse(np.array_equal(auto[:RATE], auto[RATE:]))

    def test_timed_and_extended_rolls(self):
        for voice, styles in HAND_ARTICULATIONS.items():
            for style in styles:
                if not style.endswith("roll"):
                    continue
                with self.subTest(voice=voice, style=style):
                    e = dict(voice=voice, articulation=style, duration=.42, release=.23)
                    x = mix_project(sfx(e))
                    self.assertGreater(x[round(.42*RATE):round(.44*RATE)].std(), .0001)
                    self.assertFalse(x[round(.65*RATE):].any())
                    dry = mix_project(sfx(dict(e, duration=5, release=0), length=5.25))
                    self.assertGreater(dry[4*RATE:5*RATE].std(), .001)
                    self.assertFalse(dry[5*RATE:].any())

    def test_swell_timing_keeps_the_performed_decay(self):
        for voice in ("shaker", "tambourine"):
            e = dict(voice=voice, articulation="crescendo", release=.65)
            short = mix_project(sfx(dict(e, duration=.5)))
            long = mix_project(sfx(dict(e, duration=1), length=2.5))
            np.testing.assert_array_equal(short[RATE//2:], long[RATE:])
            self.assertGreater(long[RATE-2400:RATE+2400].std(), 2*long[:RATE//8].std())

    def test_parts_and_invalid_fields(self):
        layers = [dict(voice="triangle", articulation="muted"), dict(voice="shaker")]
        project = dict(sfx(dict(part="hand", pitch="G3", velocity=102)), parts={"hand": dict(layers=layers)})
        for e in expand(project)[0]["events"]:
            self.assertNotIn("pitch", e)
            self.assertEqual(e["velocity"], 102)
        self.assertTrue(mix_project(project).any())
        for event in [dict(voice="shaker", pitch="D4"), dict(voice="tambourine", articulation="open"),
                      dict(voice="orchestral_triangle", release=.5), dict(voice="shaker", velocity=128),
                      dict(voice="triangle", articulation="muted", end_pitch=440)]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(event))

    def test_demo_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            for voice in HAND_DEMOS:
                project = preset(voice)
                report = render(project, Path(tmp)/"demo.wav")
                self.assertTrue(Path(report["credits"]).exists())
                self.assertEqual(set(HAND_ARTICULATIONS[voice]), {e["articulation"] for e in project["events"]})
                self.assertTrue(all(hand_catalog()[k]["voice"] == voice for k in report["percussion_takes"]))
            loop = preset("boardwalk", bars=1)
            report = render(loop, Path(tmp)/"loop.wav")
            self.assertEqual({hand_catalog()[key]["voice"] for key in report["percussion_takes"]}, set(HAND_DEMOS))
