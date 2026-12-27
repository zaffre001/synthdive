import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from examples.choir.score import black_gate
from examples.choir import tones
from synthdive import choir, preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import BANKS, BANK_RATE
from synthdive.parts import expand


class ChoirTests(unittest.TestCase):
    def test_voices_and_demos(self):
        info = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        limits = ([38, 57], [48, 69], [53, 74], [60, 81])
        for voice, keys in zip(choir.SECTIONS, limits):
            self.assertEqual(info["midi_ranges"][voice], keys)
            self.assertEqual(set(info["choir_articulations"][voice]), set(choir.VOWELS))
            for style in choir.VOWELS:
                self.assertEqual(info["articulation_midi_ranges"][style][voice], keys)
            for key in (keys[0]-1, keys[1]+1):
                with self.assertRaisesRegex(ValueError, "outside MIDI range"):
                    choir.BANK.select(dict(voice=voice), 440*2**((key-69)/12), 80)
        with tempfile.TemporaryDirectory() as tmp:
            report = render(preset("choir_vowels"), Path(tmp)/"audition.wav")
            self.assertEqual(report["frames"], 20*RATE)
            self.assertEqual(len(report["choir_takes"]), 16)
            self.assertIn("VocalSet", Path(report["credits"]).read_text(encoding="utf8"))

    def test_satb_credits_and_existing_choir_preset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"legacy.wav"
            legacy = render(preset("choir"), path, cc0_only=True)
            self.assertIn("vocal_takes", legacy)
            self.assertFalse(legacy["attribution_required"])
            for name in ("choir_satb", "choir_pp", "choir_messa", "choir_forte"):
                dest = Path(tmp)/(name+".wav")
                with self.assertRaisesRegex(ValueError, "VocalSet"):
                    render(preset(name), dest, cc0_only=True)
                self.assertFalse(dest.exists())
            score = preset("choir_satb")
            score["events"].extend(preset("choir_forte")["events"])
            result = render(score, Path(tmp)/"mixed.wav")
            self.assertEqual(result["licenses"], ["CC-BY-4.0"])
            self.assertEqual(len(result["attributions"]), 1)
            self.assertIn("VocalSet", Path(result["credits_file"]).read_text(encoding="utf8"))

    def test_bank_and_octaves(self):
        data = choir.BANK.catalog()
        with np.load(BANKS/"choir.npz") as bank:
            self.assertEqual(set(data), set(bank.files))
            for name, m in data.items():
                x = bank[name].astype(float)
                self.assertEqual(x.shape, (m["frames"], 2))
                self.assertGreater(x.std(), 1000)
                self.assertFalse(x[-1].any())
                if m["voice"] == "choir_breath":
                    self.assertNotIn("midi", m)
                    self.assertEqual(m["articulation"], "inhale")
                    continue
                singers = [s["file"].split("_")[0] for s in m["sources"]]
                self.assertEqual(len(set(singers)), 6)
                self.assertEqual(len(singers), 18 if m["articulation"] == "wa" else 6)
                self.assertTrue(m["key_off"] and m["loop"])
                self.assertGreater(x[m["gate"]:].std(), 100)
                # Check tuning against partials, including singers whose second
                # harmonic is louder than their fundamental.
                segment = x[BANK_RATE//4:BANK_RATE*3//2]
                power = np.sum(abs(np.fft.rfft(segment*np.hanning(len(segment))[:, None],
                                                2*BANK_RATE, axis=0))**2, axis=1)
                freq = np.arange(len(power))/2
                root = 440*2**((m["midi"]-69)/12)
                multiple = np.maximum(1, np.rint(freq/root))
                fundamental = freq/multiple
                # Include vibrato in the energy check, then measure the pitch
                # centre on the narrower band to exclude adjacent partials.
                offset = abs(fundamental/root-1)
                mask = (multiple <= 10) & (offset < .05)
                self.assertGreater(power[mask].sum()/power.sum(), .67, name)
                mask &= offset < .03
                mean = np.average(fundamental[mask], weights=power[mask])
                self.assertLess(abs(1200*np.log2(mean/root)), 15, name)
        for key, names in [("F4", ["F4", "F3", "F3", "F2"]), ("A5", ["A5", "A4", "A4", "A3"])]:
            event = dict(part="choir_octaves", articulation="wa", pitch=key, duration=1)
            layers = expand(dict(events=[event]))[0]["events"]
            self.assertEqual([e["pitch"] for e in layers], names)
            self.assertTrue(all(e["articulation"] == "wa" for e in layers))

    def test_round_robin_and_sustain_without_repeated_w(self):
        for voice, pitch in zip(choir.SECTIONS, choir.PITCHES):
            event = dict(voice=voice, pitch=pitch, articulation="wa", duration=.38, release=0)
            short = mix_project(dict(kind="sfx", length=3, events=[dict(event, at=i) for i in (2, 1, 0)]))
            self.assertFalse(np.array_equal(short[:RATE], short[RATE:2*RATE]))
            np.testing.assert_array_equal(short[:RATE], short[2*RATE:])
            held = dict(event, duration=5, release=.3)
            wa, a = [mix_project(dict(kind="sfx", length=6, events=[e]))
                     for e in (held, dict(held, articulation="a"))]
            self.assertFalse(np.array_equal(wa[:RATE//5], a[:RATE//5]))
            np.testing.assert_array_equal(wa[RATE//3:], a[RATE//3:])
            self.assertGreater(wa[4*RATE:5*RATE].std(), .001)
            self.assertGreater(wa[5*RATE:5*RATE+2400].std(), .001)
            self.assertFalse(wa[round(5.3*RATE):].any())

    def test_breaths_are_separate_from_vowel_attacks(self):
        score = black_gate()
        self.assertNotIn("soft_clip", score)
        breaths = [e for e in score["events"] if e["voice"] == "choir_breath"]
        self.assertTrue(breaths)
        self.assertFalse(any(e["voice"] == "choir_breath" for e in preset("choir_vowels")["events"]))
        events = [dict(voice="choir_breath", at=i) for i in range(3)]
        x = mix_project(dict(kind="sfx", length=3, events=events))
        self.assertGreater(x[:RATE].std(), .001)
        self.assertFalse(np.array_equal(x[:RATE], x[RATE:2*RATE]))
        np.testing.assert_array_equal(x[:RATE], x[2*RATE:])

    def test_additional_real_vowel_casts(self):
        data = choir.TONE_BANK.catalog()
        for tone, sizes in (("pp", {3}), ("messa", {2}), ("forte", {5, 6})):
            with np.load(BANKS/f"choir_{tone}.npz") as bank:
                self.assertEqual(set(bank.files), {n for n in data if data[n]["bank"] == "choir_"+tone})
                for name in bank.files:
                    m = data[name]
                    x = bank[name].astype(float)
                    self.assertEqual(x.shape, (m["frames"], 2))
                    self.assertGreater(x.std(), 1000)
                    self.assertLess(abs(x).max(), 32767)
                    self.assertFalse(x[-1].any())
                    self.assertTrue(m["gate"] < len(x) and m["key_off"] and m["loop"])
                    files = [r["file"].split("_") for r in m["sources"]]
                    self.assertEqual({f[2] for f in files}, {tone})
                    ids = [f[0] for f in files]
                    self.assertIn(len(set(ids)), sizes)
                    self.assertEqual(len(ids), len(set(ids))*(3 if m["articulation"] == "wa" else 1))
            for section in choir.SECTIONS:
                voice = section+"_"+tone
                for vowel in choir.VOWELS:
                    zones = choir.TONE_BANK.zones()[voice, vowel]
                    self.assertEqual(set(zones), set(choir.BANK.zones()[section, vowel]))
                    self.assertTrue(all(len(layers[1]) == 2 for layers in zones.values()))
                self.assertEqual(preset(voice)["events"][0]["voice"], voice)
            with tempfile.TemporaryDirectory() as tmp:
                report = render(preset("choir_"+tone), Path(tmp)/"test.wav")
                self.assertEqual(len(report["choir_tones_takes"]), 16)

    def test_tone_score_preserves_orchestra_and_timing(self):
        for concert in (False, True):
            original = tones.score(concert)
            colored = tones.battle(concert)
            self.assertEqual(len(colored["events"]), len(original["events"]))
            for a, b in zip(original["events"], colored["events"]):
                if a["voice"] in choir.SECTIONS:
                    self.assertIn(b["voice"], [a["voice"]]+[a["voice"]+"_"+t for t in choir.TONES])
                    b = dict(b, voice=a["voice"], gain=a["gain"])
                self.assertEqual(a, b)
            self.assertTrue(set(choir.TONE_VOICES).issubset({e["voice"] for e in colored["events"]}))

    def test_invalid_choir_events(self):
        for options in ({}, dict(pitch="A3", articulation="aa"), dict(pitch="A3", release=.3)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(dict(kind="sfx", length=1, events=[dict(voice="choir_tenor", **options)]))


if __name__ == "__main__":
    unittest.main()
