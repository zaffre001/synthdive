import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from synthdive import preset
from synthdive.forms import ARRANGEMENTS, FORMS, full_length, sections
from synthdive.frets import GUITAR, parse_phrase
from synthdive.presets import BGM, _bgm
from synthdive.parts import expand, key


class SongFormTests(unittest.TestCase):
    def test_lengths_and_seed(self):
        for name in FORMS:
            with self.subTest(name=name):
                score = preset(name)
                self.assertEqual(score, preset(name, seed=0, bars=full_length(name)))
                self.assertNotEqual(score, preset(name, seed=1))
                self.assertLessEqual(score["length"]*60/score["bpm"], 120)
                self.assertEqual(preset(name, bpm=30)["length"], 48)
                for bars in range(1, full_length(name)+1):
                    plan = sections(name, bars)
                    if bars >= 12:
                        self.assertEqual(sum(size for _, size in plan), bars)
                    score = preset(name, bars=bars)
                    self.assertEqual(score["length"], bars*4)
                    events = expand(score)[0]["events"]
                    self.assertLessEqual(len(events), 4096)
                    self.assertTrue(all(0 <= e["at"] < bars*4 for e in events))
                for bars in (True, 0, full_length(name)+1):
                    with self.assertRaises(ValueError):
                        preset(name, bars=bars)
        self.assertEqual(set(BGM), set(FORMS) | {"sketch"})

    def test_sketch_keeps_its_own_length_and_seed(self):
        self.assertNotIn("sketch", FORMS)
        self.assertEqual(preset("sketch", seed=7), preset("sketch", seed=7, bars=8))
        self.assertEqual(preset("sketch", bars=32)["length"], 128)
        for bars in (True, 0, 33):
            with self.assertRaises(ValueError):
                preset("sketch", bars=bars)

    def test_instrumental_returns_and_turnarounds(self):
        for name in ARRANGEMENTS:
            with self.subTest(name=name):
                score = preset(name)
                self.assertEqual(score["length"], 128)
                plan = sections(name, 32)
                head = 16 if plan[0][0] == "intro" else 0
                back = 80 if head else 96

                def phrase(start, beats):
                    return [dict(e, at=round(e["at"]-start, 5)) for e in score["events"]
                            if start <= e["at"] < start+beats]

                self.assertEqual(phrase(head, 16), phrase(back, 16))
                self.assertNotEqual(phrase(head+16, 16), phrase(back+16, 16))
                # Look for the tied note and its resolution in the actual score.
                penultimate = phrase(back-8, 8)
                self.assertTrue(any(e["at"] == 2.5 and e["duration"] >= 2.5 for e in penultimate))
                self.assertTrue(any(e["at"] == 5 for e in penultimate))

    def test_rhythm_and_harmony_at_the_return(self):
        notes = preset("piano_study")["events"]
        melody = {e["at"]: e["pitch"] for e in notes if e.get("pan") == .17}
        self.assertEqual((melody[90.5], melody[93]), ("D5", "C#5"))
        drums = preset("raindrops")["events"]
        self.assertEqual([e["at"] for e in drums if 48 <= e["at"] < 52
                          and e.get("articulation") == "dead_stroke"], [48, 49.33333, 50.66667])
        rock = preset("overdrive")["events"]
        self.assertEqual([e["at"] for e in rock if e.get("part") == "guitars" and 80 <= e["at"] < 84],
                         [80.5, 81.5, 82.5, 83.5])
        self.assertTrue(any(e["at"] == 96 and e.get("piece") == "kick" for e in rock))

    def test_vocal_suspension_cross_rhythm_and_return(self):
        for name, pitch, resolution, drop in (("edm", "A4", "G#4", 64), ("future_bass", "Bb4", "A4", 48)):
            events = preset(name)["events"]
            notes = {e["at"]: e for e in events if e.get("part") in ("chops", "reply")}
            # Prep on ii, hold through the change to V, step down one beat later.
            self.assertEqual(notes[98.5]["pitch"], pitch)
            self.assertEqual(notes[98.5]["duration"], 2.5)
            self.assertNotIn(100, notes)
            self.assertEqual(notes[101]["pitch"], resolution)
            self.assertFalse(any(96 <= e["at"] < 128 and e.get("sample") == "house.anchor" for e in events))
            for t in (128, 128+2/3, 128+4/3, 130):
                self.assertIn(round(t, 5), notes)
            self.assertIn(144, [e["at"] for e in events if e.get("sample") == "house.anchor"])

            def melody(start, length):
                return [(t-start, e["pitch"]) for t, e in notes.items() if start <= t < start+length]

            self.assertEqual(melody(drop, 8), melody(144, 8))
            self.assertNotEqual(melody(drop+24, 8), melody(168, 8))

    def test_bastion_horn_and_brass(self):
        events = preset("bastion")["events"]
        horn = {e["at"]: e for e in events if e["voice"] == "horn"}
        self.assertEqual([horn[t]["pitch"] for t in (1, 1.75, 2)], ["D4", "E4", "F4"])
        self.assertEqual([horn[t]["pitch"] for t in (8, 8.5, 10.5, 13)], ["A4", "G4", "D4", "C#4"])
        self.assertEqual(horn[10.5]["duration"], 2.5)
        middle = {e["voice"] for e in events if 64 <= e["at"] < 88}
        self.assertIn("oboe", middle)
        self.assertFalse({"timpani", "concert_bass_drum", "trumpet"} & middle)
        brass = [(e["at"], e["pitch"]) for e in events if e["voice"] == "trumpet"]
        self.assertEqual(brass[:3], [(96, "A4"), (97, "D5"), (97.75, "E5")])

    def test_genre_cadences(self):
        def roots(name, voice):
            return {e["at"]//4: e["pitch"] for e in preset(name)["events"]
                    if e.get("voice") == voice and e["at"]%4 == 0}

        jazz = roots("jazz", "solo_contrabass")
        self.assertEqual([jazz[i] for i in (0, 1, 2, 16, 17, 18)], ["D2", "G2", "C2", "G1", "C2", "F2"])
        blues = roots("blues", "finger_bass")
        for start in (0, 12, 24):
            self.assertEqual([blues[start+i] for i in (0, 4, 8, 9, 10, 11)], ["A1", "D2", "E2", "D2", "A1", "E2"])
        refrains = {
            "jpop": (16, "finger_bass", ["F#1", "B1", "E1", "C2"]),
            "britpop": (12, "finger_bass", ["D2", "A1", "C2", "E1"]),
            "jrock": (16, "pick_bass", ["B1", "G1", "F#1", "A1"]),
            "britrock": (12, "pick_bass", ["A1", "D#2", "F#1", "G#1"]),
        }
        for name, (start, bass, expected) in refrains.items():
            with self.subTest(name=name):
                events = expand(preset(name))[0]["events"]
                downbeats = {e["at"]//4: e["pitch"] for e in events
                             if e.get("voice") == bass and e["at"]%4 == 0}
                self.assertEqual([downbeats[start+i] for i in range(4)], expected)
                self.assertTrue(any(e["piece"] == "crash" for e in events
                                    if e["at"] == start*4 and e.get("voice") == "drums"))

    def test_four_independent_band_songs(self):
        from synthdive.band_session import line
        from synthdive.pop_forms import JPOP, BRITPOP
        from synthdive.rock_forms import JROCK, BRITROCK

        # Compare all four-bar windows, including those across section changes.
        # Ignore chord colour, inversions, rhythm and transposition.
        previous_roots, previous_tunes = set(), set()
        for name, chart in zip(("jpop", "britpop", "jrock", "britrock"),
                               (JPOP, BRITPOP, JROCK, BRITROCK), strict=True):
            self.assertEqual([(k, len(v)) for k, v in chart.items()], sections(name, full_length(name)))
            self.assertEqual(chart["chorus"][:4], chart["return"][:4])
            self.assertNotEqual(chart["chorus"][4:], chart["return"][4:])
            bars = [row for part in chart.values() for row in part]
            roots, tunes = set(), set()
            for i in range(len(bars)-3):
                phrase = bars[i:i+4]
                pitches = [key(p) for row in phrase for _, p, _ in line(row[:3])]
                chords = [key(re.match(r"[A-G][b#]?", row[0])[0]+"4") for row in phrase]
                roots.add(tuple((p-chords[0])%12 for p in chords))
                tunes.add(tuple(p-pitches[0] for p in pitches))
            self.assertFalse(roots & previous_roots, name)
            self.assertFalse(tunes & previous_tunes, name)
            previous_roots.update(roots)
            previous_tunes.update(tunes)

    def test_band_tension_and_release(self):
        events = preset("jpop")["events"]
        tune = {e["at"]: e for e in events if e.get("part") == "lead"}
        self.assertEqual((tune[58.5]["pitch"], tune[58.5]["duration"]), ("E5", 2.5))
        self.assertNotIn(60, tune)
        self.assertEqual(tune[61]["pitch"], "D#5")
        events = preset("britrock")["events"]
        self.assertFalse(any(111 <= e["at"] < 112 for e in events))
        self.assertEqual({e.get("part") or e.get("piece") for e in events if e["at"] == 112},
                         {"riff", "kick", "crash", "guitars", "lead"})

    def test_rock_performance_and_amp_routing(self):
        for name in ("britrock", "jrock"):
            for bars in (1, 8, 12, 23, 32, 40):
                with self.subTest(name=name, bars=bars):
                    score = preset(name, seed=71, bars=bars)
                    self.assertEqual(score["events"], _bgm(name, 71, None, bars)["events"])
                    for part in ("lead", "guitars"):
                        chain = score["parts"][part]["effects"]["chain"]
                        self.assertEqual(sum(fx["type"] == "amp" for fx in chain), 1)
                    phrase = [e for e in score["events"] if e.get("part") == "lead"]
                    # A slide-off has its vibrato written on the preceding
                    # fret, rather than on the last, nearly muted fret.
                    def vibrato(e):
                        curve = [c for _, c, _ in e.get("sustain_curve", [])]
                        return e.get("vibrato_cents") or (curve and min(curve) < 0 < max(curve))
                    self.assertTrue(any(vibrato(e) for e in phrase))
                    self.assertIn("slide", {m["technique"] for e in phrase for m in e.get("moves", [])})
                    if bars >= 8:
                        self.assertTrue(any(e.get("articulation") == "bend" for e in phrase))

    def test_rock_chorus_fingering(self):
        def notes(name):
            return {e["at"]: e for e in preset(name)["events"] if e.get("part") == "lead"}

        brit = notes("britrock")
        bend = brit[132.75]
        self.assertEqual(GUITAR[bend["string"]-1]+bend["fret"], 76)
        self.assertEqual(bend["bend_semitones"], 2)
        self.assertLess(bend["vibrato_delay_ms"], bend["bend_release_at"]*60000/128)
        self.assertFalse(any(132.75 < t < 135.25 for t in brit))
        japan = notes("jrock")
        for t, move, start, end in ((64,"slide",2,5), (69.75,"hammer_on",2,3), (77.5,"pull_off",7,5)):
            self.assertEqual((japan[t]["string"], japan[t]["fret"]), (1,start))
            self.assertEqual(japan[t]["moves"][0]["technique"], move)
            self.assertEqual(japan[t]["moves"][0]["fret"], end)
        self.assertEqual(japan[64]["moves"][1]["technique"], "hammer_on")
        self.assertEqual(japan[76]["bend_semitones"], 2)
        self.assertEqual(japan[200]["bend_semitones"], 1)
        self.assertIn("bend_release_at", japan[200])
        self.assertEqual(japan[200]["fret"], japan[202.25]["fret"])
        for notes_by_time in (brit, japan):
            notes_held = [e for e in notes_by_time.values() if e.get("vibrato_cents")]
            self.assertGreaterEqual(len({e["vibrato_hz"] for e in notes_held}), 3)
            self.assertGreaterEqual(len({e["vibrato_delay_ms"] for e in notes_held}), 3)
            self.assertTrue(any(e.get("pick_contact") for e in notes_held))
            self.assertTrue(any(e.get("articulation") == "ghost_note" for e in notes_by_time.values()))

    def test_band_handoffs(self):
        # The two drum pickups have entirely different rhythms. In the
        # early chorus entrances the guitar and bass are still playing.
        for name, first, back in (("britpop", 48, 112), ("jrock", 64, 208)):
            score = preset(name)
            def pickup(t):
                return [e for e in score["events"] if t-4 <= e["at"] < t]
            self.assertTrue(any(e.get("part")=="guitars" for e in pickup(first)))
            self.assertEqual({e.get("voice") for e in pickup(back)}, {"drums"})
            self.assertTrue(any(e.get("piece")=="snare" for e in pickup(back)))
        events = preset("britrock")["events"]
        def attacks(part, start):
            return {round(e["at"]*4) for e in events if e.get("part")==part and start<=e["at"]<start+4}
        riff = attacks("riff",0)
        guitar = attacks("guitars",0)
        self.assertTrue(riff-guitar and guitar-riff and riff & guitar)
        self.assertTrue(attacks("riff",48) <= attacks("guitars",48))
        events = preset("jpop")["events"]
        self.assertFalse(any(2 <= e["at"] < 4 and e.get("part")=="lead" for e in events))
        self.assertFalse(any(5 <= e["at"] < 8 and e.get("part")=="guitars" for e in events))
        self.assertTrue(any(5 <= e["at"] < 8 and e.get("part")=="lead" for e in events))

    def test_jrock_break_and_chorus_entries(self):
        score = preset("jrock")
        self.assertEqual((score["length"], score["bpm"]), (256, 180))
        events = score["events"]
        self.assertFalse(any(176 <= e["at"] < 184 and e.get("voice") == "drums" for e in events))
        # A single snare on beat four gives the band its cue.
        self.assertEqual([(e["at"], e.get("piece")) for e in events
                          if 207 <= e["at"] < 208], [(207, "snare")])
        for start, space in ((64, 1.5), (144, .25), (208, 1)):
            last_hit = max(e["at"] for e in events if e.get("voice") == "drums" and e["at"] < start)
            self.assertEqual(start - last_hit, space)
            strokes = [e for e in events if start <= e["at"] < start+4
                       and e.get("part") == "guitars" and e["pan"] < 0]
            self.assertEqual([e["at"]-start for e in strokes], [n/2 for n in range(8)])
            self.assertTrue(all(e["direction"] == "down" for e in strokes))
            self.assertTrue(any(e.get("piece") == "kick" and e["at"] == start for e in events))
        for change in (60, 140):
            tune = [e for e in events if e.get("part") == "lead"]
            held = next(e for e in tune if e["at"] < change < e["at"]+e["duration"])
            self.assertAlmostEqual(held["at"]+held["duration"], change+1, delta=.1)
            self.assertEqual(held["fret"], 10)
            self.assertEqual(next(e["fret"] for e in tune if e["at"] == change+1), 9)

    def test_high_lead_sustain_and_release(self):
        def lead(name):
            return {e["at"]: e for e in preset(name)["events"] if e.get("part") == "lead"}
        jp, uk = lead("jrock"), lead("britrock")
        self.assertEqual([m["fret"] for m in uk[48]["moves"]], [12, 9])
        self.assertEqual(uk[112]["bend_semitones"], 3)
        for e in (uk[112], uk[132.75], jp[200], jp[236]):
            self.assertLess(e["bend_release_at"], e["duration"])
        for e in (jp[58.5], jp[236], uk[48], uk[112]):
            points = e["sustain_curve"]
            self.assertEqual(points[0], [0, 0, 0])
            self.assertAlmostEqual(points[-1][0], e["duration"])
            self.assertLess(points[-1][2], -12)
        self.assertNotIn("sustain_curve", uk[51.5])

    def test_upper_string_texture_stays_on_rock_leads(self):
        for name in ("jrock", "britrock"):
            notes = preset(name)["events"]
            held = [e for e in notes if "sustain_curve" in e]
            textured = [e for e in notes if e.get("pickup_texture")]
            self.assertTrue(held)
            self.assertTrue(all(e in textured for e in held))
            self.assertGreater(len(textured), len(held))
            for e in textured:
                self.assertEqual(e["part"], "lead")
                frets = [e["fret"]+e.get("bend_semitones", 0)] + [m["fret"] for m in e.get("moves", [])]
                self.assertGreaterEqual(GUITAR[e["string"]-1]+max(frets), 69)
                self.assertEqual(e["pickup_texture"] > .8, e in held)

    def test_rock_fret_changes_across_tempos(self):
        for name in ("jrock", "britrock"):
            for bpm in (30, 300):
                for bars in (8, 15, 24, full_length(name)):
                    # Check the written gestures even for scores longer than
                    # the export time limit at an explicitly requested tempo.
                    s = expand(preset(name, bars=bars, bpm=bpm))[0]
                    until = {}
                    for e in s["events"]:
                        if e["voice"] != "electric_guitar" or "string" not in e:
                            continue
                        string = e["string"]
                        self.assertGreaterEqual(e["at"], until.get(string, 0))
                        until[string] = e["at"]+e["duration"]
                        parse_phrase(e, 60/bpm, round(e["duration"]*48000*60/bpm))

    def test_cli_reports_form_but_exports_ordinary_score(self):
        cmd = [sys.executable, "-m", "synthdive"]
        forms = json.loads(subprocess.check_output(cmd+["list"]))["bgm_forms"]
        self.assertEqual(sum(forms["future_bass"].values()), 48)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"test.wav"
            score = out.with_suffix(".json")
            report = json.loads(subprocess.check_output(cmd+[
                "bgm", "bastion", "--bars", "16", "--bpm", "240", "--score-out", str(score), "-o", str(out)]))
            self.assertEqual(report["section_bars"], dict(theme=4, middle=4, reprise=8))
            self.assertEqual(json.loads(score.read_text()), preset("bastion", bars=16, bpm=240))
