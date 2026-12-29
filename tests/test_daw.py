import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.daw import DAWS, PPQ, export_daw


def read_midi(path):
    """Format, ticks per quarter note and, per track, [tick, status, data...] events with meta as (0xff, kind, bytes)."""
    data = Path(path).read_bytes()
    assert data[:4] == b"MThd"
    size, form, count, ppq = struct.unpack(">IHHH", data[4:14])
    pos, tracks = 8+size, []
    for _ in range(count):
        assert data[pos:pos+4] == b"MTrk"
        end = pos+8+struct.unpack(">I", data[pos+4:pos+8])[0]
        pos += 8
        tick, events = 0, []

        def number():
            nonlocal pos
            value = 0
            while True:
                byte = data[pos]
                pos += 1
                value = value << 7 | byte & 127
                if byte < 128:
                    return value
        while pos < end:
            tick += number()
            status = data[pos]
            pos += 1
            if status == 0xff:
                kind = data[pos]
                pos += 1
                length = number()
                events.append((tick, 0xff, kind, data[pos:pos+length]))
                pos += length
            else:
                length = 1 if status & 0xf0 == 0xc0 else 2
                events.append((tick, status, *data[pos:pos+length]))
                pos += length
        tracks.append(events)
    return form, ppq, tracks


def notes(track):
    """(start, stop, key, velocity, channel) of every note, in order of onset."""
    sounding, out = {}, []
    for tick, status, *rest in track:
        if status & 0xf0 == 0x90:
            sounding[rest[0]] = (tick, rest[1])
        elif status & 0xf0 == 0x80:
            start, velocity = sounding.pop(rest[0])
            out.append((start, tick, rest[0], velocity, status & 15))
    assert not sounding
    return sorted(out)


def name(track):
    return next(e[3].decode() for e in track if e[1] == 0xff and e[2] == 3)


def read_wav(path):
    with wave.open(str(path)) as f:
        raw, width, rate, channels = f.readframes(f.getnframes()), f.getsampwidth(), f.getframerate(), f.getnchannels()
    assert (rate, channels) == (RATE, 2)
    if width == 2:
        return np.frombuffer(raw, "<i2").reshape(-1, 2)/32768
    octets = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
    value = octets[:, 0] | octets[:, 1] << 8 | octets[:, 2] << 16
    return ((value ^ 0x800000)-0x800000).reshape(-1, 2)/8388607


LOOP = dict(kind="bgm", bpm=104, length=8, room=.3, parts={
    "lead": {"layers": [dict(voice="strings"), dict(voice="flute", octave=1, gain=.5)],
             "effects": {"lowpass": 4000, "reverb_send": 1.5}}}, events=[
    dict(at=0, duration=2, part="lead", pitch="A4", velocity=90),
    dict(at=2, duration=1.5, part="lead", pitch="C5", velocity=70),
    dict(at=0, duration=2, voice="piano", pitch="A2", velocity=100),
    dict(at=1, duration=3, voice="piano", pitch="A2", velocity=60),
    dict(at=6.5, duration=4, voice="piano", pitch=329.63, velocity=80),
    dict(at=0, voice="drums", piece="kick", velocity=110),
    dict(at=1, voice="drums", piece="snare_ghost", velocity=50),
    dict(at=3, voice="sampler", sample="house.tick"),
    dict(at=4, duration=.5, voice="sampler", sample="house.horizon", pitch="E4"),
    dict(at=5, duration=.5, voice="noise", pitch=800),
])


class DawExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_midi_carries_the_score_as_written(self):
        result = export_daw(LOOP, self.root/"out", name="loop", stems=False)
        form, ppq, tracks = read_midi(self.root/"out"/"loop.mid")
        self.assertEqual((form, ppq), (1, PPQ))
        conductor = {e[2]: e[3] for e in tracks[0] if e[1] == 0xff}
        self.assertEqual(int.from_bytes(conductor[0x51], "big"), round(60e6/104))
        self.assertEqual(conductor[0x58], bytes([4, 2, 24, 8]))
        # Every track ends with the loop, so a clip made from it repeats in time.
        for track in tracks:
            self.assertEqual(track[-1], (8*PPQ, 0xff, 0x2f, b""))
        by_name = {name(track): track for track in tracks[1:]}
        self.assertEqual(list(by_name), ["lead", "piano", "drums", "house.tick", "house.horizon"])
        # A part is written once, at its written pitch, however many layers sound.
        self.assertEqual([n[:4] for n in notes(by_name["lead"])],
                         [(0, 2*PPQ, 69, 90), (2*PPQ, round(3.5*PPQ), 72, 70)])
        # The same key struck while it sounds ends the earlier note. A note past the loop ends with it.
        self.assertEqual([n[:4] for n in notes(by_name["piano"])],
                         [(0, PPQ, 45, 100), (PPQ, 4*PPQ, 45, 60), (round(6.5*PPQ), 8*PPQ, 64, 80)])
        self.assertEqual([e[1:] for e in by_name["piano"] if e[1] & 0xf0 == 0xc0], [(0xc1, 0)])
        # Percussion is on channel 10 at its General MIDI key, with or without a key of its own in the bank.
        self.assertEqual([(n[0], n[2], n[4]) for n in notes(by_name["drums"])], [(0, 36, 9), (PPQ, 38, 9)])
        self.assertEqual([(n[0], n[2], n[4]) for n in notes(by_name["house.tick"])], [(3*PPQ, 42, 9)])
        self.assertEqual([(n[0], n[2]) for n in notes(by_name["house.horizon"])], [(4*PPQ, 64)])
        rows = {t["name"]: t for t in result["tracks"]}
        self.assertEqual((rows["noise"]["notes"], rows["noise"]["without_pitch"]), (0, 1))
        self.assertEqual((rows["lead"]["program"], rows["lead"]["channel"]), (48, 1))
        self.assertFalse((self.root/"out"/"stems").exists())
        # Without stems the mix is the render itself.
        render(LOOP, self.root/"plain.wav")
        self.assertEqual((self.root/"out"/"loop_mix.wav").read_bytes(), (self.root/"plain.wav").read_bytes())

    def test_seconds_follow_the_tempo_map(self):
        score = dict(kind="sfx", length=12, notation=dict(time="6/8", tempo=[[1, 90], [2, 60], [3, 120]], offset=.5),
                     events=[dict(at=at, duration=.25, voice="piano", pitch="C4") for at in (0, .5, 2.4, 5.6, 11)])
        result = export_daw(score, self.root/"out", stems=False)
        _, ppq, tracks = read_midi(self.root/"out"/"song.mid")
        tempos = [(e[0], int.from_bytes(e[3], "big")) for e in tracks[0] if e[1] == 0xff and e[2] == 0x51]
        self.assertEqual([round(60e6/t) for _, t in tempos], [90, 60, 120])

        def seconds(tick):
            total = 0
            for (at, tempo), (until, _) in zip(tempos, tempos[1:]+[(tick, 0)]):
                total += (min(tick, until)-at)*tempo/1e6/ppq if tick > at else 0
            return total
        for note, at in zip(notes(tracks[1]), (0, .5, 2.4, 5.6, 11)):
            self.assertAlmostEqual(seconds(note[0]), at, delta=.002)
        self.assertAlmostEqual(seconds(tracks[0][-1][0]), 12, delta=.002)
        self.assertEqual(result["time"], "6/8")
        self.assertEqual(result["tempo"], [[1, 90], [2, 60], [3, 120]])
        # Bar 1 starts half a second in, which is three quarters of a beat at 90.
        self.assertAlmostEqual(result["first_bar_at_beats"], .75)

    def test_stems_sum_to_the_mix(self):
        result = export_daw(LOOP, self.root/"out", name="loop")
        folder = self.root/"out"
        mix = read_wav(folder/"loop_mix.wav")
        self.assertEqual(len(mix), round(8*60/104*RATE))
        render(LOOP, self.root/"plain.wav")
        self.assertLessEqual(np.abs(mix-read_wav(self.root/"plain.wav")).max()*32768, 1.001)
        files = sorted(p.name for p in (folder/"stems").iterdir())
        self.assertEqual(files, ["01_lead.wav", "02_piano.wav", "03_drums.wav", "04_house.tick.wav",
                                 "05_house.horizon.wav", "06_noise.wav", "07_reverb.wav"])
        self.assertEqual([t["stem"] for t in result["tracks"]], ["stems/"+f for f in files[:-1]])
        self.assertEqual(result["reverb_stem"], "stems/07_reverb.wav")
        stems = {f: read_wav(folder/"stems"/f) for f in files}
        total = sum(stems.values())
        self.assertTrue(all(len(x) == len(mix) for x in stems.values()))
        # One gain for all stems: their sum is the mix at its own level.
        self.assertLess(np.abs(total*(np.abs(mix).max()/np.abs(total).max())-mix).max()*32768, 1.5)
        # The piano is nowhere but in its own stem, and the room is nowhere but in the reverb.
        dry = export_daw(dict(LOOP, room=0), self.root/"dry", name="loop")
        self.assertNotIn("reverb_stem", dry)
        gain = 10**((result["stem_gain_db"]-dry["stem_gain_db"])/20)
        self.assertLess(np.abs(stems["02_piano.wav"]-gain*read_wav(self.root/"dry"/"stems"/"02_piano.wav")).max(), 1e-4)

    def test_soft_clip_stays_on_the_mix(self):
        score = dict(LOOP, soft_clip=2.5)
        result = export_daw(score, self.root/"out", name="loop")
        self.assertEqual(result["soft_clip_on_mix_only"], 2.5)
        render(score, self.root/"plain.wav")
        mix = read_wav(self.root/"out"/"loop_mix.wav")
        self.assertLessEqual(np.abs(mix-read_wav(self.root/"plain.wav")).max()*32768, 1.001)
        total = sum(read_wav(p) for p in (self.root/"out"/"stems").iterdir())
        self.assertGreater(np.abs(total/np.abs(total).max()-mix/np.abs(mix).max()).max(), .01)

    def test_credits_and_refusal(self):
        score = dict(kind="sfx", length=2, events=[dict(at=0, duration=1, voice="electric_guitar", pitch="E3")])
        result = export_daw(score, self.root/"out")
        self.assertTrue(result["attribution_required"])
        self.assertEqual(Path(result["credits_file"]), self.root/"out"/"song_mix.credits.txt")
        self.assertIn("song_mix.wav", Path(result["credits_file"]).read_text(encoding="utf8"))
        with self.assertRaisesRegex(ValueError, "attribution"):
            export_daw(score, self.root/"refused", cc0_only=True)
        self.assertFalse((self.root/"refused").exists())
        for bad in ("", "a/b", "a b"):
            with self.subTest(name=bad), self.assertRaises(ValueError):
                export_daw(score, self.root/"refused", name=bad)
        with self.assertRaisesRegex(ValueError, "daw must be"):
            export_daw(score, self.root/"refused", daw="tracker")

    def test_cli_reports_briefly_and_adds_import_steps(self):
        path = self.root/"night ferry.json"
        path.write_text(json.dumps(LOOP), encoding="utf8")

        def cli(*args, check=True):
            return subprocess.run([sys.executable, "-m", "synthdive", *args], text=True, capture_output=True, check=check)
        daw = next(iter(DAWS))
        result = cli("daw", path, "-o", self.root/"out", "--daw", daw, "--name", "ferry")
        brief = json.loads(result.stdout)
        self.assertEqual(result.stdout.count("\n"), 1)
        self.assertEqual(brief["tracks"], ["lead", "piano", "drums", "house.tick", "house.horizon", "noise"])
        self.assertEqual((brief["stems"], brief["audio_only"], brief["tempo"], brief["time"], brief["loop"]),
                         (7, ["noise"], 104, "4/4", True))
        self.assertEqual((brief["daw"], brief["import"]), (daw, DAWS[daw]))
        self.assertTrue(all(isinstance(step, str) and step for step in DAWS[daw]))
        full = json.loads((self.root/"out"/"export.json").read_text(encoding="utf8"))
        self.assertEqual(full["tracks"][1], dict(name="piano", notes=3, program=0, channel=2,
                                                 stem="stems/02_piano.wav", peak_dbfs=full["tracks"][1]["peak_dbfs"]))
        self.assertTrue((self.root/"out"/"ferry.mid").is_file())
        # Without --name the files take the score's file name, made safe for a path.
        cli("daw", path, "-o", self.root/"other", "--no-stems")
        self.assertEqual(sorted(p.name for p in (self.root/"other").iterdir()),
                         ["export.json", "night_ferry.mid", "night_ferry_mix.wav"])
        self.assertEqual(cli("daw", path, "-o", self.root/"out", "--daw", "tracker", check=False).returncode, 2)

    def test_every_daw_has_steps(self):
        self.assertEqual(set(DAWS), {"ableton", "logic", "garageband", "fl_studio", "reaper", "cubase",
                                     "studio_one", "bitwig", "pro_tools"})
        for daw, steps in DAWS.items():
            with self.subTest(daw=daw):
                self.assertTrue(2 <= len(steps) <= 5)
                self.assertTrue(all(len(step) <= 220 for step in steps))

    def test_skill_installs_on_request_only(self):
        home = self.root/"agent home"

        def cli(*args, check=True):
            return subprocess.run([sys.executable, "-m", "synthdive", *args], text=True, capture_output=True,
                                  check=check, env={**os.environ, "CODEX_HOME": str(home)})
        self.assertEqual(json.loads(cli("skill", "status", "daw").stdout)["status"], "not_installed")
        self.assertFalse(home.exists())
        result = json.loads(cli("skill", "install", "daw").stdout)
        skill = home/"skills"/"export-to-daw"
        self.assertEqual((result["name"], Path(result["path"]), result["changed"]), ("export-to-daw", skill, True))
        self.assertEqual(sorted(p.relative_to(skill).as_posix() for p in skill.rglob("*") if p.is_file()),
                         ["SKILL.md", "agents/openai.yaml"])
        text = (skill/"SKILL.md").read_text(encoding="utf8")
        self.assertTrue(text.startswith("---\nname: export-to-daw\n"))
        # The skill names exactly the DAWs the command accepts.
        for daw in DAWS:
            self.assertIn(f"`{daw}`", text)
        self.assertFalse(json.loads(cli("skill", "install", "export-to-daw").stdout)["changed"])
        self.assertFalse((home/"skills"/"manage-splice-sounds").exists())


if __name__ == "__main__":
    unittest.main()
