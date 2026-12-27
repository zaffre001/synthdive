from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.bowed import catalog
from synthdive.engine import mix_project
from synthdive.instruments import BANK_RATE, names, sample


def note(pitch="C4", at=0, style="legato", **opts):
    return dict(voice="strings", articulation=style, pitch=pitch, at=at, duration=.4,
                release=0) | opts


def score(*events):
    return dict(kind="sfx", length=1, events=list(events))


class StringTechniques(unittest.TestCase):
    def test_recording_map(self):
        self.assertEqual(set(catalog()), names("string_techniques"))
        self.assertEqual(Counter(m["articulation"] for m in catalog().values()),
                         dict(legato=35, staccato=68, tremolo=30, vibrato=34))
        for name, meta in catalog().items():
            x = sample("string_techniques", name)
            self.assertEqual(x.shape[1], 2)
            self.assertTrue(x.any())
            if meta["articulation"] == "legato":
                self.assertEqual(len(x), 2*meta["half_ms"]*BANK_RATE//1000)
                # Check pitch on both sides against nearby semitones, using
                # overtones too (the fundamental can be weak in bowed strings).
                for side, field in [(x[:3700], "root"), (x[-3700:], "target")]:
                    spec = abs(np.fft.rfft(side.mean(axis=1)*np.hanning(len(side)), BANK_RATE))
                    keys = meta[field]+meta["cents"]/100+np.arange(-1, 2)
                    freq = 440*2**((keys-69)/12)
                    levels = sum(spec[np.rint(freq*k).astype(int)]**.6 for k in range(1, 13))
                    self.assertEqual(np.argmax(levels), 1, name)

    def test_connection_and_rest(self):
        a, b = note(), note("D4", .4)
        used = set()
        x = mix_project(score(b, a), string_takes=used)
        self.assertEqual(used, {"legato_60_62_176099"})
        self.assertGreater(x[round(.39*RATE):round(.41*RATE)].std(), .01)
        np.testing.assert_array_equal(x, mix_project(score(a, dict(b, at=.4))))
        np.testing.assert_array_equal(x, mix_project(score(dict(a, duration=.5), b)))
        for second in (dict(b, at=.45), dict(b, line="other"), dict(b, pitch="G4")):
            used.clear()
            mix_project(score(a, second), string_takes=used)
            self.assertFalse(used)
        gap = mix_project(score(a, dict(b, at=.45)))
        self.assertFalse(gap[round(.4*RATE):round(.45*RATE)].any())

    def test_multiple_lines_and_seam(self):
        a = [note("A3", line="one"), note("Bb3", .4, line="one")]
        b = [note("E4", line="two"), note("D4", .4, line="two")]
        loop = dict(kind="bgm", bpm=60, length=.8)
        used = set()
        x = mix_project(dict(loop, events=a+b), string_takes=used)
        self.assertEqual({catalog()[n]["target"]-catalog()[n]["root"] for n in used}, {-2,-1,1,2})
        np.testing.assert_allclose(x, mix_project(dict(loop, events=a))+mix_project(dict(loop, events=b)))
        self.assertGreater(x[:480].std(), .01)
        # Without line names, simultaneous attacks must not steal one another's voices.
        used.clear()
        mix_project(score(note(), note("E4"), note("D4", .4)), string_takes=used)
        self.assertFalse(used)

    def test_short_strokes_and_dynamics(self):
        a = note(style="staccato", velocity=90)
        b = dict(a, at=.5)
        used = set()
        x = mix_project(score(b, a), string_takes=used)
        self.assertEqual(used, {"staccato_60_1_0", "staccato_60_1_1"})
        self.assertFalse(np.array_equal(*np.split(x, 2)))
        np.testing.assert_array_equal(x, mix_project(score(a, b)))
        y = mix_project(dict(kind="sfx", length=2, events=[dict(a, duration=2, velocity=48)]),
                        string_takes=used)
        self.assertIn("staccato_60_0_0", used)
        self.assertFalse(y[3*RATE//2:].any())

    def test_sustained_and_range_edges(self):
        for style in ("tremolo", "vibrato"):
            for pitch in ("C2", "E6"):
                event = note(pitch, style=style, duration=6)
                x = mix_project(dict(kind="sfx", length=6, events=[event]))
                self.assertGreater(x[-RATE:].std(), .01)
                self.assertFalse(x[-1].any())
        for event in (note("F6"), note("B1", style="tremolo"), note(style="slide"),
                      note(line=""), note(style="staccato", line="a"), note(bend_semitones=2),
                      note(voice="piano"), note(moves=[]), note(style=None)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(score(event))

    def test_report_and_attribution(self):
        with tempfile.TemporaryDirectory() as folder:
            report = render(preset("chamber", bars=2), Path(folder)/"test.wav")
            self.assertEqual({catalog()[s]["articulation"] for s in report["string_takes"]},
                             {"legato", "staccato", "tremolo", "vibrato"})
            credits = Path(report["credits"]).read_text()
            for source in ("MTG", "xserra", "Karoryfer", "VSCO"):
                self.assertIn(source, credits)
