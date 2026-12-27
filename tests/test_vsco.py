from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import preset, render, vsco
from synthdive.audio import RATE
from synthdive.engine import hz, mix_project
from synthdive.instruments import BANKS
from synthdive.parts import expand
from synthdive.vsco_presets import DEMOS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


class VscoTests(unittest.TestCase):
    def test_manifest_and_banks(self):
        data = vsco.catalog()
        self.assertEqual(len(data), 1207)
        self.assertEqual(len({m["file"] for m in data.values()}), len(data))
        self.assertEqual(set(vsco.zones()), {(v, s) for v, styles in vsco.STYLES.items() for s in styles})
        banks = defaultdict(dict)
        for name, meta in data.items():
            banks[meta["bank"]][name] = meta
        self.assertEqual({f.stem for f in BANKS.glob("vsco_*.npz")}, set(banks))
        for bank, items in banks.items():
            with np.load(BANKS/(bank+".npz")) as src:
                self.assertEqual(set(src.files), set(items))
                for name, m in items.items():
                    with self.subTest(name=name):
                        x = src[name]
                        self.assertEqual(x.shape, (m["frames"], 2))
                        self.assertEqual(x.dtype, np.int16)
                        self.assertGreater(abs(x).max(), 500)
                        self.assertEqual(m["voice"] in vsco.PITCHED, "midi" in m)
                        if "gate" in m:
                            self.assertTrue(0 < m["gate"] < m["frames"])
                            self.assertGreaterEqual(m["release_offset"], m["gate"]+m["offset"])
                            self.assertTrue(x[m["gate"]:].any())

    def test_cli_and_ranges(self):
        listing = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        self.assertTrue(set(vsco.STYLES) <= set(listing["voices"]))
        self.assertEqual(set(listing["vsco_articulations"]), set(vsco.STYLES))
        for voice, styles in vsco.PITCHED.items():
            for style in styles:
                lo, hi = vsco.limits_for(voice, style)
                self.assertEqual(listing["articulation_midi_ranges"][style][voice], [lo, hi])
                for key in (lo, hi):
                    e = dict(voice=voice, articulation=style, pitch=440*2**((key-69)/12),
                             duration=.27, release=.06)
                    self.assertGreater(abs(mix_project(sfx(e, length=.35))).max(), .001, e)

    def test_tuned_notes_and_organ_registers(self):
        for voice, pitch in [("solo_violin", "D5"), ("piccolo", "C6"), ("xylophone", "A5"),
                             ("pipe_organ", "D4"), ("upright_piano", "E4"), ("player_piano", "D4")]:
            with self.subTest(voice=voice):
                e = dict(voice=voice, pitch=pitch, duration=.95)
                y = mix_project(sfx(e))[:RATE].mean(axis=1)
                spectrum = abs(np.fft.rfft(y))
                root = hz(pitch)
                self.assertTrue(any(abs(spectrum.argmax()/root-i) < .025*i for i in range(1, 6)))
        quiet = dict(voice="pipe_organ", pitch="C4", duration=.7)
        self.assertFalse(np.array_equal(mix_project(sfx(quiet)), mix_project(sfx(dict(quiet, articulation="full")))))

    def test_short_and_extended_sustains_with_recorded_endings(self):
        for voice, pitch in (("viola_section", "C4"), ("solo_contrabass", "C2"), ("pipe_organ", "G3"),
                             ("muted_trumpet", "C4"), ("piccolo", "C6")):
            for length in (.24, 6):
                with self.subTest(voice=voice, length=length):
                    event = dict(voice=voice, pitch=pitch, duration=length, release=.35)
                    x = mix_project(sfx(event, length=length+1))
                    stop = round(length*RATE)
                    self.assertGreater(x[stop-4000:stop].std(), .001)
                    self.assertGreater(x[stop:stop+1200].std(), .0001)
                    self.assertFalse(x[stop+round(.35*RATE):].any())
        for key, m in vsco.catalog().items():
            if key.startswith("piccolo_sustain"):
                self.assertGreater(m["gate"], 6*32000)

    def test_layers_and_take_rotation(self):
        events = [dict(voice="violin_section", pitch="D5", at=i, articulation="spiccato",
                       duration=.35, release=0, velocity=v) for i, v in enumerate((85, 63, 85, 85))]
        used = set()
        x = mix_project(sfx(*reversed(events), length=4), vsco_takes=used)
        self.assertEqual(len(used), 3)
        self.assertFalse(np.array_equal(x[:RATE], x[2*RATE:3*RATE]))
        np.testing.assert_array_equal(x[:RATE], x[-RATE:])
        for velocity, expected in ((53, 1), (54, 54), (95, 95)):
            takes = set()
            mix_project(sfx(dict(voice="upright_piano", pitch="E4", velocity=velocity)), vsco_takes=takes)
            self.assertEqual([vsco.catalog()[k]["dynamic"] for k in takes], [expected])

    def test_long_decay_wraps_and_short_hits_dont_loop(self):
        e = dict(voice="tubular_bells", at=.25, pitch="C5", duration=.5, release=2.25)
        linear = mix_project(sfx(e, length=3))
        loop = mix_project(dict(kind="bgm", bpm=120, length=1, events=[dict(e, at=.5, duration=1)]))
        np.testing.assert_allclose(loop, linear.reshape(6, RATE//2, 2).sum(axis=0), atol=1e-10)
        hit = dict(voice="piccolo", articulation="staccato", pitch="G6", duration=2)
        self.assertFalse(mix_project(sfx(hit))[RATE:].any())

    def test_parts_and_validation(self):
        layers = [dict(voice="solo_violin", octave=1, velocity_offset=10),
                  dict(voice="cello_section", octave=-1), dict(voice="log_drum")]
        score = dict(sfx(dict(part="group", pitch="D4", velocity=80, duration=.5)),
                     parts={"group": dict(layers=layers)})
        top, bass, unpitched = expand(score)[0]["events"]
        self.assertEqual((top["pitch"], bass["pitch"], top["velocity"]), ("D5", "D3", 90))
        self.assertNotIn("pitch", unpitched)
        self.assertTrue(mix_project(score).any())
        for e in (dict(voice="tubular_bells"), dict(voice="pipe_organ", pitch="C5", articulation="pedal_full"),
                  dict(voice="solo_violin", pitch="C2"), dict(voice="guiro", pitch=440),
                  dict(voice="log_drum", release=.4), dict(voice="solo_contrabass", pitch="D2", articulation="mute"),
                  dict(voice="cabasa", velocity=2.5), dict(voice="anvil", end_pitch="C4")):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(sfx(e))

    def test_all_styles_audible_and_traceable(self):
        played = set()
        with tempfile.TemporaryDirectory() as tmp:
            for demo, voices in DEMOS.items():
                report = render(preset(demo), Path(tmp)/"test.wav")
                self.assertTrue(Path(report["credits"]).is_file())
                self.assertNotIn("percussion_takes", report)
                for name in report["vsco_takes"]:
                    m = vsco.catalog()[name]
                    self.assertIn(m["voice"], voices)
                    played.add((m["voice"], m["articulation"]))
            self.assertEqual(played, set(vsco.zones()))
            loop = render(preset("clocktower", bars=4), Path(tmp)/"loop.wav")
            self.assertTrue(loop["loop"])
            self.assertGreater(len(loop["vsco_takes"]), 20)
