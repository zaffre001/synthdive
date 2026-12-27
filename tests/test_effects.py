import unittest

import numpy as np

from synthdive.audio import RATE
from synthdive.engine import mix_project


def render(effects=None, events=None, **more):
    part = {"layers": [dict(voice="sine")]}
    if effects is not None:
        part["effects"] = effects
    events = events or [dict(at=0, duration=.5, part="p", pitch=1000)]
    return mix_project(dict(kind="sfx", length=3, parts={"p": part}, events=events, **more))


def level(x):
    return float(np.sqrt(np.mean(x*x)))


class EffectTests(unittest.TestCase):
    def test_no_effects_changes_nothing(self):
        plain = mix_project(dict(kind="sfx", length=3, events=[dict(at=0, duration=.5, voice="sine", pitch=1000)]))
        np.testing.assert_array_equal(render(), plain)
        np.testing.assert_array_equal(render({}), plain)
        np.testing.assert_allclose(render({"reverb_send": 1}, room=.4), render(room=.4), atol=1e-12)

    def test_reverb_send_scales_only_the_room(self):
        dry = render()
        wet = [render({"reverb_send": send}, room=.4) - dry for send in (0, 1, 2.5)]
        self.assertEqual(np.abs(wet[0]).max(), 0)
        self.assertGreater(level(wet[1]), 0)
        np.testing.assert_allclose(wet[2], 2.5*wet[1], atol=1e-12)

    def test_filters_follow_twelve_db_per_octave(self):
        steady = slice(RATE//10, RATE*4//10)
        dry = level(render()[steady])
        for name, cutoff, gain in (("lowpass", 250, 1/np.sqrt(1+4**4)), ("lowpass", 1000, 1/np.sqrt(2)),
                                   ("highpass", 4000, 1/np.sqrt(1+4**4)), ("highpass", 250, 1/np.sqrt(1+.25**4))):
            with self.subTest(effect=name, cutoff=cutoff):
                self.assertAlmostEqual(level(render({name: cutoff})[steady])/dry, gain, delta=.02*gain+.002)
        # A one-shot does not wrap: nothing sounds after the note and its short tail.
        self.assertLess(np.abs(render({"lowpass": 250})[RATE:]).max(), 1e-6)

    def test_delay_repeats_and_decays(self):
        dry = render()
        n = RATE//2
        out = render({"delay": .75, "delay_mix": .5, "delay_feedback": .5})
        np.testing.assert_allclose(out[:n], dry[:n], atol=1e-12)
        for echo, gain in ((1, .5), (2, .25), (3, .125)):
            start = round(echo*.75*RATE)
            np.testing.assert_allclose(out[start:start+n], gain*dry[:n], atol=1e-12)
        # Without feedback there is one echo.
        once = render({"delay": .75})
        np.testing.assert_allclose(once[round(.75*RATE):][:n], .3*dry[:n], atol=1e-12)
        self.assertEqual(np.abs(once[round(1.5*RATE):]).max(), 0)

    def test_delay_wraps_in_a_loop_and_counts_beats(self):
        def loop(effects=None):
            part = {"layers": [dict(voice="sine")]}
            if effects:
                part["effects"] = effects
            return mix_project(dict(kind="bgm", bpm=120, length=4, parts={"p": part},
                                    events=[dict(at=3, duration=.5, part="p", pitch=1000)]))
        dry = loop()
        out = loop({"delay": 2, "delay_mix": .5})
        beat = RATE//2
        # Two beats after beat 3 is beat 1 of the next pass.
        np.testing.assert_allclose(out[beat:beat+beat//2], .5*dry[3*beat:3*beat+beat//2], atol=1e-12)
        np.testing.assert_allclose(out[3*beat:], dry[3*beat:], atol=1e-12)

    def test_chorus_keeps_the_level_and_widens(self):
        events = [dict(at=0, duration=2, part="p", pitch=440)]
        dry = render(events=events)
        out = render({"chorus": 1}, events=events)
        self.assertFalse(np.allclose(out, dry))
        self.assertLess(abs(20*np.log10(level(out)/level(dry))), 3)
        np.testing.assert_allclose(dry[:, 0], dry[:, 1], atol=1e-12)
        self.assertGreater(level(out[:, 0]-out[:, 1]), .01*level(out))

    def test_other_parts_and_voices_stay_dry(self):
        parts = {"far": {"layers": [dict(voice="horn")], "effects": {"lowpass": 400, "delay": .5, "chorus": .5}},
                 "near": {"layers": [dict(voice="flute")]}}
        far = dict(at=0, duration=1, part="far", pitch="C4")
        others = [dict(at=.1, duration=1, part="near", pitch="C5"), dict(at=.2, duration=1, voice="piano", pitch="E4")]
        def mix(events):
            return mix_project(dict(kind="sfx", length=3, parts=parts, events=events))
        np.testing.assert_allclose(mix([far]+others) - mix([far]), mix(others), atol=1e-12)
        # A built-in part takes effects without repeating its layers.
        built_in = dict(kind="sfx", length=3, events=[dict(at=0, duration=1, part="flute_oboe", pitch="C5")])
        quiet = mix_project({**built_in, "parts": {"flute_oboe": {"effects": {"lowpass": 300}}}})
        self.assertLess(level(quiet), .7*level(mix_project(built_in)))

    def test_errors(self):
        for effects, message in (
                ({"reverb": 1}, "parts.p: effects: Expected object"),
                ({"lowpass": 5}, "parts.p: effects: lowpass"),
                ({"reverb_send": 5}, "parts.p: effects: reverb_send"),
                ({"delay_mix": .5}, "parts.p: effects: delay_feedback and delay_mix require delay"),
                ({"delay": .5, "delay_feedback": 1}, "parts.p: effects: delay_feedback"),
                ({"chorus": 2}, "parts.p: effects: chorus")):
            with self.subTest(effects=effects):
                with self.assertRaises(ValueError) as caught:
                    render(effects)
                self.assertTrue(str(caught.exception).startswith(message), str(caught.exception))


if __name__ == "__main__":
    unittest.main()
