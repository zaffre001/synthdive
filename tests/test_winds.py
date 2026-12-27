from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import PROGRAMS, WINDS, names, sample
from synthdive.winds import ARTICULATIONS, catalog, flutter_profile


def note(voice="flute", pitch="E4", at=0, style="legato", **opts):
    return dict(voice=voice, pitch=pitch, at=at, articulation=style,
                duration=.4, release=0) | opts


def sfx(*events):
    return dict(kind="sfx", length=1, events=list(events))


class WindTests(unittest.TestCase):
    def test_bank(self):
        data = catalog()
        self.assertEqual(names("wind_techniques"), {n for n, m in data.items() if "bank" not in m})
        self.assertEqual(Counter(m["articulation"] for m in data.values()),
                         dict(staccato=303, vibrato=90, legato=57, flutter_tonguing=44, sustain=18))
        for name, m in data.items():
            x = sample(m.get("bank", "wind_techniques"), m.get("sample", name))
            self.assertEqual(x.shape[1], 2)
            self.assertTrue(x.any(), name)
            if m["articulation"] == "flutter_tonguing":
                profile = flutter_profile(name)
                self.assertGreater(profile.std(), .025, name)
            if m["articulation"] == "legato":
                self.assertEqual(len(x), m["half_ms"]*64)
                # The two sides must contain the expected notes within half a semitone.
                for side, k in [(x[:len(x)*3//8], "root"), (x[-(len(x)*3//8):], "target")]:
                    spec = abs(np.fft.rfft(side.mean(axis=1)*np.hanning(len(side)), 32000))
                    freq = 440*2**((m[k]-69+m["cents"]/100+np.arange(-1, 2))/12)
                    power = sum(spec[np.rint(freq*h).astype(int)]**.6 for h in range(1, 10))
                    self.assertEqual(np.argmax(power), 1, name)

    def test_range_and_techniques(self):
        for voice in WINDS:
            for style in ARTICULATIONS:
                for key in PROGRAMS[voice][:2]:
                    pitch = 440*2**((key-69)/12)
                    x = mix_project(sfx(note(voice, pitch, style=style)))
                    self.assertGreater(x.std(), .001, (voice, key, style))
                    self.assertFalse(x[-1].any())
        for event in (note(pitch="Bb3"), note(style="tremolo"), note(style=[]), note(line=""),
                      note(moves=[]), note(voice="piano"), note(style="vibrato", bend_semitones=1)):
            with self.assertRaisesRegex(ValueError, "events"):
                mix_project(sfx(event))

    def test_phrase_and_seam(self):
        a, b = note(), note(pitch="F4", at=.4)
        used = set()
        loop = dict(kind="bgm", bpm=60, length=.8, events=[b, a])
        x = mix_project(loop, wind_takes=used)
        self.assertEqual({catalog()[n]["target"] for n in used}, {64, 65})
        self.assertGreater(x[:480].std(), .005)
        self.assertGreater(x[round(.39*RATE):round(.41*RATE)].std(), .005)
        np.testing.assert_array_equal(x, mix_project(dict(loop, events=[a, b])))
        for second in (dict(b, at=.45), dict(b, voice="clarinet"), dict(b, line="other"),
                       dict(b, pitch="C5")):
            used.clear()
            mix_project(sfx(a, second), wind_takes=used)
            self.assertFalse(used)

    def test_staccato_layers_and_rotation(self):
        a = note("trumpet", "A4", style="staccato", velocity=91)
        b = dict(a, at=.5)
        used = set()
        x = mix_project(sfx(b, a), wind_takes=used)
        self.assertEqual(len(used), 2)
        self.assertFalse(np.array_equal(*np.split(x, 2)))
        np.testing.assert_array_equal(x, mix_project(sfx(a, b)))
        y = mix_project(dict(kind="sfx", length=2, events=[dict(a, duration=2, velocity=52)]),
                        wind_takes=used)
        self.assertEqual(len(used), 3)
        self.assertFalse(y[RATE:].any())

    def test_continuous_flutter_and_vibrato(self):
        for style in ("vibrato", "flutter_tonguing"):
            e = note("flute", "D5", style=style, duration=5)
            x = mix_project(dict(kind="sfx", length=5, events=[e]))
            self.assertGreater(x[-RATE:].std(), .01)
            self.assertFalse(x[-1].any())

    def test_reports(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"winds.wav"
            result = render(preset("windswept", bars=4), path)
            self.assertEqual({catalog()[n]["articulation"] for n in result["wind_takes"]},
                             set(ARTICULATIONS))
            self.assertIn("flute: flutter_tonguing from bamboo_flute", result["wind_adaptations"])
            self.assertIn("CBFdataset", Path(result["credits"]).read_text())
            result = render(sfx(note("horn", style="vibrato")), path)
            self.assertEqual(result["wind_adaptations"], ["horn: vibrato from trombone"])
