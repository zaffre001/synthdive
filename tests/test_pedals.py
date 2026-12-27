import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.effects import apply, validate
from synthdive.engine import mix_project
from synthdive.tones import GUITAR_TONES, TONES, set_tone


def run_fx(audio, *chain, loop=False, unit=1):
    out = audio.copy()
    apply(out, validate(dict(chain=list(chain))), unit, loop)
    return out


def tone(hz=400, seconds=1, level=.08):
    x = level*np.sin(np.arange(round(seconds*RATE))*2*np.pi*hz/RATE)
    return np.column_stack((x, x))


class InsertTests(unittest.TestCase):
    def test_band_cabinets_are_opt_in(self):
        studio = dict(type="amp")
        stack = dict(studio, cabinet="closed_4x12")
        x = tone(120, .25)
        np.testing.assert_array_equal(run_fx(x, studio), run_fx(x, dict(studio, cabinet="studio")))
        self.assertGreater(run_fx(x, stack).std(), run_fx(x, studio).std())
        with self.assertRaisesRegex(ValueError, "cabinet"):
            run_fx(x, dict(studio, cabinet="other"))
        self.assertFalse(np.array_equal(run_fx(x, stack), run_fx(x, dict(studio, cabinet="vintage_2x12"))))
        for name, cab in (("jrock", "closed_4x12"), ("britrock", "vintage_2x12"),
                          ("britpop", "studio"), ("pick_solo", "studio")):
            parts = preset(name)["parts"]
            for part in ("lead", "guitars"):
                amp = next(x for x in parts[part]["effects"]["chain"] if x["type"] == "amp")
                self.assertEqual(amp.get("cabinet", "studio"), cab if part == "guitars" else "studio")

    def test_jpop_fx_targets_the_guitar_and_leaves_piano_alone(self):
        score = preset("jpop")
        set_tone(score, ["studio_funk"])
        self.assertEqual(score["parts"]["guitars"]["effects"]["chain"], TONES["studio_funk"])
        self.assertNotIn("effects", score["parts"]["lead"])
        with self.assertRaisesRegex(ValueError, "electric guitar"):
            set_tone(score, ["studio_clean"], "lead")

    def test_preset_guitar_amp_and_override(self):
        for name in GUITAR_TONES:
            for bars in (8, None):
                with self.subTest(name=name, bars=bars):
                    score = preset(name, bars=bars)
                    parts = {k: v for k, v in score["parts"].items()
                             if v["layers"][0]["voice"] == "electric_guitar"}
                    self.assertTrue(parts)
                    for part in parts.values():
                        chain = part["effects"]["chain"]
                        self.assertEqual(sum(fx["type"] == "amp" for fx in chain), 1)
                    for e in score["events"]:
                        self.assertNotEqual(e.get("voice"), "electric_guitar")
                        self.assertNotIn("drive", e)
                    set_tone(score, ["dry"])
                    self.assertEqual(sum(not v["effects"]["chain"] for v in parts.values()), 1)
        self.assertNotIn("parts", preset("picking"))
        self.assertFalse(any("parts" in preset(name) for name in ("legato", "trail")))

    def test_studio_amp_cabinet_and_loop_boundary(self):
        amp = dict(type="amp")
        mid = run_fx(tone(1300, .1), amp)
        self.assertGreater(mid.std(), 10*run_fx(tone(10000, .1), amp).std())
        x = np.zeros((4800, 2))
        x[-4, 0] = .5
        wet = run_fx(x, amp, loop=True)
        np.testing.assert_allclose(np.roll(wet, 80, axis=0),
                                   run_fx(np.roll(x, 80, axis=0), amp, loop=True), atol=1e-12)
        self.assertGreater(abs(wet[0, 0]), 1e-5)
        self.assertLess(abs(run_fx(x, amp)[0, 0]), 1e-6)
        np.testing.assert_array_equal(wet[:, 1], 0)

    def test_bypass_order_and_part_isolation(self):
        x = tone(seconds=.2)
        for chain in TONES.values():
            for effect in chain:
                for opt in [dict(bypass=True), dict(mix=0)]:
                    np.testing.assert_array_equal(run_fx(x, effect | opt), x)
        a, b = dict(type="overdrive"), dict(type="tremolo", depth=1)
        self.assertGreater((run_fx(x, a, b)-run_fx(x, b, a)).std(), .01)
        settings = dict(chain=[a])
        parts = {k: dict(layers=[dict(voice="electric_guitar")], effects=settings) for k in ("x", "y")}
        def play(*events):
            return mix_project(dict(kind="sfx", length=.4, parts=parts, events=list(events)))
        e = dict(duration=.2, part="x", pitch="D4")
        f = dict(e, part="y", pitch="A4")
        np.testing.assert_allclose(play(e, f), play(e)+play(f), atol=1e-12)

    def test_delay_timing_ping_pong_and_feedback(self):
        x = np.zeros((RATE, 2))
        x[0] = 1
        d = dict(type="delay", mode="ping_pong", time=.5, feedback=.5, mix=1)
        y = run_fx(x, d, unit=.5)
        np.testing.assert_array_equal(y[::RATE//4], [[0, 0], [1, 0], [0, .5], [.25, 0]])
        z = run_fx(np.roll(x, -20, axis=0), dict(type="delay", ms=10, feedback=0, mix=1), loop=True)
        np.testing.assert_array_equal(z, np.roll(x, RATE//100-20, axis=0))

    def test_reverb_diffusion_predelay_decay_and_loop_tail(self):
        x = np.zeros((RATE, 2))
        x[0] = 1
        for style in ("plate", "room", "hall"):
            settings = dict(type="reverb", style=style, predelay_ms=30, mix=1, decay=.6)
            wet = run_fx(x, settings)
            np.testing.assert_allclose(wet[:1440], 0, atol=1e-12)
            self.assertGreater(wet[1440, 0], .1)
            self.assertGreater((wet[:, 0]-wet[:, 1]).std(), .001)
            self.assertLess(wet[RATE//2:].std(), .02*wet[:RATE//2].std())
            folded = run_fx(x[:4800], settings, loop=True)
            np.testing.assert_allclose(folded, wet.reshape(-1, 4800, 2).sum(axis=0), atol=1e-10)

    def test_tremolo_grid_and_stereo(self):
        x = np.ones((RATE, 2))
        opt = dict(type="tremolo", period=.5, depth=1, spread=1)
        y = run_fx(x, opt, unit=.5)
        np.testing.assert_allclose(y[:, 0]+y[:, 1], 1, atol=1e-12)
        np.testing.assert_allclose(y[RATE//16::RATE//4, 0], 1)
        for wave in ("square", "triangle"):
            self.assertGreater(run_fx(x, dict(opt, wave=wave)).std(), .25)

    def test_wah_resonance_touch_and_automation(self):
        x = tone(400)
        pedal = dict(type="wah", mode="pedal", low_hz=400, high_hz=2400, q=5)
        static = run_fx(x, dict(pedal, position=0))
        swept = run_fx(x, dict(pedal, position=[[0, 0], [.5, 0], [1, 1]]), unit=.5)
        np.testing.assert_array_equal(swept[:RATE//4], static[:RATE//4])
        self.assertGreater(static.std(), 5*swept[RATE//2:].std())
        auto = run_fx(x, dict(pedal, mode="auto", rate_hz=1))
        self.assertGreater(auto[:2000].std(), 3*auto[22000:26000].std())
        touch = dict(pedal, mode="touch", sensitivity=14)
        self.assertGreater(run_fx(x*.04, touch).std()/.04, 2*run_fx(x, touch).std())

    def test_overdrive_generates_harmonics_and_phaser_has_a_notch(self):
        x = tone(400, level=.18)
        y = run_fx(x, dict(type="overdrive", drive=.95), loop=True)
        spectrum = abs(np.fft.rfft(y[:, 0]))
        self.assertGreater(spectrum[1200], spectrum[400]*.1)
        # Four first-order all-passes sum to a half turn at this frequency.
        center = RATE/np.pi*np.arctan(np.tan(400*np.pi/RATE)/np.tan(np.pi/8))
        z = run_fx(x, dict(type="phaser", center_hz=float(center), depth=0, feedback=0), loop=True)
        self.assertLess(z.std(), .001*x.std())

    def test_loop_state_and_rotary_speeds(self):
        x = tone(440)
        for name in ("phaser", "wah", "rotary", "tremolo", "chorus"):
            item = dict(type=name)
            if name in ("phaser", "tremolo", "chorus"):
                item["rate_hz"] = 2
            y = run_fx(x, item, loop=True)
            self.assertTrue(np.isfinite(y).all())
            self.assertLess(abs(y[0]-y[-1]).max(), .025)
            if name in ("rotary", "chorus", "phaser"):
                self.assertGreater((y[:, 0]-y[:, 1]).std(), .001)
            if name == "rotary":
                fast = run_fx(x, dict(item, speed="fast"), loop=True)
                self.assertGreater((fast-y).std(), .01)
                np.testing.assert_allclose(run_fx(x, dict(item, depth=0)), x, atol=1e-12)

    def test_invalid_settings_have_context(self):
        for item in (None, {}, dict(type="unknown"), dict(type="reverb", decay=15),
                     dict(type="rotary", speed="max"), dict(type="delay", time=.5, ms=17),
                     dict(type="wah", mode="pedal", position=[[1, 0], [.5, 1]]),
                     dict(type="wah", rate_hz=2), dict(type="wah", high_hz=500, low_hz=1000),
                     dict(type="chorus", bypass=0), dict(type="overdrive", drive=True),
                     dict(type="tremolo", period=1, rate_hz=2), dict(type="phaser", mix=1.5)):
            part = dict(layers=[dict(voice="electric_guitar")], effects=dict(chain=[item]))
            with self.subTest(item=item), self.assertRaisesRegex(ValueError, r"parts.g: effects: chain\[0\]"):
                mix_project(dict(kind="sfx", length=1, parts={"g": part},
                                 events=[dict(part="g", pitch="A4", duration=.2)]))
        validate(dict(chain=[]))
        for chain in ("", None, [dict(type="delay")]*13):
            with self.assertRaises(ValueError):
                validate(dict(chain=chain))

    def test_cli_and_editable_tone(self):
        score = preset("pick_solo", bars=1)
        before = json.dumps(score["parts"]["guitars"])
        set_tone(score, ["touch_funk"])
        self.assertEqual(before, json.dumps(score["parts"]["guitars"]))
        self.assertEqual(score["parts"]["lead"]["effects"]["chain"], TONES["touch_funk"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            out, score_path = path/"g.wav", path/"g.json"
            cmd = [sys.executable, "-m", "synthdive"]
            subprocess.run(cmd+["bgm", "pick_riff", "--bars", "1", "--fx", "wah", "--fx", "overdrive",
                                "-o", str(out), "--score-out", str(score_path)], check=True, capture_output=True)
            saved = json.loads(score_path.read_text())
            chain = saved["parts"]["guitar"]["effects"]["chain"]
            self.assertEqual(chain, [dict(type="wah"), dict(type="overdrive")])
            copy = path/"copy.wav"
            render(saved, copy)
            self.assertEqual(out.read_bytes(), copy.read_bytes())
            proc = subprocess.run(cmd+["sample", str(out), "--fx", "reverb", "--tail", "2", "-o", str(copy)],
                                  check=True, capture_output=True)
            self.assertAlmostEqual(json.loads(proc.stdout)["seconds"], 4*60/112+2, places=4)
