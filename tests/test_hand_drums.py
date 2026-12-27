from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.orchestral_percussion import HAND_DRUM_ARTICULATIONS, hand_drum_catalog
from synthdive.parts import expand
from synthdive.presets import HAND_DRUM_DEMOS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class HandDrumTests(unittest.TestCase):
    def test_bank_and_sources(self):
        data = hand_drum_catalog()
        self.assertEqual(names("hand_drums"), set(data))
        self.assertEqual(Counter(m["voice"] for m in data.values()), dict(conga=51, bongo=38, cajon=24))
        self.assertEqual(Counter(m["license"] for m in data.values()), {"CC0-1.0": 108, "CC-BY-4.0": 5})
        self.assertEqual(len({(m["file"], m["offset"]) for m in data.values()}), len(data))
        for key, m in data.items():
            with self.subTest(key=key):
                x = sample(m["bank"], key)
                self.assertEqual(x.shape, (m["frames"], 2))
                self.assertEqual(x.dtype, np.int16)
                self.assertGreater(abs(x).max(), 500)
                self.assertIn(m["articulation"], HAND_DRUM_ARTICULATIONS[m["voice"]])
                self.assertEqual("attribution" in m, m["license"] == "CC-BY-4.0")
                if "attribution" in m:
                    for field in ("author", "title", "source"):
                        self.assertIn(m[field], m["attribution"])
                if "end" in m:
                    self.assertTrue(0 < m["end"] < len(x))
                    self.assertTrue(x[m["end"]:].any())
                if "onsets" in m:
                    cuts = m["onsets"]
                    self.assertEqual(len(cuts), 2 if m["articulation"] == "manoteo" else 4)
                    self.assertEqual(cuts[0], 0)
                    self.assertTrue(np.all(np.diff(cuts+[len(x)]) > 0))

    def test_open_drum_registers_and_velocity(self):
        peaks = []
        for style in ("quinto_open", "open", "tumba_open"):
            e = dict(voice="conga", articulation=style)
            x = mix_project(sfx(e))
            peaks.append(abs(np.fft.rfft(x[:RATE//3, 0], n=RATE)).argmax())
        self.assertGreater(peaks[0], peaks[1]+20)
        self.assertGreater(peaks[1], peaks[2]+20)
        for voice, style, levels in [("conga", "tumba_open", [1, 43, 73, 103]),
                                     ("bongo", "low_muted", [1, 58, 94]),
                                     ("cajon", "bass", [1, 58, 94])]:
            for level in levels:
                used = set()
                mix_project(sfx(dict(voice=voice, articulation=style, velocity=level)), percussion_takes=used)
                self.assertEqual([hand_drum_catalog()[k]["dynamic"] for k in used], [level])

    def test_repeated_notes_alternate_by_take_and_layer_in_time_order(self):
        events = [dict(voice="conga", at=i, velocity=v, duration=.28, release=0)
                  for i, v in enumerate((80, 105, 80, 80))]
        used = set()
        x = mix_project(sfx(*reversed(events), length=4), percussion_takes=used)
        self.assertEqual(len(used), 3)
        self.assertFalse(np.array_equal(x[:RATE], x[2*RATE:3*RATE]))
        np.testing.assert_array_equal(x[:RATE], x[3*RATE:])

    def test_timed_pairs_and_finger_rolls_keep_individual_attacks(self):
        for style, count in (("manoteo", 2), ("high_finger_roll", 4), ("low_finger_roll", 4)):
            event = dict(voice="bongo", articulation=style)
            natural = mix_project(sfx(event))
            for duration in (.48, .6):
                x = mix_project(sfx(dict(event, duration=duration, release=0)))
                np.testing.assert_array_equal(x[:1200], natural[:1200])
                self.assertFalse(x[round(duration*RATE):].any())
                for i in range(count):
                    start = round(i*duration*RATE/count)
                    self.assertGreater(x[start:start+1200].std(), .004)
            with self.assertRaisesRegex(ValueError, "20 ms"):
                mix_project(sfx(dict(event, duration=.019*count)))

    def test_short_and_extended_rolls_keep_the_real_ending(self):
        for style in ("high_roll", "low_roll"):
            for velocity in (65, 105):
                for duration in (.38, 4.13):
                    e = dict(voice="bongo", articulation=style, duration=duration, release=.35,
                             velocity=velocity)
                    x = mix_project(sfx(e, length=5))
                    stop = round(duration*RATE)
                    self.assertGreater(x[stop-2400:stop].std(), .001)
                    self.assertGreater(x[stop:stop+1200].std(), .0001)
                    self.assertFalse(x[stop+round(.35*RATE):].any())

    def test_gesture_and_release_wrap_at_the_beat_boundary(self):
        for style in ("manoteo", "high_finger_roll", "low_roll"):
            e = dict(voice="bongo", articulation=style, at=.5, duration=1, release=.15)
            loop = mix_project(dict(kind="bgm", length=1, bpm=120, events=[e]))
            x = mix_project(sfx(dict(e, at=.25, duration=.5)))
            np.testing.assert_allclose(loop, x.reshape(4, RATE//2, 2).sum(axis=0), atol=1e-10)

    def test_layers_and_validation(self):
        layers = [dict(voice=voice, velocity_offset=-5) for voice in HAND_DRUM_ARTICULATIONS]
        score = dict(sfx(dict(part="drums", pitch="A3", velocity=91)), parts={"drums": dict(layers=layers)})
        for event in expand(score)[0]["events"]:
            self.assertNotIn("pitch", event)
            self.assertEqual(event["velocity"], 86)
        self.assertTrue(mix_project(score).any())
        for e in (dict(voice="bongo", pitch="C3"), dict(voice="conga", articulation="rimshot"),
                  dict(voice="cajon", release=.5), dict(voice="cajon", velocity=0)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(e))

    def test_demos_cover_all_styles_and_credit_only_the_takes_used(self):
        data = hand_drum_catalog()
        styles = set()
        with tempfile.TemporaryDirectory() as tmp:
            for demo in (*HAND_DRUM_DEMOS, "plaza"):
                report = render(preset(demo, bars=2), Path(tmp)/"demo.wav")
                takes = [data[k] for k in report["percussion_takes"]]
                styles.update((m["voice"], m["articulation"]) for m in takes)
                if demo == "quinto_techniques":
                    self.assertEqual(len(report["percussion_attributions"]), 5)
                    self.assertEqual(report["percussion_attributions"], [m["attribution"] for m in takes])
                else:
                    self.assertNotIn("percussion_attributions", report)
                if demo == "plaza":
                    self.assertEqual({m["voice"] for m in takes}, set(HAND_DRUM_ARTICULATIONS))
        self.assertEqual(styles, {(v, s) for v, group in HAND_DRUM_ARTICULATIONS.items() for s in group})
