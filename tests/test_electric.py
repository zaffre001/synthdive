from collections import Counter
from pathlib import Path
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.electric import catalog
from synthdive.engine import mix_project
from synthdive.instruments import sample


def note(**options):
    return dict(voice="electric_guitar", duration=1, release=.1) | options


def play(*events):
    return mix_project(dict(kind="sfx", length=3, events=list(events)))


class RecordedElectricTests(unittest.TestCase):
    def test_pickup_texture_follows_bend_without_looping_or_extending_it(self):
        event = note(string=1, fret=9, articulation="bend", bend_semitones=3,
                     bend_release_at=.72, duration=1.4, vibrato_cents=32)
        dry = play(event)
        np.testing.assert_array_equal(dry, play(dict(event, pickup_texture=0)))
        shaped = dict(event, pickup_texture=.9)
        used = set()
        x = mix_project(dict(kind="sfx", length=3, events=[shaped]), picking_takes=used)
        np.testing.assert_array_equal(x, play(shaped))
        self.assertTrue(any(k.startswith("75_vl") for k in used))
        self.assertTrue(any(k.startswith("ghost_2_") for k in used))
        for start, hz in ((.36, 659), (.93, 554)):
            region = slice(round(start*RATE), round((start+.09)*RATE))
            self.assertGreater((x[region]-dry[region]).std(), .0001)
            wave = x[region, 0]
            peak = np.argmax(abs(np.fft.rfft(wave*np.hanning(len(wave)), RATE)))
            self.assertAlmostEqual(peak, hz, delta=20)
        np.testing.assert_array_equal(dry[round(1.13*RATE):], x[round(1.13*RATE):])

    def test_pickup_texture_on_slide_and_incompatible_sources(self):
        event = note(string=1, fret=9, moves=[dict(technique="slide", at=.2, fret=12)])
        dry = play(event)
        x = play(dict(event, pickup_texture=1))
        self.assertGreater((x-dry)[RATE//2:RATE].std(), .0001)
        np.testing.assert_array_equal(dry[RATE:], x[RATE:])
        for opts in (dict(pickup_texture=-.1), dict(pickup_texture=1.1), dict(pickup_texture=True),
                     dict(voice="acoustic_guitar"), dict(muted=True), dict(articulation="picking")):
            with self.assertRaises(ValueError):
                play(note(string=1, fret=9, pickup_texture=.8) | opts)

    def test_sustain_curve_preserves_attack_and_damps_the_held_string(self):
        curve = [[0, 0, 0], [.3, 0, 0], [.5, -50, -8], [.9, -50, -8]]
        event = note(string=1, fret=12)
        dry = play(event)
        shaped = play(dict(event, sustain_curve=curve))
        np.testing.assert_array_equal(shaped[:round(.3*RATE)], dry[:round(.3*RATE)])
        def peak(samples):
            x = samples[round(.52*RATE):round(.89*RATE), 0]
            return np.argmax(abs(np.fft.rfft(x*np.hanning(len(x)), RATE)))
        self.assertAlmostEqual(peak(shaped)/peak(dry), 2**(-50/1200), delta=.005)
        sustain = slice(round(.5*RATE), round(.9*RATE))
        ratio = shaped[sustain].std()/dry[sustain].std()
        self.assertAlmostEqual(20*np.log10(ratio), -8, delta=1)
        self.assertFalse(shaped[round(1.1*RATE):].any())
        for bad in ([], [[0, 0, 0]], [[0,0,0],[0,0,0]], [[0,0,0],[.4,120,0]],
                    [[0,0,0],[.3,0,7]], [[0,0,0],[2,0,0]], [[0,0,0],[1,0]]):
            with self.assertRaises(ValueError):
                play(dict(event, sustain_curve=bad))
        with self.assertRaises(ValueError):
            play(dict(event, voice="acoustic_guitar", sustain_curve=curve))

    def test_contact_is_only_at_the_pick_and_lift(self):
        for style in ({}, dict(articulation="bend", bend_semitones=2)):
            e = note(string=2, fret=12, **style)
            dry = play(e)
            x = play(dict(e, pick_contact=1))
            np.testing.assert_array_equal(dry, play(dict(e, pick_contact=0)))
            self.assertGreater((x-dry)[:2400].std(), .0001)
            np.testing.assert_array_equal(dry[RATE//6:RATE], x[RATE//6:RATE])
            self.assertGreater((x-dry)[RATE:RATE+2400].std(), .0001)
            np.testing.assert_array_equal(dry[round(1.1*RATE):], x[round(1.1*RATE):])
        for opts in (dict(pick_contact=-1), dict(pick_contact=1.1), dict(voice="acoustic_guitar"),
                     dict(articulation="picking"), dict(muted=True)):
            with self.assertRaises(ValueError):
                play(note(string=1, fret=8, pick_contact=.8) | opts)

    def test_fretted_vibrato_starts_after_arrival(self):
        for opts in ({}, dict(articulation="picking")):
            e = note(string=1, fret=7, moves=[dict(technique="hammer_on", at=.2, fret=10)],
                     vibrato_cents=48, vibrato_delay_ms=230, **opts)
            slow, fast = (play(dict(e, vibrato_hz=hz)) for hz in (4.5, 6.2))
            np.testing.assert_array_equal(slow[:round(.42*RATE)], fast[:round(.42*RATE)])
            self.assertGreater((slow-fast)[RATE//2:RATE].std(), .001)
        with self.assertRaises(ValueError):
            play(note(string=1, fret=10, vibrato_hz=5))

    def test_pinched_bend_tracks_the_rise_and_return(self):
        event = note(string=3, fret=14, duration=1.2, articulation="bend", bend_release_at=.48)
        x = play(dict(event, pinch_partial=3))[:, 0]
        for t, target in ((.005, 1320), (.32, 1482), (.67, 1320)):
            data = x[round(t*RATE):round((t+.045)*RATE)]
            fft = abs(np.fft.rfft(data*np.hanning(len(data)), RATE))
            peak = np.argmax(fft[1150:1600])+1150
            self.assertLess(abs(peak-target), target*.025)
            self.assertGreater(fft[peak], fft.max()*.25)
        self.assertFalse(x[round(1.3*RATE):].any())

    def test_bend_vibrato_controls_and_limits(self):
        e = note(string=2, fret=15, articulation="bend", vibrato_cents=87)
        early = play(dict(e, vibrato_hz=6.4, vibrato_delay_ms=185))
        late = play(dict(e, vibrato_hz=6.4, vibrato_delay_ms=300))
        np.testing.assert_array_equal(early[:8880], late[:8880])
        self.assertGreater((early-late)[11000:14000].std(), .005)
        slower = play(dict(e, vibrato_hz=4, vibrato_delay_ms=185))
        self.assertGreater((early-slower)[15000:25000].std(), .005)
        for bad in (dict(pinch_partial=True), dict(pinch_partial=1), dict(pinch_partial=2.5),
                    dict(vibrato_delay_ms=-1), dict(vibrato_hz=13), dict(vibrato_hz=float("nan")),
                    dict(articulation="palm_mute", pinch_partial=3)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(e | bad)

    def test_release_a_bend_without_another_pick(self):
        event = note(articulation="bend", string=2, fret=15, duration=1.5)
        x = play(dict(event, bend_release_at=.76))
        np.testing.assert_array_equal(x[:round(.76*RATE)], play(event)[:round(.76*RATE)])
        for at, expected in ((.58, 659), (1.16, 587)):
            i = round(at*RATE)
            data = x[i:i+4800, 0]
            fft = abs(np.fft.rfft(data*np.hanning(len(data)), RATE))
            self.assertLess(abs(np.argmax(fft)-expected), 12)
        for options in (dict(bend_release_at=.1), dict(bend_release_at=1.49),
                        dict(bend_semitones=-2), dict(articulation="palm_mute")):
            with self.assertRaises(ValueError):
                play(dict(event, bend_release_at=.76) | options)

    def test_recorded_bank(self):
        counts = Counter(m["articulation"] for m in catalog().values())
        self.assertEqual(counts, dict(palm_mute=61, bend=55, tremolo_picking=18))
        for name, meta in catalog().items():
            x = sample("electric_techniques", name)
            self.assertEqual(name+".wav", meta["file"])
            self.assertGreater(np.std(x), 100)
            if meta["articulation"] != "palm_mute":
                self.assertTrue(0 < meta["loop_start"] < len(x)-2)

    def test_bend_motion_and_sustained_arrival(self):
        for delta, pitch, start in [(2, "D4", 294), (-2, "E4", 330), (1, "C4", 262),
                                    (-1, "C#4", 277), (3, "B4", 494)]:
            with self.subTest(bend=delta):
                x = play(note(articulation="bend", pitch=pitch, bend_semitones=delta,
                              duration=2.5))[:, 0]
                for t, f in [(.003, start), (.78, start*2**(delta/12)), (2.2, start*2**(delta/12))]:
                    # The wide bend is already moving after the first 30 ms.
                    window = .030 if t < .1 else .075
                    data = x[round(RATE*t):round(RATE*(t+window))]
                    amp = abs(np.fft.rfft(data*np.hanning(len(data)), RATE))
                    candidates = np.arange(round(.9*f), round(1.1*f))
                    peak = candidates[np.argmax(amp[candidates]+amp[2*candidates])]
                    self.assertLess(abs(peak-f), f*.025)

    def test_prebend_fret_uses_destination(self):
        event = note(articulation="bend", bend_semitones=-2)
        a = play(dict(event, string=3, fret=7))
        b = play(dict(event, pitch="E4"))
        np.testing.assert_allclose(a, b, atol=1e-10)

    def test_bend_vibrato_preserves_the_recorded_rise(self):
        event = note(articulation="bend", string=2, fret=15, duration=1.6)
        straight = play(event)
        np.testing.assert_array_equal(straight, play(dict(event, vibrato_cents=0)))
        bent = play(dict(event, vibrato_cents=55))
        start = round(.275*RATE)
        np.testing.assert_array_equal(bent[:start], straight[:start])
        self.assertGreater(np.std((straight-bent)[RATE:round(1.5*RATE)]), .005)
        for change in (dict(bend_semitones=-2), dict(articulation="palm_mute"),
                       dict(articulation="tremolo_picking"), dict(fret=0)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(dict(event, vibrato_cents=55, **change))

    def test_palm_mute_alias_and_alternation(self):
        muted = note(pitch="E2", articulation="palm_mute", duration=.33)
        hit = play(muted)
        np.testing.assert_array_equal(hit, play(note(string=6, fret=0, muted=True, duration=.33)))
        self.assertLess(np.std(hit[RATE//3:]), .05*np.std(hit[:RATE//6]))
        x = play(*(dict(muted, at=i*.5) for i in reversed(range(4))))
        a, b, c, repeat = x[:2*RATE, 0].reshape(4, -1)
        np.testing.assert_array_equal(a, repeat)
        self.assertFalse(np.array_equal(a, b))
        self.assertFalse(np.array_equal(b, c))

    def test_tremolo_sustain_and_stop(self):
        x = play(note(pitch="E4", articulation="tremolo_picking", duration=2.5, release=5))
        self.assertGreater(np.std(x[2*RATE:round(2.45*RATE)]), .005)
        self.assertFalse(np.any(x[round(2.53*RATE):]))

    def test_report_and_validation(self):
        with tempfile.TemporaryDirectory() as d:
            result = render(preset("overdrive", bars=4), Path(d)/"score.wav")
            self.assertEqual({catalog()[k]["articulation"] for k in result["electric_takes"]},
                             {"bend", "palm_mute", "tremolo_picking"})
        for options in (dict(voice="acoustic_guitar"), dict(bend_semitones=True),
                        dict(bend_semitones=0), dict(bend_semitones=-3), dict(muted=True),
                        dict(pitch="E2"), dict(vibrato_cents=15), dict(articulation=[]),
                        dict(articulation="palm_mute", bend_semitones=1)):
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(note(articulation="bend", pitch="D4") | options)
