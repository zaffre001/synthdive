from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from synthdive import licenses, preset, render
from synthdive.instruments import BANKS


def sfx(*events, length=2):
    return dict(kind="sfx", length=length, events=list(events))


def note(voice, **fields):
    return {"voice": voice, "duration": .6, **fields}


class LicenseTests(unittest.TestCase):
    def test_every_original_recording_has_a_known_licence(self):
        counts = {}
        for bank, field in licenses.MANIFESTS.values():
            refs = [m[field] for m in licenses.manifest(bank).values() if m.get(field) is not None]
            counts[bank] = Counter(str(licenses.origin(ref)) for ref in refs)
        self.assertEqual(counts["electric_techniques"], {"eg_ipt": 134})
        self.assertEqual(counts["string_techniques"]["176099"], 25)
        self.assertEqual(counts["string_techniques"]["356437"], 10)
        self.assertEqual(counts["wind_techniques"]["cbf"], 40)
        self.assertEqual({k: counts["wind_techniques"][k] for k in ("355028", "357312", "357896")},
                         {"355028": 14, "357312": 14, "357896": 14})
        self.assertEqual(counts["piano_techniques"]["salamander"], 83)
        self.assertEqual(counts["harp_techniques"], {"594961": 3, "809123": 2, "4501": 1, "None": 13})
        self.assertEqual(counts["harmonics"], {"None": 4, "275364": 1, "275365": 1})
        self.assertEqual(set(counts["bass_techniques"]), {"None"})
        self.assertEqual(set(counts["drum_techniques"]), {"None"})

        sources = licenses.manifest("sources")
        moves = Counter(str(licenses.origin(v)) for k, v in sources.items() if k.startswith("transitions/"))
        self.assertEqual({k: v for k, v in moves.items() if k.isdigit()},
                         {"163316": 1, "163318": 1, "163322": 1, "163325": 1})
        self.assertEqual({licenses.origin(v) for k, v in sources.items() if k.startswith("electric_guitar/")},
                         {"eg_ipt"})
        for bank in ("hand_percussion", "orchestral_percussion"):
            for name, meta in licenses.manifest(bank).items():
                self.assertIsNone(licenses.origin(meta["file"]), name)
        for bank in ("bright_percussion", "foley"):
            self.assertEqual({m["license"].replace(" ", "-") for m in licenses.manifest(bank).values()},
                             {licenses.CC0})
        with self.assertRaisesRegex(ValueError, "no licence entry"):
            licenses.origin("999999999.mp3")

    def test_sources_match_the_shipped_credits(self):
        credits = (BANKS/"CREDITS.txt").read_text(encoding="utf8")
        for source in (*licenses.SOURCES, *licenses.BY_FREESOUND):
            item = licenses.entry(source)
            url = item["text"].split(", https://")[1].split(" — ")[0]
            self.assertIn(url, credits, source)
            self.assertIn(licenses.LICENSES[item["license"]][1], item["text"])
        listed = licenses.catalog()
        self.assertEqual(len(listed), len(licenses.SOURCES)+len(licenses.BY_FREESOUND)+5)
        self.assertEqual({v["license"] for v in listed.values()}, set(licenses.LICENSES))

    def test_only_the_recordings_used_are_credited(self):
        cases = {
            "eg_ipt": sfx(note("electric_guitar", pitch="E3")),
            "Salamander": sfx(note("piano", pitch="C4", key_release=.5)),
            "n_audioman": sfx(note("finger_bass", pitch="D4", articulation="pinch_harmonic")),
            "ramjac": sfx(dict(voice="conga", articulation="heel")),
            "xserra": sfx(note("strings", pitch="A3", articulation="legato", duration=.5),
                          note("strings", pitch="B3", articulation="legato", at=.5)),
        }
        free = [sfx(note("electric_guitar", pitch="E3", articulation="picking")),
                sfx(note("piano", pitch="C4")), sfx(note("strings", pitch="A3")),
                sfx(note("acoustic_guitar", pitch="E3"), note("finger_bass", pitch="E1")),
                sfx(dict(voice="conga", articulation="open")), preset("pickup"), preset("pick_riff", bars=2)]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"cue.wav"
            for name, score in cases.items():
                with self.subTest(source=name):
                    report = render(score, out)
                    self.assertTrue(report["attribution_required"])
                    self.assertEqual(len(report["attributions"]), 1)
                    self.assertIn("EG-IPT" if name == "eg_ipt" else name, report["attributions"][0])
                    self.assertRegex(report["attributions"][0], r"CC BY [34]\.0 \(https://creativecommons\.org")
                    text = Path(report["credits_file"]).read_text(encoding="utf8")
                    self.assertEqual(Path(report["credits_file"]), (Path(tmp)/"cue.credits.txt").resolve())
                    self.assertTrue(text.startswith(licenses.HEADER))
                    self.assertIn("File: cue.wav", text)
                    self.assertIn(report["attributions"][0], text)
            for i, score in enumerate(free):
                with self.subTest(free=i):
                    report = render(score, out)
                    self.assertIs(report["attribution_required"], False)
                    self.assertFalse({"attributions", "licenses", "credits_file"} & report.keys())
                    # The credits of the previous render of this file no longer apply.
                    self.assertFalse((Path(tmp)/"cue.credits.txt").exists())

    def test_conga_credit_is_the_manifest_wording_and_own_notes_are_kept(self):
        wording = licenses.manifest("hand_drums")["conga_heel_1_0"]["attribution"]
        with tempfile.TemporaryDirectory() as tmp:
            report = render(sfx(dict(voice="conga", articulation="heel", velocity=40)), Path(tmp)/"a.wav")
            self.assertIn(wording, report["attributions"])
            self.assertEqual(report["licenses"], ["CC-BY-4.0"])
            mine = Path(tmp)/"b.credits.txt"
            mine.write_text("my own notes\n", encoding="utf8")
            render(preset("pickup"), Path(tmp)/"b.wav")
            self.assertEqual(mine.read_text(encoding="utf8"), "my own notes\n")

    def test_cc0_only_refuses_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"cue.wav"
            with self.assertRaisesRegex(ValueError, r"cc0_only.*EG-IPT.*--cc0-only"):
                render(preset("overdrive", bars=2), out, cc0_only=True)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            report = render(preset("pick_riff", bars=2), out, cc0_only=True)
            self.assertIs(report["attribution_required"], False)
            self.assertTrue(out.is_file())

    def test_combined_credits_list_each_recording_once(self):
        guitar = sfx(note("electric_guitar", pitch="E3"))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            render(guitar, root/"bgm"/"field.wav")
            render(sfx(note("electric_guitar", pitch="A3"), dict(voice="conga", articulation="heel")),
                   root/"sfx"/"hit.wav")
            render(preset("pickup"), root/"sfx"/"coin.wav")
            (root/"sfx"/"notes.credits.txt").write_text("my own notes\n", encoding="utf8")
            out = root/"CREDITS-audio.txt"
            for _ in range(2):  # The second pass must not read the combined file back.
                report = licenses.combine([root], out)
                self.assertTrue(report["attribution_required"])
                self.assertEqual(report["credits_files"], 2)
                self.assertEqual(report["licenses"], ["CC-BY-4.0"])
                self.assertEqual(report["output"], str(out.resolve()))
                used = {item["text"].split(" by ")[0][:6]: [Path(f).name for f in item["files"]]
                        for item in report["sources"]}
                self.assertEqual(used, {"EG-IPT": ["field.wav", "hit.wav"], "Quinto": ["hit.wav"]})
                text = out.read_text(encoding="utf8")
                self.assertTrue(text.startswith(licenses.COMBINED))
                self.assertEqual([line[2:] for line in text.splitlines() if line.startswith("- ")],
                                 [item["text"] for item in report["sources"]])
            # A folder and one of its files given together count once. No -o writes nothing.
            again = licenses.combine([root/"bgm", root/"bgm"/"field.credits.txt"])
            self.assertEqual((again["credits_files"], len(again["sources"])), (1, 1))
            self.assertNotIn("output", again)
            # Re-rendered without the guitar, nothing is owed and the stale list goes.
            render(preset("pickup"), root/"bgm"/"field.wav")
            render(preset("pickup"), root/"sfx"/"hit.wav")
            empty = licenses.combine([root], out)
            self.assertEqual((empty["attribution_required"], empty["sources"], empty["licenses"]), (False, [], []))
            self.assertFalse(out.exists())
            for bad, message in ((root/"sfx"/"notes.credits.txt", "not a credits file"),
                                 (root/"missing", "does not exist")):
                with self.assertRaisesRegex(ValueError, message):
                    licenses.combine([bad])
            render(guitar, root/"bgm"/"field.wav")
            with self.assertRaisesRegex(ValueError, r"Expected \.txt"):
                licenses.combine([root], root/"bgm"/"field.wav")

    def test_command_line(self):
        run = [sys.executable, "-m", "synthdive"]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"cue.wav"
            failed = subprocess.run([*run, "sfx", "bend", "--cc0-only", "-o", str(out)],
                                    capture_output=True, text=True)
            self.assertEqual(failed.returncode, 1)
            self.assertIn("cc0_only", json.loads(failed.stderr)["error"])
            self.assertFalse(out.exists())
            report = json.loads(subprocess.check_output([*run, "sfx", "bend", "-o", str(out)]))
            self.assertTrue(Path(report["credits_file"]).is_file())
            score = Path(tmp)/"score.json"
            score.write_text(json.dumps(preset("pickup")), encoding="utf8")
            report = json.loads(subprocess.check_output([*run, "render", str(score), "--cc0-only",
                                                         "-o", str(out)]))
            self.assertIs(report["attribution_required"], False)
            combined = json.loads(subprocess.check_output([*run, "credits", tmp, "-o",
                                                           str(Path(tmp)/"all.txt")]))
            self.assertFalse(combined["attribution_required"])
            json.loads(subprocess.check_output([*run, "sfx", "bend", "-o", str(out)]))
            combined = json.loads(subprocess.check_output([*run, "credits", tmp, "-o",
                                                           str(Path(tmp)/"all.txt")]))
            self.assertEqual([Path(f).name for f in combined["sources"][0]["files"]], ["cue.wav"])
            self.assertIn("EG-IPT", (Path(tmp)/"all.txt").read_text(encoding="utf8"))
        listing = json.loads(subprocess.check_output([*run, "list"]))
        self.assertEqual(listing["attribution_sources"]["eg_ipt"]["license"], "CC-BY-4.0")


if __name__ == "__main__":
    unittest.main()
