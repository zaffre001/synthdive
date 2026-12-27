from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.piano import catalog


def key(**options):
    return dict(voice="piano", pitch="C4", at=.1, duration=.2, release=.12) | options


def pedal(**options):
    return dict(voice="piano", articulation="sustain_pedal", duration=1, pedal_noise=0) | options


def score(*events):
    return dict(kind="sfx", length=2, events=list(events))


class PianoTests(unittest.TestCase):
    def test_bank_and_key_mapping(self):
        data = catalog()
        self.assertEqual(len(data), 60+48+83+8+4)
        for bank in ("piano_actions", "piano_sustain_0", "piano_sustain_1", "piano_sustain_2"):
            self.assertEqual(names(bank), {k for k, m in data.items() if m["bank"] == bank})
        for name, meta in data.items():
            pcm = sample(meta["bank"], meta.get("sample", name))
            self.assertTrue(pcm.any(), name)
            if "frames" in meta:
                self.assertEqual(pcm.shape, (meta["frames"], 2))
            if name.startswith("key_release_"):
                self.assertEqual(meta["file"], f"rel{meta['root']-20}.flac")
            if "start_ms" in meta:
                self.assertEqual(len(pcm), 32*(meta["end_ms"]-meta["start_ms"]))

    def test_pedal_catches_held_notes_not_finished_notes(self):
        dry = mix_project(score(key()))
        self.assertFalse(dry[RATE//2:].any())
        used = set()
        late = mix_project(score(key(), pedal(at=.2, duration=.8)), piano_takes=used)
        np.testing.assert_array_equal(dry[:RATE//5], late[:RATE//5])
        self.assertGreater(late[RATE//2:RATE].std(), .002)
        self.assertFalse(late[round(1.12*RATE):].any())
        self.assertEqual(used, {"sustain_60_1", "key_release_60", "damper_60_1"})
        for event in (pedal(at=.4), pedal(line="second")):
            np.testing.assert_array_equal(dry, mix_project(score(key(), event)))
        # Lifting the pedal cannot cut a key held by the pianist.
        held = mix_project(score(key(duration=1), pedal(duration=.5)))
        self.assertGreater(held[3*RATE//4:RATE].std(), .001)

    def test_mechanics_have_independent_clocks(self):
        note = key(key_release=1)
        full = mix_project(score(note, pedal()))
        muted = mix_project(score(key(key_release=0), pedal()))
        noise = mix_project(score(dict(voice="piano", articulation="key_release", pitch="C4", at=.3)))
        np.testing.assert_allclose(full-muted, noise, atol=1e-12)
        self.assertTrue(noise[round(.3*RATE):RATE].any())
        self.assertFalse(noise[RATE:].any())
        chord = [note, key(pitch="E4"), key(pitch="G4")]
        wet = mix_project(score(*chord, pedal(pedal_noise=1)))
        quiet = mix_project(score(pedal(), *chord))
        once = mix_project(score(pedal(pedal_noise=1)))
        np.testing.assert_allclose(wet-quiet, once, atol=1e-12)
        self.assertGreater(once[RATE:RATE+RATE//4].std(), .001)

    def test_loop_pedal_crosses_seam(self):
        loop = dict(kind="bgm", bpm=60, length=2)
        crossing = mix_project(dict(loop, events=[pedal(at=1.75), key()]))
        inside = mix_project(dict(loop, events=[key(at=.6), pedal(at=.25)]))
        np.testing.assert_allclose(np.roll(crossing, RATE//2, axis=0), inside, atol=1e-12)
        self.assertGreater(crossing[RATE//2:RATE*7//10].std(), .001)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            mix_project(dict(loop, events=[pedal(at=1.75), pedal(at=.5)]))

    def test_velocity_and_long_sustain(self):
        for velocity, expected in [(57, 0), (58, 1), (98, 2)]:
            used = set()
            x = mix_project(dict(kind="sfx", length=8, events=[pedal(duration=7),
                            key(velocity=velocity, pitch="C2")]), piano_takes=used)
            self.assertIn(f"sustain_36_{expected}", used)
            self.assertGreater(x[6*RATE:7*RATE].std(), .0001)

    def test_actions_rotate_and_glissando_speed(self):
        for action in ("down", "up"):
            events = [dict(voice="piano", articulation="pedal_noise", action=action, at=i/3)
                      for i in range(4)]
            used = set()
            x = mix_project(score(*reversed(events)), piano_takes=used)
            np.testing.assert_array_equal(x, mix_project(score(*events)))
            self.assertEqual(used, {f"pedal_{action}_{i}" for i in range(4)})
        up = dict(voice="piano", articulation="glissando", direction="up")
        down = dict(up, direction="down")
        a, b = mix_project(score(up)), mix_project(score(down))
        self.assertFalse(np.array_equal(a, b))
        fast = mix_project(score(dict(up, speed=1.5)))
        self.assertFalse(fast[round(1.3*RATE):].any())
        self.assertTrue(a[round(1.3*RATE):].any())
        self.assertTrue(fast[:RATE].any())

    def test_validation_and_report(self):
        for e in (pedal(pitch=440), pedal(pedal_noise=-1), key(key_release=True), key(line=""),
                  dict(voice="piano", articulation="key_release"),
                  dict(voice="piano", articulation="pedal_noise", action="both"),
                  dict(voice="piano", articulation="glissando", direction="left"),
                  dict(voice="piano", articulation="glissando", speed=0),
                  dict(voice="marimba", articulation="glissando", duration=.1),
                  dict(voice="harp", articulation="sustain_pedal", duration=.1)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(score(e))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"demo.wav"
            report = render(preset("piano_study", bars=4), path)
            self.assertIn("Alexander Holm", Path(report["credits"]).read_text())
            self.assertTrue(all(name in catalog() for name in report["piano_takes"]))
            for prefix in ("pedal_up", "pedal_down", "key_release", "glissando", "sustain", "damper"):
                self.assertTrue(any(name.startswith(prefix) for name in report["piano_takes"]))
