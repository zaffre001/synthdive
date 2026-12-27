import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from synthdive import preset, render
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import names, sample
from synthdive.picking import catalog


def note(style="picking", **options):
    return dict(voice="electric_guitar", articulation=style, duration=.4, release=0) | options


def play(*events, used=None):
    return mix_project(dict(kind="sfx", length=2, events=list(events)), picking_takes=used)


class PickingTests(unittest.TestCase):
    def test_two_handed_run_uses_one_pick_and_tracks_fast_fret_changes(self):
        moves = [dict(at=t, technique=kind, fret=f) for t, kind, f in (
            (.08, "hammer_on", 15), (.16, "tap", 19), (.24, "pull_off", 12),
            (.32, "hammer_on", 15), (.4, "tap", 20))]
        e = note(string=1, fret=12, velocity=103, duration=.48)
        used = set()
        x = play(dict(e, moves=moves), used=used)
        self.assertEqual(len(used), 1)
        first = round(.08*RATE)
        np.testing.assert_array_equal(x[:first], play(e)[:first])
        for i, hz in enumerate((659, 784, 988, 659, 784, 1047)):
            start = round((i*.08+.02)*RATE)
            body = x[start:start+RATE//20, 0]
            spec = abs(np.fft.rfft(body*np.hanning(len(body)), RATE))
            self.assertAlmostEqual(np.argmax(spec), hz, delta=12)
            self.assertGreater(body.std(), .01)
        beats = [dict(m, at=m["at"]*2) for m in moves]
        loop = mix_project(dict(kind="bgm", bpm=120, length=4,
                                events=[dict(e, moves=beats, duration=.96, at=3.6)]))
        np.testing.assert_array_equal(loop, np.roll(x, -RATE//5, axis=0))

    def test_tap_strength_and_source(self):
        def tapped(strength):
            return note(string=2, fret=10, moves=[dict(at=.18, fret=20, technique="tap",
                                                       strength=strength)])

        soft, hard = play(tapped(.4)), play(tapped(1.25))
        i = round(.18*RATE)
        np.testing.assert_array_equal(soft[:i], hard[:i])
        self.assertGreater(hard[i:i+384].std(), 1.5*soft[i:i+384].std())
        with tempfile.TemporaryDirectory() as folder:
            info = render(dict(kind="sfx", length=1, events=[tapped(1)]), Path(folder)/"tap.wav")
            self.assertIn("guitar-hammer_on-78-80", info["transition_takes"])
            self.assertTrue(any("tap from hammer_on" in a for a in info["adaptations"]))

    def test_tap_requires_an_ascending_electric_guitar_move(self):
        tap = dict(at=.14, technique="tap", fret=17)
        for bad in (dict(tap, fret=12), dict(tap, fret=7), dict(tap, fret=21),
                    dict(tap, slide_ms=90), dict(tap, strength=0)):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, r"moves\[0\]"):
                play(note(string=1, fret=12, moves=[bad]))
        for voice in ("acoustic_guitar", "finger_bass"):
            with self.assertRaisesRegex(ValueError, "tap requires electric_guitar"):
                play(dict(voice=voice, string=2, fret=3, moves=[dict(tap, fret=7)], duration=.4))

    def test_one_pick_carries_a_whole_fretted_phrase(self):
        e = note(string=2, fret=12, duration=1.65, velocity=94)
        moves = [dict(technique="hammer_on", at=.28, fret=15),
                 dict(technique="pull_off", at=.6, fret=12),
                 dict(technique="slide", at=1, fret=17, slide_ms=130)]
        used, transitions = set(), set()
        x = mix_project(dict(kind="sfx", length=2, events=[dict(e, moves=moves, vibrato_cents=22)]),
                        transitions, picking_takes=used)
        self.assertEqual(len(used), 1)
        self.assertEqual(len(transitions), 3)
        np.testing.assert_array_equal(x[:round(.28*RATE)], play(e)[:round(.28*RATE)])
        for move in moves:
            i = round(move["at"]*RATE)
            for start in (i-480, i, i+480):
                self.assertGreater(x[start:start+480].std(), .001)
        for t, hz in ((.12, 494), (.46, 587), (.83, 494), (1.24, 659)):
            i = round(t*RATE)
            data = x[i:i+4800, 0]
            fft = abs(np.fft.rfft(data*np.hanning(len(data)), RATE))
            self.assertLess(abs(hz-np.argmax(fft)), 8)
        for bad in (dict(pitch="D4"), dict(string=2, fret=12, articulation="power_chord")):
            with self.assertRaises(ValueError):
                play(note(**bad, moves=moves))

    def test_bank_and_tuning(self):
        self.assertEqual(set(catalog()), names("picking"))
        self.assertEqual(len(catalog()), 256+64+45)
        for name, meta in catalog().items():
            self.assertTrue(meta["file"].endswith("_2.wav"))
            raw = sample("picking", name)
            self.assertGreater(raw.std(), 50)
            if "layer" in meta:
                self.assertTrue(0 < meta["loop_start"] < len(raw)-2)
                self.assertLess(abs(meta["cents"]), 25)
        x = play(note(pitch="A4", duration=1.9))[:, 0]
        for window in (x[RATE//8:RATE//2], x[3*RATE//2:9*RATE//5]):
            spec = abs(np.fft.rfft(window*np.hanning(len(window)), RATE))
            self.assertAlmostEqual(420+np.argmax(spec[420:460]), 440, delta=2)
            self.assertGreater(window.std(), .0005)

    def test_velocity_changes_recording_and_attack(self):
        attacks = []
        for v in (1, 32, 33, 64, 65, 96, 97, 127):
            used = set()
            x = play(note(pitch="E2", velocity=v), used=used)
            self.assertEqual(used, {f"40_vl{(v-1)//32+1}_rr1"})
            if v in (32, 64, 96, 127):
                attacks.append(x[:RATE//12, 0])
        for soft, loud in zip(attacks, attacks[1:]):
            self.assertGreater(loud.std(), soft.std())
            self.assertLess(abs(np.corrcoef(soft, loud)[0, 1]), .98)
        e = note(string=6, fret=5, release=.16)
        used = set()
        x = play(e, used=used)
        self.assertEqual(used, {"45_vl3_rr1", "45_release_rr1"})
        np.testing.assert_allclose(x, play(note(pitch="A2", release=.16)), atol=1e-12)
        self.assertGreater(x[round(.4*RATE):round(.52*RATE)].std(), .0001)
        self.assertFalse(x[round(.56*RATE):].any())

    def test_alternation_follows_time_with_independent_layers(self):
        events = [note(pitch="A2", at=i*.25, duration=.15) for i in range(5)]
        events.insert(1, note(pitch="A2", velocity=120, at=.18, duration=.05))
        x = play(*events)
        np.testing.assert_array_equal(x, play(*reversed(events)))
        hits = [chunk[:RATE//8] for chunk in np.split(x, 8)]
        self.assertEqual(len({a.tobytes() for a in hits[:4]}), 4)
        np.testing.assert_array_equal(hits[0], hits[4])

    def test_dead_strokes_and_bass_do_not_share_takes(self):
        ghost = dict(voice="electric_guitar", articulation="ghost_note", release=5)
        for v, zone in ((50, "soft"), (75, "medium"), (100, "hard")):
            used = set()
            x = play(dict(ghost, velocity=v), used=used)
            self.assertEqual(used, {f"ghost_{zone}_rr1"})
            self.assertGreater(x[:RATE//20].std(), .001)
            self.assertFalse(x[round(.16*RATE):].any())
        muted = dict(ghost, pitch="E2")
        np.testing.assert_array_equal(play(muted), play(dict(ghost, string=6, fret=4)))
        bass = note("ghost_note", voice="pick_bass", pitch="E2")
        np.testing.assert_allclose(play(muted, bass), play(muted)+play(bass))
        used = set()
        play(*(dict(muted, at=.2*i) for i in range(6)), used=used)
        self.assertEqual(used, {f"ghost_6_rr{i}" for i in range(1, 6)})
        dead = dict(ghost, string=6, fret=0)
        pick = note(string=6, fret=3, at=.09)
        np.testing.assert_array_equal(play(dead, pick), play(dict(dead, duration=.09), pick))

    def test_strum_order_voicing_and_shared_amp(self):
        for direction, pitches in (("down", ["E2", "B2", "E3"]), ("up", ["E3", "B2", "E2"])):
            chord = note("power_chord", direction=direction, pitch="E2", strum_ms=40, velocity=102)
            strokes = [note(pitch=p, at=i*.02, velocity=102-5*i, duration=.4-.02*i)
                       for i, p in enumerate(pitches)]
            np.testing.assert_allclose(play(chord), play(*strokes)/np.sqrt(3), atol=1e-12)
            driven = play(dict(chord, drive=.7))
            separate = play(*(dict(s, drive=.7) for s in strokes))/np.sqrt(3)
            self.assertGreater((driven-separate).std(), .005)
        fifth = note("power_chord", string=3, fret=0, include_octave=False, strum_ms=12)
        expected = play(note(pitch="G3"), note(pitch="D4", velocity=75, at=.012, duration=.388))
        np.testing.assert_allclose(play(fifth), expected/np.sqrt(2), atol=1e-12)

    def test_string_occupancy_release_and_loop(self):
        chord = note("power_chord", string=6, fret=3, release=.35)
        for string in (4, 5, 6):
            with self.assertRaisesRegex(ValueError, "same string"):
                play(chord, note(string=string, fret=2, at=.24))
        play(dict(chord, include_octave=False), note(string=4, fret=0, at=.24))
        hit = note(string=5, fret=3, at=.5)
        np.testing.assert_allclose(play(chord, hit), play(dict(chord, release=.1), hit))
        wrap = dict(chord, at=1.6, duration=.8, strum_ms=21)
        loop = mix_project(dict(kind="bgm", length=2, bpm=120, events=[wrap]))
        expected = play(dict(chord, at=.8, strum_ms=21))
        np.testing.assert_allclose(loop, sum(np.split(expected, 2)))

    def test_parts_listing_presets_and_provenance(self):
        layer = dict(voice="electric_guitar", articulation="power_chord", direction="up",
                     include_octave=False, strum_ms=18, release=0)
        score = dict(kind="sfx", length=2, parts={"g": {"layers": [layer]}},
                     events=[dict(part="g", duration=.4, pitch="E2")])
        np.testing.assert_array_equal(mix_project(score), play(dict(layer, duration=.4, pitch="E2")))
        layer["note_limit"] = ["E2", "B2"]
        score["events"] = [dict(part="g", duration=.4, string=6, fret=0)]
        expected = note("power_chord", pitch="E2", direction="up", include_octave=False, strum_ms=18)
        np.testing.assert_array_equal(mix_project(score), play(expected))
        info = json.loads(subprocess.check_output([sys.executable, "-m", "synthdive", "list"]))
        self.assertEqual(info["articulation_midi_ranges"]["ghost_note"],
                         {"electric_guitar": [40, 84], "pick_bass": [26, 55], "finger_bass": [26, 55]})
        self.assertEqual(preset("ghost_note")["events"][0]["voice"], "finger_bass")
        with tempfile.TemporaryDirectory() as d:
            riff = preset("pick_riff", bars=1)
            self.assertEqual({e["articulation"] for e in riff["events"]},
                             {"picking", "power_chord", "ghost_note"})
            report = render(riff, Path(d)/"riff.wav")
            self.assertTrue(set(report["picking_takes"]) <= catalog().keys())
            self.assertIn("Shinyguitar", Path(report["credits"]).read_text())

    def test_bad_settings(self):
        for e in (note(), note(voice="acoustic_guitar", pitch="E2"), note(pitch="D2"),
                  note(string=7, fret=0), note(string=5), note(fret=5), note(pitch="E3", fret=2),
                  note(pitch="A3", strum_ms=10), note("ghost_note", muted=True),
                  note("ghost_note", moves=[]), note("ghost_note", pitch="C7"),
                  note("power_chord", pitch="C#5"), note("power_chord", string=2, fret=2),
                  note("power_chord", string=4, fret=18), note("power_chord", pitch="A2", direction="left"),
                  note("power_chord", pitch="G2", include_octave=1),
                  note("power_chord", pitch="E2", duration=.03, strum_ms=30)):
            with self.subTest(e=e), self.assertRaisesRegex(ValueError, r"events\[0\]"):
                play(e)
