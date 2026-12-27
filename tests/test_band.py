import unittest

import numpy as np

from synthdive import preset, strum
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import DRUMS, drum
from synthdive.parts import expand


class BandTests(unittest.TestCase):
    def test_pick_solo_adds_an_independent_lead(self):
        score = preset("pick_solo", seed=11)
        lead = [e for e in score["events"] if e["part"] == "lead"]
        score["events"] = [e for e in score["events"] if e["part"] != "lead"]
        del score["parts"]["lead"]
        self.assertEqual(score, preset("pick_band", seed=11))
        self.assertEqual({m["technique"] for e in lead for m in e.get("moves", [])},
                         {"slide", "hammer_on", "pull_off"})
        bends = [e for e in lead if e.get("articulation") == "bend"]
        self.assertEqual({e["bend_semitones"] for e in bends}, {1, 2})
        self.assertTrue(any("bend_release_at" in e for e in bends))
        self.assertTrue(any(e.get("vibrato_cents") for e in bends))
        # The third bar ends with a slide that usually sustains into bar four.
        short = mix_project(preset("pick_solo", bars=3, bpm=300))
        self.assertEqual(len(short), round(12*RATE*60/300))
        with self.assertRaisesRegex(ValueError, "bpm"):
            preset("pick_solo", bpm=0)

    def test_pick_solo_short_return_leaves_room_for_slide(self):
        for bars in range(12, 16):
            score = preset("pick_solo", bars=bars, bpm=300)
            start = score["length"]-8
            line = sorted((e["at"], e["duration"]) for e in score["events"]
                          if e["part"] == "lead" and e.get("string") == 2)
            last, answer = [note for note in line if start-1 <= note[0] < start+1]
            self.assertGreater(sum(last), start)
            self.assertLess(sum(last), answer[0])
            self.assertEqual(answer[0], start+.75)
        self.assertEqual(len(mix_project(score)), 12*RATE)

    def test_pick_band_keeps_the_riff_and_doubles_each_guitar_part(self):
        score = preset("pick_band", bars=8)
        self.assertEqual((score["length"], score["bpm"]), (32, 112))
        events = expand(score)[0]["events"]
        guitars = [e for e in events if e["voice"] == "electric_guitar"]
        for side in (-1, 1):
            track = [e for e in guitars if e["pan"]*side > 0]
            self.assertEqual({e["articulation"] for e in track},
                             {"power_chord", "picking", "palm_mute", "ghost_note"})
        lead = {e["at"]: e for e in guitars if e["pan"] < 0}
        for note in preset("pick_riff", bars=8)["events"]:
            event = lead[note["at"]]
            self.assertEqual(event.get("pitch"), note.get("pitch"))
            if note["articulation"] != "picking":
                self.assertEqual(event["articulation"], note["articulation"])
        drums = {e["piece"] for e in events if e["voice"] == "drums"}
        self.assertTrue({"kick", "snare", "snare_ghost", "low_tom", "high_tom", "open_hat"} <= drums)
        slides = [e for e in events if e["voice"] == "pick_bass" and "moves" in e]
        self.assertEqual(len(slides), 2)
        for e in slides:
            self.assertNotIn("pitch", e)
            self.assertEqual(e["moves"][0]["technique"], "slide")

    def test_all_drums_and_takes(self):
        for piece, (_, levels, takes) in DRUMS.items():
            for level in range(levels):
                with self.subTest(piece=piece, level=level):
                    velocity = int(127*(level+.5)/levels)+1
                    a = drum(piece, velocity, 0, RATE//4)
                    self.assertGreater(np.std(a), .0001)
                    if takes == 2:
                        self.assertFalse(np.array_equal(a, drum(piece, velocity, 1, RATE//4)))
                    np.testing.assert_array_equal(a, drum(piece, velocity, takes, RATE//4))

    def test_hat_choke_across_loop(self):
        # Input order is intentionally different from performance order.
        opened = dict(voice="drums", piece="open_hat", at=.8)
        closed = dict(voice="drums", piece="closed_hat", at=.07, duration=.12)
        def loop(events):
            return mix_project(dict(kind="bgm", length=1, bpm=60, events=events))
        mix = loop([opened, closed])
        np.testing.assert_array_equal(mix, loop([closed, opened]))
        self.assertGreater(np.std(mix[:RATE//16]), 0)
        self.assertEqual(np.abs(mix[RATE//5:RATE//2]).max(), 0)
        self.assertGreater(np.std(loop([opened])[RATE//5:RATE//2]), 0)

    def test_strum_order_and_muting(self):
        chord = ["A2", "E3", "C4"]
        notes = strum(chord, 0, .75, up=True, spread=.125)
        self.assertEqual([n["pitch"] for n in notes], chord[::-1])
        self.assertEqual([n["at"] for n in notes], [0, .0625, .125])
        self.assertTrue(all(n["at"]+n["duration"] == .75 for n in notes))
        def tail(mute):
            score = dict(kind="sfx", length=1, events=strum(chord, 0, .75, muted=mute))
            return np.std(mix_project(score)[RATE//2:])
        self.assertLess(tail(True), .05*tail(False))

    def test_strings_sustain_and_alternation(self):
        event = dict(voice="strings", pitch="C3", duration=10)
        x = mix_project(dict(kind="sfx", length=11, events=[event]))
        self.assertGreater(np.std(x[9*RATE:10*RATE]), .001)
        for voice in ("horn", "flute", "tuba"):
            # Longer than any recording: winds with one or two dynamics keep sounding.
            event = dict(voice=voice, pitch="C4", duration=10, velocity=70)
            x = mix_project(dict(kind="sfx", length=11, events=[event]))
            self.assertGreater(np.std(x[9*RATE:10*RATE]), .25*np.std(x[RATE:2*RATE]))
        for voice, pitch in (("spiccato", "A4"), ("pizzicato", "A4"), ("timpani", "D3")):
            # A release shorter than the gap keeps each strike inside its own second.
            notes = [dict(voice=voice, at=at, duration=.5, pitch=pitch, release=.3) for at in range(3)]
            x = mix_project(dict(kind="sfx", length=3, events=notes))
            a, b, c = np.split(x, 3)
            np.testing.assert_array_equal(a, c)
            self.assertFalse(np.array_equal(a, b))

    def test_reject_incompatible_fields(self):
        for event in [dict(voice="drums"), dict(voice="drums", piece="wrong"),
                      dict(voice="drums", piece="kick", pitch=440),
                      dict(voice="harp", muted=True, duration=.2),
                      dict(voice="strings", piece="snare", duration=.5)]:
            with self.assertRaisesRegex(ValueError, r"events\[0\]"):
                mix_project(dict(kind="sfx", length=1, events=[event]))
