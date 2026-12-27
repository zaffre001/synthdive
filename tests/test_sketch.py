from itertools import pairwise
import json
import unittest

import numpy as np

from synthdive import preset
from synthdive.engine import mix_project
from synthdive.parts import key


def part(score, name):
    return [e for e in score["events"] if e["part"] == name]


class SketchTests(unittest.TestCase):
    def test_seed_changes_the_composition(self):
        # Ignore instrument, key, octave of the bass, dynamics and rendering noise.
        contours, rhythms, bass_lines, changes = set(), set(), set(), set()
        for seed in range(32):
            score = preset("sketch", seed)
            melody = part(score, "melody")
            bass = part(score, "bass")
            notes = [key(e["pitch"]) for e in melody]
            contours.add(tuple((b > a) - (b < a) for a, b in pairwise(notes)))
            rhythms.add(tuple(e["at"] for e in melody))
            bass_lines.add(tuple((key(e["pitch"]) - key(bass[0]["pitch"])) % 12 for e in bass))
            changes.add(tuple(e["at"] for e in bass))
        self.assertGreaterEqual(len(contours), 24)
        self.assertGreaterEqual(len(rhythms), 24)
        self.assertGreaterEqual(len(bass_lines), 16)
        self.assertGreaterEqual(len(changes), 12)

    def test_return_recalls_the_head_and_leads_back_into_the_loop(self):
        for seed in range(32):
            score = preset("sketch", seed)
            melody = part(score, "melody")
            head = [e["at"] for e in melody if e["at"] < 3.5]
            self.assertEqual(head, [e["at"]-24 for e in melody if 24 <= e["at"] < 27.5])
            self.assertLessEqual(abs(key(melody[0]["pitch"]) - key(melody[-1]["pitch"])), 4)
            self.assertTrue(all(a["at"] + a["duration"] <= b["at"] for a, b in pairwise(melody)))

    def test_non_chord_notes_are_brief_and_resolve_by_step(self):
        passing = 0
        for seed in range(16):
            score = preset("sketch", seed)
            melody = part(score, "melody")
            # Each bass attack introduces a voicing, including over a pedal.
            changes = [e["at"] for e in part(score, "bass")] + [score["length"]]
            for start, end in pairwise(changes):
                tones = {key(e["pitch"]) % 12 for e in score["events"]
                         if e["part"] != "melody" and start <= e["at"] < end}
                for i, e in enumerate(melody):
                    if not start <= e["at"] + .25 < end or key(e["pitch"]) % 12 in tones:
                        continue
                    passing += 1
                    self.assertGreater(i, 0)
                    self.assertLess(i + 1, len(melody))
                    self.assertLessEqual(e["duration"], .5)
                    for neighbor in (melody[i-1], melody[i+1]):
                        self.assertIn(abs(key(neighbor["pitch"]) - key(e["pitch"])), (1, 2))
        self.assertGreater(passing, 0)

    def test_short_odd_and_long_loops(self):
        for bars in range(1, 33):
            score = preset("sketch", seed=bars, bars=bars)
            self.assertEqual(score["length"], 4 * bars)
            self.assertEqual(score["bpm"], 96)
            self.assertEqual(part(score, "bass")[0]["at"], 0)
            self.assertGreaterEqual(part(score, "melody")[-1]["at"], 4 * (bars-1))
            for e in score["events"]:
                self.assertTrue(0 <= e["at"] < e["at"] + e["duration"] <= score["length"])

    def test_score_roundtrip_and_isolated_melody(self):
        score = preset("sketch", seed=7, bpm=120, bars=3)
        saved = json.loads(json.dumps(score))
        self.assertEqual(saved, preset("sketch", seed=7, bpm=120, bars=3))
        self.assertEqual(saved["events"], preset("sketch", seed=7, bars=3)["events"])
        self.assertEqual(saved["bpm"], 120)
        full = mix_project(saved)
        solo = mix_project(dict(saved, events=part(saved, "melody")))
        self.assertEqual(full.shape, solo.shape)
        self.assertGreater(np.std(solo), 0)
        self.assertGreater(np.std(full - solo), 0)
