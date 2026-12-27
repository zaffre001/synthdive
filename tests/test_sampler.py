import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import numpy as np

from synthdive import analyze_sample, record_sample, render, sample_score
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.sampler import read_region


def tone(frequency, rate=RATE, seconds=.5):
    return .6*np.sin(np.arange(round(rate*seconds))*2*np.pi*frequency/rate)


def write_wav(path, sound, rate=RATE, width=2):
    # Encode each sample using the high bytes of signed 32-bit PCM.
    samples = np.rint(sound*2**31).astype("<i4").view("u1").reshape(-1, 4)
    data = samples[:, 4-width:]
    if width == 1:
        data = data ^ 128
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1 if sound.ndim == 1 else sound.shape[1], width, rate, 0, "NONE", ""))
        wav.writeframes(data.tobytes())


def frequency(sound):
    spectrum = np.abs(np.fft.rfft(sound[:, 0]*np.hanning(len(sound)), RATE*2))
    return np.argmax(spectrum)/2


class SamplerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source = self.folder/"pack_loop_120BPM_Bbmin.wav"
        write_wav(self.source, tone(440))

    def cli(self, *args, check=True, **kwargs):
        return subprocess.run([sys.executable, "-m", "synthdive", *args],
                              capture_output=True, text=True, check=check, **kwargs)

    def test_pcm_formats_and_stereo_analysis(self):
        x = tone(442, 44100)
        stereo = np.column_stack([x, -x])
        for width in (1, 2, 3, 4):
            with self.subTest(width=width):
                write_wav(self.source, stereo, 44100, width)
                samples, rate = read_region(self.source, {})
                self.assertEqual(rate, 44100)
                np.testing.assert_allclose(samples/32768, stereo, atol=2**(1-width*8)+1e-7)
                info = analyze_sample(self.source)
                self.assertEqual(info["channels"], 2)
                self.assertAlmostEqual(info["root_hz"], 442, delta=.1)
                self.assertEqual(info["root_note"], "A4")
                self.assertAlmostEqual(info["detune_cents"], 7.85, delta=.1)
                sound = mix_project(sample_score(self.source, pitch="A4", duration=.65))
                self.assertEqual(len(sound), round(.65*RATE))
                self.assertAlmostEqual(frequency(sound), 440, delta=1)
                np.testing.assert_allclose(sound[:, 0], -sound[:, 1], atol=.007)

    def test_filename_tags_are_separate_from_audio(self):
        info = json.loads(self.cli("analyze", self.source, "--start", ".1", "--end", ".3").stdout)
        self.assertEqual(info["seconds"], .2)
        self.assertEqual(info["filename_hints"], {"key": "Bbmin", "bpm": 120})
        self.assertEqual(info["root_note"], "A4")
        write_wav(self.source, np.random.default_rng(1).uniform(-.6, .6, RATE//2))
        self.assertIsNone(analyze_sample(self.source)["root_hz"])
        with self.assertRaisesRegex(ValueError, "no stable pitch"):
            sample_score(self.source, pitch="A4")
        self.assertGreater(mix_project(sample_score(self.source, transpose=-2)).std(), .01)

    def test_classic_pitch_duration_and_region(self):
        up = mix_project(sample_score(self.source, transpose=12))
        self.assertEqual(len(up), RATE//4)
        self.assertAlmostEqual(frequency(up), 880, delta=.5)
        down = mix_project(sample_score(self.source, root="A4", pitch="A3", tune_cents=50))
        self.assertEqual(len(down), round(.5*RATE/2**(-11.5/12)))
        self.assertAlmostEqual(frequency(down), 220*2**(.5/12), delta=.5)
        write_wav(self.source, np.r_[tone(220), tone(660)])
        cut = mix_project(sample_score(self.source, start=.5, end=.9, reverse=True))
        self.assertEqual(len(cut), round(.4*RATE))
        self.assertAlmostEqual(frequency(cut), 660, delta=.5)
        forward = mix_project(sample_score(self.source, start=.5, end=.9))
        np.testing.assert_array_equal(cut[500:-500], forward[::-1][500:-500])

    def test_time_and_pitch_can_change_independently(self):
        for kwargs, length in [({"stretch": 1.5}, .75), ({"duration": .23}, .23),
                               ({"bpm": 80}, .75), ({"bpm": 120, "source_bpm": 180}, .75),
                               ({"mode": "stretch"}, .5)]:
            with self.subTest(options=kwargs):
                mix = mix_project(sample_score(self.source, transpose=-12, **kwargs))
                self.assertEqual(len(mix), round(length*RATE))
                self.assertAlmostEqual(frequency(mix), 220, delta=1)
                self.assertGreater(mix[-2000:].std(), .1)
                self.assertEqual(mix[-1, 0], 0)

    def test_upward_transposition_suppresses_aliases(self):
        write_wav(self.source, .5*(tone(440)+tone(17000)))
        sound = mix_project(sample_score(self.source, transpose=12))[:, 0]
        spectrum = abs(np.fft.rfft(sound*np.hanning(len(sound))))
        # 34 kHz would otherwise fold to a spurious 14 kHz.
        self.assertLess(spectrum[14000//4], .001*spectrum[880//4])

    def test_loop_key_and_tempo_from_filename_or_explicit_tags(self):
        out = self.folder/"edited.wav"
        result = json.loads(self.cli("sample", self.source, "--key", "Cm", "--bpm", "100",
                                     "-o", out).stdout)
        self.assertEqual(result["samples"]["source"]["transpose"], 2)
        self.assertEqual(result["seconds"], .6)
        self.assertAlmostEqual(analyze_sample(out)["root_hz"], 440*2**(2/12), delta=1)
        score = sample_score(self.source, source_key="F#min", key="Em")
        self.assertEqual(score["samples"]["source"]["transpose"], -2)
        self.assertEqual(score["length"], .5)
        with self.assertRaisesRegex(ValueError, "major and minor"):
            sample_score(self.source, key="Cmaj")

    def test_attacks_keep_their_place_on_the_timeline(self):
        pulses = np.zeros(RATE*2)
        pulses[300::12000] = .8
        write_wav(self.source, pulses)
        for factor in (.5, .8, 1.2, 2):
            mix = mix_project(sample_score(self.source, stretch=factor))
            hits = np.flatnonzero(mix[:, 0] > .1)
            np.testing.assert_allclose(hits, np.flatnonzero(pulses)*factor, atol=RATE*.007)
        loop = mix_project(sample_score(self.source, mode="loop", duration=6))
        np.testing.assert_array_equal(np.flatnonzero(loop[:, 0] > .1), np.arange(300, 6*RATE, 12000))

    def test_score_layers_and_bgm_wrap(self):
        spec = {"file": self.source.name, "root": "A4", "mode": "loop"}
        note = dict(voice="sampler", sample="lead", pitch="A4", at=1.5, duration=1.5, release=.1)
        score = dict(kind="bgm", bpm=120, length=2, samples={"lead": spec}, events=[note])
        loop = mix_project(score, base_dir=self.folder)
        linear = dict(score, kind="sfx", length=2, events=[dict(note, at=.75, duration=.75)])
        del linear["bpm"]
        full = mix_project(linear, base_dir=self.folder)
        np.testing.assert_array_equal(loop, full[:RATE]+full[RATE:])
        part = dict(score, parts={"kit": {"layers": [dict(voice="sampler", sample="lead")]}},
                    events=[dict(part="kit", pitch="A4", at=1.5, duration=1.5, release=.1)])
        np.testing.assert_array_equal(loop, mix_project(part, base_dir=self.folder))

    def test_one_shot_and_reloading_same_path(self):
        spec = {"file": str(self.source)}
        event = dict(voice="sampler", sample="hit", pan=1)
        score = dict(kind="sfx", length=1, samples={"hit": spec}, events=[event])
        for pitch in (330, 440):
            write_wav(self.source, tone(pitch))
            sound = mix_project(score)
            self.assertLess(abs(sound[:, 0]).max(), 1e-12)
            self.assertEqual(abs(sound[RATE//2:]).max(), 0)
            self.assertAlmostEqual(frequency(sound[:, ::-1]), pitch, delta=.5)

    def test_nonghyeon_vibrato_follows_the_pluck(self):
        for shape, pitches in (("light", [440, 442.5, 439, 442.5]), ("sing", [440, 449, 437, 449.5])):
            sound = mix_project(sample_score(self.source, pitch="A4", nonghyeon=shape))
            for t, pitch in zip((.02, .15, .22, .32), pitches):
                window = sound[round((t-.018)*RATE):round((t+.018)*RATE)]
                self.assertAlmostEqual(frequency(window), pitch, delta=.75)

    def test_nonghyeon_push_is_a_timed_pitch_change(self):
        score = sample_score(self.source, mode="loop", duration=.9, nonghyeon="push")
        sound = mix_project(score)
        for t, cents in [(.04, 0), (.285, 143), (.8, 0)]:
            window = sound[round((t-.03)*RATE):round((t+.03)*RATE)]
            self.assertAlmostEqual(frequency(window), 440*2**(cents/1200), delta=.5)
        score["events"][0]["nonghyeon"] = dict(shape="push", speed=2, depth=.5)
        faster = mix_project(score)
        self.assertAlmostEqual(frequency(faster[round(.129*RATE):round(.159*RATE)]),
                               440*2**(71.5/1200), delta=.5)
        self.assertEqual(faster.shape, sound.shape)

    def test_nonghyeon_preserves_loop_and_stretch_note_off(self):
        for mode in ("loop", "stretch"):
            with self.subTest(mode=mode):
                score = sample_score(self.source, mode=mode, duration=.9, nonghyeon="push")
                sound = mix_project(score)
                self.assertEqual(len(sound), round(.9*RATE))
                self.assertGreater(sound[-RATE//50:].std(), .1)
                self.assertEqual(sound[-1, 0], 0)
        # The bend reads past .45 s. Use the real tail before looping back to the start.
        x = tone(440)
        x[:round(.45*RATE)] = 0
        write_wav(self.source, x)
        loop = mix_project(sample_score(self.source, mode="loop", duration=.45, nonghyeon="push"))
        self.assertGreater(loop[-RATE//50:].std(), .1)

    def test_nonghyeon_stereo_continuity_and_short_notes(self):
        x = tone(440, seconds=1.5)
        write_wav(self.source, np.column_stack([x, -x]))
        dry = mix_project(sample_score(self.source))
        shapes = json.loads(self.cli("list").stdout)["sampler_nonghyeon"]
        self.assertEqual(set(shapes), {"off", "light", "lean", "sing", "settle", "push", "rise", "soft", "fall"})
        for shape in shapes:
            with self.subTest(shape=shape):
                score = sample_score(self.source, nonghyeon=shape)
                sound = mix_project(score)
                self.assertEqual(sound.shape, dry.shape)
                self.assertEqual(np.array_equal(sound, dry), shape == "off")
                np.testing.assert_allclose(sound[:, 0], -sound[:, 1], atol=.0001)
                self.assertLess(np.abs(np.diff(sound[:, 0])).max(), .035)
                self.assertEqual(sound[-1, 0], 0)
                score["events"][0].update(duration=.001, pluck_response=True)
                short = mix_project(score)
                self.assertGreater(short.std(), 0)
                self.assertEqual(abs(short[47:]).max(), 0)

    def test_nonghyeon_defaults_overrides_and_summed_effects(self):
        score = sample_score(self.source, pitch="A4", duration=.7)
        plain = mix_project(score)
        spec, event = score["samples"]["source"], score["events"][0]
        spec.update(nonghyeon="light", pluck_response=True)
        played = mix_project(score)
        self.assertGreater(played[12000:18000].std(), plain[12000:18000].std()*1.8)
        event.update(nonghyeon="off", pluck_response=False)
        np.testing.assert_array_equal(mix_project(score), plain)
        event.update(nonghyeon=dict(shape="sing", depth=0))
        np.testing.assert_array_equal(mix_project(score), plain)
        layer = dict(voice="sampler", sample="source", nonghyeon="sing", pluck_response=False)
        score.update(parts={"lead": {"layers": [layer]}}, events=[dict(part="lead", pitch="A4", duration=.7)])
        np.testing.assert_array_equal(mix_project(score), mix_project(sample_score(
            self.source, pitch="A4", duration=.7, nonghyeon="sing")))
        score["events"][0].update(nonghyeon="light", pluck_response=True)
        np.testing.assert_array_equal(mix_project(score), played)
        wet = mix_project(dict(score, room=.2))
        np.testing.assert_allclose(mix_project(dict(score, room=.2, soft_clip=1.7)), np.tanh(1.7*wet))

    def test_nonghyeon_validation(self):
        score = sample_score(self.source)
        for value in (True, None, [], "bad", {}, {"shape": []}, {"shape": "light", "depth": True},
                      {"shape": "sing", "speed": 0}, {"shape": "push", "depth": 2.1},
                      {"shape": "rise", "extra": 2}):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, r"events\[0\]: nonghyeon"):
                mix_project(dict(score, events=[dict(score["events"][0], nonghyeon=value)]))
        for invalid in ({"nonghyeon": "bad"}, {"pluck_response": 1}):
            with self.assertRaisesRegex(ValueError, "samples.source"):
                mix_project(dict(score, samples={"source": dict(score["samples"]["source"], **invalid)}))
        with self.assertRaisesRegex(ValueError, "soft_clip"):
            mix_project(dict(score, soft_clip=5))
        with self.assertRaisesRegex(ValueError, r"events\[0\]"):
            mix_project(dict(score, events=[dict(voice="sine", duration=.2, nonghyeon="sing")]))

    def test_nonghyeon_cli_score_replays_without_script(self):
        score = self.folder/"voice.json"
        out, again = self.folder/"voice.wav", self.folder/"again.wav"
        self.cli("sample", self.source, "--pitch", "G4", "--nonghyeon", "settle",
                 "--pluck-response", "--score-out", score, "-o", out)
        event = json.loads(score.read_text())["events"][0]
        self.assertEqual(event["nonghyeon"], "settle")
        self.assertIs(event["pluck_response"], True)
        self.cli("render", score, "-o", again)
        self.assertEqual(out.read_bytes(), again.read_bytes())

    def test_cli_relative_path_round_trip_and_stdin(self):
        score = self.folder/"new"/"take.json"
        out = self.folder/"output.wav"
        again = self.folder/"again.wav"
        args = ("sample", self.source, "--pitch", "A3", "--stretch", "2", "--score-out", score, "-o", out)
        result = json.loads(self.cli(*args).stdout)
        self.assertEqual(result["frames"], RATE)
        data = json.loads(score.read_text())
        spec = data["samples"]["source"]
        self.assertFalse(Path(spec["file"]).is_absolute())
        self.assertAlmostEqual(spec["root"], 440, delta=.1)
        self.cli("render", score, "-o", again)
        self.assertEqual(out.read_bytes(), again.read_bytes())
        spec["file"] = str(self.source)
        self.cli("render", "-", "-o", again, input=json.dumps(data))
        self.assertEqual(out.read_bytes(), again.read_bytes())
        self.assertIn("sampler", json.loads(self.cli("list").stdout)["voices"])

    def test_bad_inputs_and_overwrite(self):
        for changes in (dict(start=.5), dict(end=.6), dict(start=.2, end=.1), dict(mode="loop"),
                        dict(attack=-1), dict(tune_cents=101), dict(root="H8"), dict(reverse=1),
                        dict(pitch=True), dict(stretch=0), dict(bpm=0), dict(mode="bad"),
                        dict(bpm=120, duration=.8), dict(stretch=1.2, mode="classic")):
            with self.subTest(options=changes), self.assertRaises(ValueError):
                sample_score(self.source, **changes)
        original = self.source.read_bytes()
        with self.assertRaisesRegex(ValueError, "overwrite"):
            render(sample_score(self.source), self.source)
        self.assertEqual(self.source.read_bytes(), original)
        score = sample_score(self.source)
        score["events"][0]["sample"] = "missing"
        with self.assertRaisesRegex(ValueError, r"events\[0\]: sample"):
            mix_project(score)
        self.source.write_bytes(original[:-10])
        result = self.cli("analyze", self.source, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("Truncated WAV", json.loads(result.stderr)["error"])

    @patch("synthdive.sampler.sys.platform", "darwin")
    @patch("synthdive.sampler.subprocess.run")
    def test_recording_is_explicit_bounded_and_preserves_pcm(self, run):
        data = (tone(440)*32768).astype("<i2").tobytes()
        run.return_value = subprocess.CompletedProcess([], 0, stdout=data, stderr=b"")
        path = self.folder/"mic.wav"
        info = record_sample(path, .5, device="2")
        self.assertEqual(info["root_note"], "A4")
        self.assertIn(":2", run.call_args.args[0])
        with wave.open(str(path)) as wav:
            self.assertEqual(wav.readframes(RATE), data)
        with self.assertRaisesRegex(ValueError, "new .wav"):
            record_sample(path, .5)
        run.assert_called_once()
        run.return_value = subprocess.CompletedProcess([], 1, stdout=b"", stderr=b"No input")
        other = self.folder/"bad.wav"
        with self.assertRaisesRegex(ValueError, "No input"):
            record_sample(other, .5)
        self.assertFalse(other.exists())
