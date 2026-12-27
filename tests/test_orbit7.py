import itertools
import unittest

import numpy as np

from examples.orbit7.render import scene
from examples.orbit7.sounds import DURATION, LOOKS, SECONDS, cabin, score, signal
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.sfx_styles import ACTIONS


def pcm(source):
    x = mix_project(source)
    return np.rint(x * (32767 * 10**(source["peak_db"]/20) / np.abs(x).max())).astype(np.int32)


class OrbitComparison(unittest.TestCase):
    def test_paired_cues_and_all_mission_choices(self):
        self.assertEqual(tuple(DURATION), ACTIONS)
        sounds = {}
        for action, duration in DURATION.items():
            core = signal(action)
            self.assertTrue(core)
            for look in LOOKS:
                project = score(action, look)
                self.assertEqual(project["events"][:len(core)], core)
                sound = sounds[look, action] = pcm(project)
                self.assertEqual(sound.shape, (round(RATE*duration), 2))
                self.assertTrue((sound[[0, -1]] == 0).all())
                self.assertGreater(np.max(np.abs(sound)), 5000)
            a, b = (sounds[look, action].astype(float).ravel() for look in LOOKS)
            self.assertLess(abs(np.corrcoef(a, b)[0, 1]), .93)
        bed = pcm(cabin())
        self.assertEqual(len(bed), round(RATE*SECONDS))
        for picks in itertools.product(LOOKS, repeat=len(ACTIONS)):
            mission = scene(bed, sounds, dict(zip(ACTIONS, picks)))
            self.assertLess(np.max(np.abs(mission)), 32767)
            np.testing.assert_array_equal(mission[:RATE//4], bed[:RATE//4])
        self.assertTrue((bed[[0, -1]] == 0).all())

    def test_helmet_receiver_and_acoustic_mix(self):
        import json
        import tempfile
        import wave
        from pathlib import Path
        from synthdive import render
        from examples.orbit7.helmet import mix_score, sources, without_radio

        sounds = {}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            for action in ACTIONS:
                for name, project in sources(action).items():
                    render(project, path/"stems"/f"{action}-{name}.wav")
                mix = mix_score(action)
                self.assertEqual(mix["parts"]["radio"]["effects"]["reverb_send"], 0)
                muted = without_radio(mix, path)
                for version, project in (("helmet", mix), ("muted", muted)):
                    dest = path/"cue.wav"
                    render(json.loads(json.dumps(project)), dest, base_dir=path)
                    with wave.open(str(dest)) as f:
                        data = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
                    self.assertEqual(len(data), round(RATE*DURATION[action]))
                    self.assertTrue((data[[0, -1]] == 0).all())
                    sounds[version, action] = data.astype(np.int32)
                diff = sounds["helmet", action] - sounds["muted", action]
                self.assertGreater(np.abs(diff).max(), 100)
                if action == "hurt":
                    # Alarm only enters after the impact. Muting it must not boost the hit.
                    self.assertLessEqual(np.abs(diff[:RATE//10]).max(), 1)
                sounds["cartoon", action] = pcm(score(action, "cartoon"))
            bed = pcm(cabin())
            for picks in itertools.product(("cartoon", "helmet"), repeat=len(ACTIONS)):
                mission = scene(bed, sounds, dict(zip(ACTIONS, picks)))
                self.assertLess(np.abs(mission).max(), 32767)
