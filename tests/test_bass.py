from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.bass import catalog
from synthdive.engine import mix_project
from synthdive.instruments import sample


def event(kind, **kwargs):
    return dict(voice="finger_bass", articulation=kind, duration=.6, release=.06) | kwargs


def mix(*notes, taken=None):
    return mix_project(dict(kind="sfx", length=1, events=list(notes)), bass_takes=taken)


class BassTests(unittest.TestCase):
    def test_bank(self):
        counts = Counter(m["articulation"] for m in catalog().values())
        self.assertEqual(counts, dict(slap=14, pop=21, ghost_note=104))
        for name, meta in catalog().items():
            x = sample("bass_techniques", name)
            self.assertGreater(np.std(x), 100)
            if "freesound_id" in meta:
                self.assertEqual(len(x), 32*(meta["end_ms"]-meta["start_ms"]))
            else:
                self.assertEqual(meta["file"], name+".wav")

    def test_string_and_pitch(self):
        for kind, pitch, string, fret in [("slap", "E1", 4, 0), ("pop", "G3", 1, 12),
                                           ("ghost_note", "A1", 3, 0)]:
            a = mix(event(kind, pitch=pitch))
            b = mix(event(kind, voice="pick_bass", string=string, fret=fret))
            np.testing.assert_allclose(a, b, atol=1e-10)

    def test_slap_and_pop_have_different_attacks_but_hold_pitch(self):
        attacks = []
        for kind in ("slap", "pop"):
            x = mix(event(kind, pitch="E2"))[:, 0]
            attacks.append(x[:RATE//16])
            body = x[RATE//4:RATE//2]
            self.assertGreater(np.std(body), .003)
            spec = abs(np.fft.rfft(body*np.hanning(len(body)), RATE))
            self.assertLess(abs(spec.argmax()-82), 3)
        self.assertLess(abs(np.corrcoef(*attacks)[0, 1]), .9)

    def test_ghost_layers_and_decay(self):
        for v, layer in [(63, "p"), (64, "f"), (95, "f"), (96, "x")]:
            used = set()
            x = mix(event("ghost_note", velocity=v, release=4), taken=used)
            self.assertEqual(catalog()[used.pop()]["layer"], layer)
            self.assertGreater(np.std(x[:RATE//10]), .001)
            self.assertFalse(np.any(x[RATE//3:]))

    def test_alternation_and_beat_wrapping(self):
        hits = [event("slap", pitch="E1", at=i*.25, duration=.13) for i in range(3)]
        x = mix(*reversed(hits))
        np.testing.assert_array_equal(x, mix(*hits))
        a, b, repeat, _ = np.split(x, 4)
        self.assertFalse(np.array_equal(a, b))
        np.testing.assert_array_equal(a, repeat)
        note = event("pop", at=.4, duration=.32, string=1, fret=5)
        loop = mix_project(dict(kind="bgm", bpm=60, length=.5, events=[note]))
        np.testing.assert_allclose(loop, sum(np.split(mix(note), 2)))

    def test_report_and_bad_combinations(self):
        with tempfile.TemporaryDirectory() as d:
            report = render(preset("pocket", bars=1), Path(d)/"band.wav")
            self.assertEqual({catalog()[k]["articulation"] for k in report["bass_takes"]},
                             {"slap", "pop", "ghost_note"})
            self.assertTrue(Path(report["credits"]).exists())
        for invalid in (event("slap"), event("pop", pitch="G4"),
                        event("ghost_note", voice="acoustic_guitar", pitch="E3"),
                        event("slap", voice="electric_guitar", pitch="E2"),
                        event("slap", pitch="A1", bend_semitones=2),
                        event("pop", pitch="E2", muted=True),
                        event("pop", string=1, fret=4, moves=[dict(at=.2, technique="slide", fret=6)])):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix(invalid)
