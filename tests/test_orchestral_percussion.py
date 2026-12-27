from collections import defaultdict
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.orchestral_percussion import ARTICULATIONS, catalog
from synthdive.parts import expand
from synthdive.presets import PERCUSSION_DEMOS


def score(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


def stroke(voice, style, **options):
    event = dict(voice=voice, articulation=style)
    if voice == "timpani":
        event["pitch"] = "A2"
    return event | options


class OrchestralPercussionTests(unittest.TestCase):
    def test_recording_map_and_releases(self):
        banks = defaultdict(set)
        styles = defaultdict(set)
        for name, m in catalog().items():
            bank = m["bank"]
            key = m.get("sample", name)
            x = sample(bank, key)
            banks[bank].add(key)
            styles[m["voice"]].add(m["articulation"])
            self.assertEqual(x.shape, (m["frames"], 2))
            self.assertTrue(x.any(), name)
            self.assertEqual("hz" in m, m["voice"] == "timpani")
            self.assertEqual("peak" in m, m["articulation"] == "crescendo")
            self.assertEqual("end" in m, m["articulation"].endswith("roll"))
            if "release_file" in m:
                ring = sample(bank, key+"_rel")
                banks[bank].add(key+"_rel")
                self.assertEqual(ring.shape, (m["release_frames"], 2))
                self.assertGreater(ring[:8000].std(), ring[-8000:].std())
            if "peak" in m:
                self.assertLess(0, m["peak"])
                self.assertLess(m["peak"], len(x))
        self.assertEqual(styles, {v: set(a) for v, a in ARTICULATIONS.items()})
        self.assertEqual({k: len(v) for k, v in banks.items()}, dict(
            timpani=18, timpani_techniques=17, concert_bass_drum=35, orchestral_cymbal=35))
        for bank, keys in banks.items():
            self.assertEqual(keys, names(bank))

    def test_stopped_strokes_and_round_robin(self):
        for voice, long, short in [("timpani", "hit", "damped"), ("concert_bass_drum", "hit", "muted"),
                                   ("orchestral_cymbal", "clash", "short_clash")]:
            with self.subTest(voice=voice):
                a = mix_project(score(stroke(voice, long)))
                b = mix_project(score(stroke(voice, short)))
                self.assertGreater(a[RATE:].std(), b[RATE:].std())
                hits = [stroke(voice, short, duration=.32, release=.1, at=i) for i in (1, 0, 2)]
                x = mix_project(score(*hits, length=3))
                y = mix_project(score(*reversed(hits), length=3))
                np.testing.assert_array_equal(x, y)
                first, second, third = np.split(x, 3)
                self.assertFalse(np.array_equal(first, second))
                np.testing.assert_array_equal(first, third)

    def test_all_timpani_rolls_and_range(self):
        used = set()
        for pitch in ("D2", "C3", "D3", "E3", "A3"):
            for velocity in (60, 100):
                e = stroke("timpani", "roll", pitch=pitch, velocity=velocity, duration=.3)
                x = mix_project(score(e), percussion_takes=used)
                self.assertGreater(x[:RATE//4].std(), .002)
        self.assertEqual(len(used), 10)

    def test_roll_duration_and_matched_decay(self):
        for voice in ARTICULATIONS:
            for held in (.3, 6.25):
                with self.subTest(voice=voice, held=held):
                    used = set()
                    e = stroke(voice, "roll", duration=held, release=.4)
                    x = mix_project(score(e, length=7), percussion_takes=used)
                    n = round(held*RATE)
                    self.assertGreater(x[n-RATE//5:n].std(), .001)
                    self.assertGreater(x[n:n+RATE//10].std(), .001)
                    self.assertFalse(x[n+round(.4*RATE):].any())
                    if voice != "timpani":
                        body, release = sorted(used)
                        self.assertEqual(body+"_rel", release)
                    dry = mix_project(score(dict(e, release=0), length=7))
                    self.assertFalse(dry[n:].any())

    def test_crescendo_moves_the_accent_with_its_original_release(self):
        for voice in ARTICULATIONS:
            with self.subTest(voice=voice):
                def swell(d):
                    e = stroke(voice, "crescendo", duration=d, release=.5)
                    return mix_project(score(e, length=d+1))
                a, b = swell(.5), swell(1)
                np.testing.assert_array_equal(a[RATE//2:], b[RATE:])
                self.assertGreater(b[RATE-2400:RATE+2400].std(), 2*b[:RATE//5].std())
                self.assertFalse(b[3*RATE//2:].any())
                # Extending the lead-in leaves the pitch and the ending intact.
                if voice == "timpani":
                    c = swell(6)
                    np.testing.assert_array_equal(c[6*RATE:], b[RATE:])

    def test_loop_and_layer_with_velocity_and_release(self):
        e = dict(part="accent", at=.25, pitch="D2", velocity=101, duration=.25, release=.6)
        project = score(e)
        project["parts"] = {"accent": {"layers": [
            dict(voice="concert_bass_drum", articulation="fast_roll", velocity_offset=-15),
            dict(voice="orchestral_cymbal", articulation="crescendo")]}}
        first = expand(project)[0]["events"][0]
        self.assertNotIn("pitch", first)
        self.assertEqual((first["velocity"], first["release"]), (86, .6))
        linear = mix_project(project)
        loop = mix_project(dict(project, kind="bgm", length=1, bpm=120,
                                events=[dict(e, at=.5, duration=.5)]))
        np.testing.assert_allclose(loop, linear.reshape(4, -1, 2).sum(axis=0))

    def test_demo_coverage_and_report(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in PERCUSSION_DEMOS:
                project = preset(name)
                voice = project["events"][0]["voice"]
                report = render(project, Path(folder)/"test.wav")
                takes = report["percussion_takes"]
                self.assertEqual({catalog()[k]["articulation"] for k in takes if not k.endswith("_rel")},
                                 set(ARTICULATIONS[voice]))
                self.assertTrue(Path(report["credits"]).is_file())

    def test_invalid_fields(self):
        for event in [dict(voice="timpani", articulation="roll"), stroke("timpani", "roll", pitch="C2"),
                      stroke("timpani", "glissando", end_pitch="D3"),
                      stroke("concert_bass_drum", "roll", pitch=60), stroke("orchestral_cymbal", "muted"),
                      stroke("concert_bass_drum", "side_hit", release=.1),
                      stroke("orchestral_cymbal", "clash", velocity=1.5), stroke("timpani", [])]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(score(event))
