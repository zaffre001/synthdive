from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from synthdive import engrave, lilypond, notation, preset, render
from synthdive.presets import BGM


def bgm(*events, bpm=120, **hints):
    return dict(kind="bgm", bpm=bpm, length=16, notation=hints, events=list(events))


def note(voice, at, duration, pitch=None, **fields):
    event = dict(voice=voice, at=at, duration=duration, **fields)
    if pitch is not None:
        event["pitch"] = pitch
    return event


def beats(row):
    """Quarter notes in one written row, counting chords once."""
    total = 0
    for token in re.sub(r"<[^<>]*>", "c", row).split():
        match = re.match(r"[a-zR][a-z,']*(\\breve|\d+)(\.?)((?:\*\d+(?:/\d+)?)*)", token)
        length = Fraction(8) if match[1] == "\\breve" else Fraction(4, int(match[1]))
        for factor in match[3].split("*")[1:]:
            length *= Fraction(factor)
        total += length*(Fraction(3, 2) if match[2] else 1)
    return total


def rows(source, name):
    """The bars of the first line on the staff with this instrument name."""
    staff = source.split(f'instrumentName = "{name}"')[1]
    voice = staff.split("\\new Voice", 2)[1]
    lines = [line.strip() for line in voice.split("\n      }")[0].splitlines()[1:]]
    return [line.split(" | %")[0] for line in lines]


class NotationTests(unittest.TestCase):
    def test_bars_are_filled_and_a_note_over_the_barline_is_tied(self):
        source, report = lilypond(bgm(note("flute", 1, 1, "E5"), note("flute", 3, 2, "C5"),
                                      note("flute", 5.5, 1.5, "D5"), note("flute", 7, .25, "B4")))
        self.assertEqual(rows(source, "Flute"), ["r4 e''4 r4 c''4~", "c''4 r8 d''8~ d''4 b'16 r16 r8"])
        self.assertEqual((report["bars"], report["time"], report["staves"]), (2, "4/4", ["Flute"]))
        self.assertIn("\\time 4/4 \\key c \\major \\tempo 4 = 120", source)

    def test_compound_time_keeps_both_pulses_visible(self):
        source, _ = lilypond(bgm(note("oboe", 0, 1.5, "D5"), note("oboe", 1.5, .5, "C5"), note("oboe", 2, 4, "Bb4"),
                                 note("oboe", 7, 1, "F4"), bpm=96, time="6/8", key="Bb"))
        self.assertEqual(rows(source, "Oboe"), ["d''4. c''8 bes'4~", "bes'2.", "r4 f'8~ f'8 r8 r8"])
        # Ninety-six quarters a minute are sixty-four dotted quarters.
        self.assertIn("\\key bes \\major \\tempo 4. = 64", source)

    def test_pitches_are_spelled_by_the_key_and_written_names_are_kept(self):
        black = [note("clarinet", i, 1, hz) for i, hz in enumerate((466.16, 277.18))]
        flats, _ = lilypond(bgm(*black, key="Eb"))
        sharps, _ = lilypond(bgm(*black, key="Bm"))
        self.assertEqual(rows(flats, "Clarinet"), ["bes'4 des'4 r2"])
        self.assertEqual(rows(sharps, "Clarinet"), ["ais'4 cis'4 r2"])
        self.assertIn("\\key b \\minor", sharps)
        written, _ = lilypond(bgm(note("clarinet", 0, 1, "Db4"), note("clarinet", 1, 1, "A#4"), key="D"))
        self.assertEqual(rows(written, "Clarinet"), ["des'4 ais'4 r2"])

        changed, _ = lilypond(bgm(note("clarinet", 0, 4, 466.16), note("clarinet", 4, 4, 466.16),
                                  key=[[1, "F"], [2, "E"]]))
        self.assertEqual(rows(changed, "Clarinet"), ["bes'1", "ais'1"])
        self.assertIn("\\key f \\major s1*4/4*1 \\key e \\major", changed)

    def test_seconds_are_read_through_the_tempo_map_from_the_first_barline(self):
        # Bar 1 lasts two seconds at 120 and bar 2 four seconds at 60. The score starts half a second in.
        score = dict(kind="sfx", length=8, notation=dict(tempo=[[1, 120], [2, 60]], offset=.5), events=[
            note("trumpet", .5, .5, "C5"), note("trumpet", 2.0, .5, "D5"),
            note("trumpet", 2.5, 1, "E5"), note("trumpet", 5.47, 1.04, "F5")])
        source, report = lilypond(score)
        self.assertEqual(rows(source, "Trumpet"), ["c''4 r4 r4 d''4", "e''4 r4 r4 f''4"])
        self.assertIn("\\tempo 4 = 120 s1*4/4*1 \\tempo 4 = 60", source)
        self.assertGreater(report["mean_shift"], 0)
        with self.assertRaisesRegex(ValueError, "tempo only applies to sfx"):
            lilypond(bgm(note("flute", 0, 1, "C5"), tempo=90))

    def test_an_early_entry_and_a_lifted_ending_keep_the_written_value(self):
        # Played a little before the beat and released a sixteenth early for breath.
        source, _ = lilypond(bgm(note("violin_section", 3.93, 3.72, "G4"), note("violin_section", 7.93, 1.9, "A4")))
        self.assertEqual(rows(source, "Violins"), ["R1*4/4", "g'1", "a'2 r2"])

    def test_notes_together_are_a_chord_and_overlapping_lines_are_voices(self):
        source, _ = lilypond(bgm(note("horn", 0, 4, "C4"), note("horn", 0, 4, "E4"),
                                 note("horn", 4, 4, "G4"), note("horn", 5, 1, "C4"), note("horn", 6, 2, "D4")))
        self.assertEqual(rows(source, "Horn"), ["\\oneVoice", "<c' e'>1", "\\voiceOne", "g'1"])
        self.assertIn("\\voiceTwo\n        s1*4/4 | % 1\n        s4 c'4 d'2 | % 2", source)

    def test_choir_tones_share_a_staff_and_vowels_are_lyrics(self):
        source, report = lilypond(bgm(
            note("choir_soprano_pp", 0, 2, "G4", articulation="o"),
            note("choir_soprano_pp", 2, 2, "A4", articulation="o"),
            note("choir_soprano_forte", 5, 3, "C5", articulation="a"),
            note("choir_bass", 0, 4, "C3", articulation="u"),
            {"voice": "choir_breath", "at": 4.4}))
        self.assertEqual(report["staves"], ["Soprano", "Bass"])
        self.assertEqual(report["skipped"], 1)
        self.assertIn("\\new ChoirStaff", source)
        self.assertEqual(rows(source, "Soprano"), ["g'2 a'2", "r4 c''2."])
        # The vowel is printed where it changes or after a rest.
        self.assertIn('\\lyricsto "v1" { "o" _ "a" }', source)
        self.assertIn('\\clef "bass"', source.split('instrumentName = "Bass"')[1])

    def test_instruments_follow_score_order_and_a_harp_takes_two_staves(self):
        source, report = lilypond(bgm(
            note("cello_section", 0, 4, "C2", articulation="tremolo"), note("harp", 0, 1, "C3"),
            note("harp", 0, 1, "E4"), note("timpani", 0, 4, "C3", articulation="roll"),
            note("concert_bass_drum", 0, 1), note("drums", 2, .1, piece="snare"),
            note("trumpet", 0, 1, "C5", articulation="staccato"), note("flute", 0, 4, "C6"),
            note("cello_section", 4, 1, "G2", articulation="pizzicato"), note("cello_section", 5, 1, "G2")))
        self.assertEqual(report["staves"], ["Flute", "Trumpet", "Timpani", "Bass Drum", "Snare", "Harp", "Cellos"])
        harp = source.split("\\new PianoStaff")[1]
        self.assertIn('\\clef "treble"', harp)
        self.assertIn("e'4 r4 r2", harp)
        self.assertIn("c4 r4 r2", harp.split('\\clef "bass"')[1])
        self.assertEqual(rows(source, "Cellos"), ["c,1:32", 'g,4^"pizz." g,4^"arco" r2'])
        self.assertEqual(rows(source, "Timpani"), ["c1:32", "R1*4/4"])
        self.assertEqual(rows(source, "Trumpet")[0], "c''4-. r4 r2")
        self.assertIn("\\new RhythmicStaff", source)

    def test_a_level_that_stays_is_a_dynamic_and_one_louder_note_is_an_accent(self):
        velocities = (60, 62, 59, 100, 61, 60, 104, 102, 105, 103)
        source, _ = lilypond(bgm(*(note("viola_section", i, 1, "D4", velocity=v) for i, v in enumerate(velocities))))
        self.assertEqual(rows(source, "Violas"), ["d'4\\p d'4 d'4 d'4->", "d'4 d'4 d'4\\f d'4", "d'4 d'4 r2"])
        # A stroke louder than what follows is an accent even when the level then drops.
        source, _ = lilypond(bgm(*(note("timpani", i, 1, "D3", velocity=v) for i, v in enumerate((100, 120, 85, 86)))))
        self.assertEqual(rows(source, "Timpani"), ["d4\\f d4-> d4\\mf d4"])

    def test_a_voice_with_and_without_pitch_takes_two_staves(self):
        source, report = lilypond(bgm(note("sampler", 0, 1, "E4"), note("sampler", 1, 1), note("sine", 2, 1),
                                      note("kick", 0, 1, 55), note("horn", 0, 1), note("harp", 0, 1)))
        self.assertEqual(report["staves"], ["Kick", "Sampler", "Sampler", "Sine"])
        self.assertEqual(report["skipped"], 2)
        self.assertEqual(rows(source, "Kick"), ["c'4 r4 r2"])
        self.assertEqual(rows(source, "Sine"), ["r2 a'4 r4"])
        self.assertEqual([rows(part, "Sampler") for part in (source, source.split('"Sampler"', 1)[1])],
                         [["r4 c'4 r2"], ["e'4 r4 r2"]])

    def test_title_sections_and_selected_voices(self):
        score = bgm(note("flute", 0, 4, "C5"), note("oboe", 0, 8, "E4"),
                    title='The "Gate"', marks=[[1, "Intro"], [2, "Verse"]])
        source, report = lilypond(score, voices=["oboe"], composer="Somebody")
        self.assertEqual(report["staves"], ["Oboe"])
        self.assertIn('title = "The \\"Gate\\""', source)
        self.assertIn('composer = "Somebody"', source)
        self.assertIn('\\mark \\markup \\box "Intro" s1*4/4*1 \\mark \\markup \\box "Verse"', source)

    def test_hints_are_checked(self):
        one = note("flute", 0, 1, "C5")
        for hints, message in ((dict(time="7"), "time must look like"), (dict(key="H"), "key must look like"),
                               (dict(key=[[2, "C"]]), "must start at bar 1"), (dict(grid=.3), "grid must be"),
                               (dict(metre="3/4"), "notation: Expected object with fields"),
                               (dict(voices="flute"), "voices must be a list")):
            with self.subTest(hints=hints), self.assertRaisesRegex(ValueError, message):
                lilypond(bgm(one, **hints))
        with self.assertRaisesRegex(ValueError, "No events left to engrave"):
            lilypond(bgm(one), voices=["oboe"])
        with self.assertRaisesRegex(ValueError, r"events\[0\]: Invalid note"):
            lilypond(bgm(note("flute", 0, 1, "H5")))

    def test_the_mixer_ignores_the_notation(self):
        score = dict(kind="bgm", bpm=120, length=2, notation=dict(time="3/4", key="Am", title="Waltz"),
                     events=[note("triangle", 0, 1, "A4")])
        with tempfile.TemporaryDirectory() as folder:
            report = render(score, Path(folder)/"waltz.wav")
        self.assertEqual(report["seconds"], 1)
        self.assertIn("notation", score)

    def test_every_loop_preset_can_be_engraved(self):
        for name in BGM:
            with self.subTest(preset=name):
                source, report = lilypond(preset(name, 0))
                self.assertGreater(report["notes"], 0)
                self.assertEqual(source.count("{"), source.count("}"))
                self.assertNotIn("<>", source)
                self.assertEqual(source.count("<<"), source.count(">>"))
                # Every row holds whole bars, and every line holds every bar.
                written = [line.strip().split(" | % ") for line in source.splitlines() if " | % " in line]
                for row, numbers in written:
                    first, _, last = numbers.partition("-")
                    self.assertEqual(beats(row), 4*(int(last or first)-int(first)+1), row)
                lines = source.count("\\new Voice")
                self.assertEqual(sum(beats(row) for row, _ in written), 4*report["bars"]*lines)

    def test_files_and_a_missing_engraver(self):
        score = bgm(note("flute", 0, 4, "C5"), title="File")
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)/"deep"/"file.ly"
            report = engrave(score, out)
            self.assertEqual((report["ly"], report["pdf"]), (str(out.resolve()), None))
            self.assertTrue(out.read_text(encoding="utf8").startswith("\\version"))
            with mock.patch.object(notation, "program", return_value=None):
                with self.assertRaisesRegex(ValueError, "LilyPond is not installed.*file.ly"):
                    engrave(score, out.with_suffix(".pdf"))
            self.assertFalse(out.with_suffix(".pdf").exists())
            with self.assertRaisesRegex(ValueError, "Expected .ly or .pdf"):
                engrave(score, out.with_suffix(".txt"))

    def test_command(self):
        score = dict(kind="bgm", bpm=90, length=6, events=[note("cello_section", 0, 3, "E3"),
                                                           note("cello_section", 3, 3, 185.0)])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"score.json"
            path.write_text(json.dumps(score), encoding="utf8")
            out = Path(folder)/"score.ly"
            report = json.loads(subprocess.check_output(
                [sys.executable, "-m", "synthdive", "engrave", str(path), "--time", "3/4", "--key", "Em",
                 "--title", "Two bars", "-o", str(out)]))
            self.assertEqual((report["bars"], report["time"], report["staves"]), (2, "3/4", ["Cellos"]))
            source = out.read_text(encoding="utf8")
            self.assertIn("\\time 3/4 \\key e \\minor", source)
            self.assertEqual(rows(source, "Cellos"), ["e2.", "fis2."])
            failed = subprocess.run([sys.executable, "-m", "synthdive", "engrave", str(path), "-o",
                                     str(Path(folder)/"score.mid")], capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            self.assertIn("Expected .ly or .pdf", json.loads(failed.stderr)["error"])

    @unittest.skipUnless(notation.program(), "LilyPond is not installed")
    def test_lilypond_accepts_the_notation(self):
        score = preset("windswept", 0)
        score["notation"] = dict(title="Windswept", key="D", marks=[[1, "A"], [5, "B"]])
        choir = preset("choir_satb", 0)
        with tempfile.TemporaryDirectory() as folder:
            for name, project in (("loop", score), ("choir", choir), ("kit", preset("backbeat", 0))):
                report = engrave(project, Path(folder)/(name+".pdf"))
                self.assertTrue(Path(report["pdf"]).read_bytes().startswith(b"%PDF"))
                self.assertEqual(report["lilypond_warnings"], 0)


if __name__ == "__main__":
    unittest.main()
