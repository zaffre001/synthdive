import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

from synthdive import render


class SpliceSkillTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "agent home"
        self.project = self.root / "game"
        self.project.mkdir()
        self.skill = self.home/"skills"/"manage-splice-sounds"
        self.tool = self.skill/"scripts"/"splice_audio.py"

    def cli(self, *args, check=True):
        return subprocess.run([sys.executable, "-m", "synthdive", *args],
                              env={**os.environ, "CODEX_HOME": str(self.home)},
                              text=True, capture_output=True, check=check)

    def command(self, *args, check=True):
        return subprocess.run([sys.executable, self.tool, "--project-root", self.project, *args],
                              text=True, capture_output=True, check=check)

    def test_opt_in_and_conflicts(self):
        self.cli("list")
        status = json.loads(self.cli("skill", "status", "splice").stdout)
        self.assertEqual(status["status"], "not_installed")
        self.assertFalse(self.home.exists())
        result = json.loads(self.cli("skill", "install", "splice").stdout)
        self.assertTrue(result["changed"])
        self.assertEqual(Path(result["path"]), self.skill)
        self.assertEqual(list(self.project.iterdir()), [])
        self.assertTrue((self.skill/"agents"/"openai.yaml").is_file())
        self.assertTrue((self.skill/"references"/"manifest.md").is_file())
        self.assertFalse(json.loads(self.cli("skill", "install", "splice").stdout)["changed"])
        entry = self.skill/"SKILL.md"
        entry.write_text("locally modified")
        self.assertEqual(json.loads(self.cli("skill", "status", "splice").stdout)["status"], "conflict")
        result = self.cli("skill", "install", "splice", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("unchanged", json.loads(result.stderr)["error"])
        self.assertEqual(entry.read_text(), "locally modified")

    def prepare(self):
        self.cli("skill", "install", "splice")
        subprocess.run(["git", "init", "-q", self.project], check=True)
        self.command("init")
        self.wav = self.root/"테스트 sample.wav"
        x = np.sin(2*np.pi*440*np.arange(4800)/48000)
        with wave.open(str(self.wav), "wb") as wav:
            wav.setparams((1, 2, 48000, 0, "NONE", ""))
            wav.writeframes((x*10000).astype("<i2").tobytes())
        self.registration = ("register", "--file", self.wav, "--alias", "click",
                             "--url", "https://splice.com/sounds/sample/example",
                             "--credits", "2", "--used-by", "ui_confirm")

    def test_register_resolve_and_render(self):
        self.prepare()
        cue = self.project/"docs/audio/cue-sheet.md"
        cue.write_text("custom cue")
        self.command("init")
        self.assertEqual(cue.read_text(), "custom cue")
        self.command(*self.registration)
        self.assertNotEqual(self.command(*self.registration, check=False).returncode, 0)
        by_name = json.loads(self.command("resolve", "click").stdout)
        by_id = json.loads(self.command("resolve", "splice_0001").stdout)
        self.assertEqual(by_name, by_id)
        self.assertEqual(Path(by_id["file"]).read_bytes(), self.wav.read_bytes())
        score = dict(kind="sfx", length=.2, samples=by_id["samples"], events=[
            dict(voice="sampler", sample=by_id["source_id"], mode="stretch", duration=.2)])
        report = render(score, self.root/"preview.wav", base_dir=self.project)
        self.assertEqual(report["frames"], 9600)
        self.assertIn("splice_0001", report["samples"])
        self.assertIn("pending", self.command("audit").stdout)
        self.assertEqual(self.command("audit", "--require-local", check=False).returncode, 1)
        pdf = self.root/"private-name.pdf"
        pdf.write_bytes(b"%PDF-1.5\n%%EOF")
        self.command("attach-license", "--id", by_id["source_id"], "--license-pdf", pdf)
        audit = self.command("audit", "--require-local")
        self.assertIn("local_sources=1 licenses=1 recorded_credits=2 errors=0", audit.stdout)
        self.assertNotIn(pdf.name, (self.project/".splice-sounds.json").read_text())
        git = subprocess.run(["git", "-C", self.project, "status", "--porcelain", "-uall"],
                             capture_output=True, text=True, check=True)
        self.assertNotIn(".audio-work", git.stdout)
        Path(by_id["file"]).write_bytes(b"changed")
        self.assertEqual(self.command("resolve", "click", check=False).returncode, 1)
        self.assertIn("hash mismatch", self.command("audit", check=False).stdout)

    def test_source_is_not_copied_to_unprotected_or_redirected_path(self):
        self.prepare()
        (self.project/".gitignore").write_text("")
        self.assertNotEqual(self.command(*self.registration, check=False).returncode, 0)
        self.assertFalse((self.project/".audio-work/source/splice"/self.wav.name).exists())
        self.command("init")
        link = self.project/".audio-work"/"redirected"
        link.symlink_to(self.root, target_is_directory=True)
        path = self.project/".splice-sounds.json"
        data = json.loads(path.read_text())
        data["paths"]["source_dir"] = "redirected"
        path.write_text(json.dumps(data))
        self.assertIn("Unsafe project path", self.command(*self.registration, check=False).stderr)
