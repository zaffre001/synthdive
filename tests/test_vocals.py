from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import preset, render, vocals
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import BANKS
from synthdive.parts import expand
from synthdive.sampler import detect_pitch


def note(voice, **params):
    return dict(voice=voice, pitch="A3", duration=.4) | params


def play(*events, length=1, **params):
    return mix_project(dict(kind="sfx", length=length, events=list(events), **params))


class VocalTests(unittest.TestCase):
    def test_bank_sources_ranges_and_loop_points(self):
        catalog = vocals.BANK.catalog()
        self.assertEqual(Counter(m["articulation"] for m in catalog.values()),
                         dict(da=21, eh=15, air=8, ah=92, mixed=13))
        sources = {s["file"]: s["sha256"] for m in catalog.values() for s in m["sources"]}
        self.assertEqual(len(set(sources.values())), 159)
        with np.load(BANKS/"vocal.npz") as bank:
            self.assertEqual(set(bank.files), set(catalog))
            for name, m in catalog.items():
                pcm = bank[name]
                self.assertEqual(pcm.shape, (m["frames"], 2))
                self.assertEqual(pcm.dtype, np.int16)
                self.assertGreater(pcm.std(), 100)
                if m["voice"] == "choir":
                    self.assertEqual(len(m["sources"]), 6)
                    start = m["loop_start"]
                    self.assertTrue(0 < start < len(pcm))
                    step = abs(pcm[-1].astype(float)-pcm[start])
                    self.assertLessEqual(step.max(), abs(np.diff(pcm.astype(float), axis=0)).max()+1)
        for voice, styles in vocals.BANK.styles.items():
            for style in styles:
                low, high = vocals.BANK.limits_for(voice, style)
                self.assertEqual(set(vocals.BANK.keymap(voice, style)), set(range(low, high+1)))

    def test_recorded_pitches_and_round_robin(self):
        for voice, style in (("vocal_chop", "da"), ("vocal_chop", "eh"), ("vocal_chop", "air"),
                             ("vocal_chop", "ah"), ("choir", "mixed")):
            tone = play(note(voice, articulation=style, pitch="A4", duration=.82))
            self.assertAlmostEqual(detect_pitch(tone, RATE), 440, delta=6)
        cuts = [note("vocal_chop", articulation="ah", at=i*.5, duration=.28) for i in range(5)]
        a, b, c, d, repeat = play(*reversed(cuts), length=2.5).reshape(5, -1, 2)
        np.testing.assert_array_equal(a, repeat)
        self.assertEqual(len({x.tobytes() for x in (a, b, c, d)}), 4)
        self.assertFalse(a[round(.34*RATE):].any())

    def test_long_choir_and_loop_release(self):
        chord = play(note("choir", duration=5, release=.33), length=6)
        self.assertGreater(chord[4*RATE:5*RATE].std(), .01)
        self.assertGreater((chord[:, 1]-chord[:, 0]).std(), .01)
        self.assertFalse(chord[round(5.33*RATE):].any())
        for voice in ("choir", "synth_choir"):
            event = note(voice, at=.4, duration=.3, release=.68)
            loop = mix_project(dict(kind="bgm", bpm=60, length=.5, events=[event]))
            linear = play(event, length=1.5)
            np.testing.assert_allclose(loop, linear.reshape(3, -1, 2).sum(axis=0))

    def test_formant_shift_preserves_pitch_and_breath_does_not_change_drums(self):
        for voice in vocals.RANGES:
            event = note(voice, duration=.83)
            centres = []
            for shift in (-5, 5):
                x = play(dict(event, formant_shift=shift))
                self.assertAlmostEqual(detect_pitch(x, RATE), 220, delta=3)
                power = abs(np.fft.rfft(x[:, 0]))**2
                centres.append(np.average(np.arange(len(power)), weights=power))
            self.assertGreater(centres[1], 1.4*centres[0])
            self.assertFalse(np.array_equal(play(event), play(dict(event, breath=0))))
            hat = dict(voice="hat", duration=.17)
            np.testing.assert_allclose(play(event, hat), play(event)+play(hat))

    def test_layers_and_glides(self):
        part = dict(layers=[dict(voice="synth_vocal_chop", octave=1, articulation="hey",
                                 breath=.34, formant_shift=2, release=.12, velocity_offset=8)])
        trigger = dict(part="cut", pitch="A3", end_pitch="C4", duration=.4)
        expected = note("synth_vocal_chop", pitch="A4", end_pitch="C5", articulation="hey",
                        breath=.34, formant_shift=2, release=.12, velocity=88)
        np.testing.assert_array_equal(play(trigger, parts={"cut": part}), play(expected))
        self.assertFalse(np.array_equal(play(expected), play(dict(expected, end_pitch="A4"))))
        with self.assertRaisesRegex(ValueError, "no layer"):
            play(dict(trigger, pitch="D6"), parts={"cut": part})

    def test_invalid_events(self):
        for event in (note("choir", pitch="B6"), note("vocal_chop", articulation="air", pitch="G3"),
                      note("vocal_chop", end_pitch="C4"), note("choir", breath=.3),
                      note("synth_choir", articulation="hey"), note("synth_choir", end_pitch="C7"),
                      note("synth_vocal_chop", breath=True), note("synth_vocal_chop", formant_shift=-13),
                      note("synth_choir", velocity=5.2), note("synth_choir", release=-1),
                      dict(voice="synth_vocal_chop", duration=.1), note("sine", formant_shift=0)):
            with self.subTest(event=event), self.assertRaisesRegex(ValueError, r"events\[1\]"):
                play(note("sine"), event)

    def test_cli_discovery_and_dance_presets(self):
        listing = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        for voice, styles in (vocals.BANK.styles | vocals.ARTICULATIONS).items():
            self.assertIn(voice, listing["voices"])
            self.assertIn(voice, listing["sfx"])
            self.assertEqual(listing["vocal_articulations"][voice], list(styles))
            for style in styles:
                self.assertIn(voice, listing["articulation_midi_ranges"][style])
        with tempfile.TemporaryDirectory() as tmp:
            for name, tempo in (("edm", 128), ("future_bass", 150)):
                self.assertIn(name, listing["bgm"])
                for bars in (1, 8, 32):
                    score = preset(name, bars=bars)
                    self.assertEqual(score["bpm"], tempo)
                    events = expand(score)[0]["events"]
                    self.assertLessEqual(len(events), 4096)
                    self.assertTrue({"vocal_chop", "choir"} <= {e["voice"] for e in events})
                    self.assertTrue(all(0 <= e["at"] < bars*4 for e in events))
                path = Path(tmp)/f"{name}.wav"
                report = render(preset(name, bpm=120, bars=1), path)
                self.assertEqual(report["frames"], 2*RATE)
                self.assertTrue(report["loop"])
                self.assertTrue(Path(report["credits"]).is_file())
                self.assertEqual({vocals.BANK.catalog()[k]["voice"] for k in report["vocal_takes"]},
                                 {"vocal_chop", "choir"})
