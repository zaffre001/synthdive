import contextlib
import io
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np

from examples.guitar.render import print_mix, score_for
from synthdive.audio import RATE


def read24(path):
    with wave.open(str(path)) as wav:
        data = np.frombuffer(wav.readframes(wav.getnframes()), "u1").reshape(-1, 2, 3)
        pcm = data @ [1, 256, 65536]
        return wav.getparams()[:3], (pcm+2**23) % 2**24-2**23


class GuitarSessionTests(unittest.TestCase):
    def test_tapping_resolves_into_the_original_arm_takes(self):
        for previous, current, length in (("dive", "tap", 18), ("dive_alt", "tap_long", 34)):
            before, after = (score_for(name)["events"] for name in (previous, current))
            self.assertEqual([e for e in before if e["at"] >= 13.16],
                             [e for e in after if e["at"] >= 13.16])
            run = [e for e in after if e["at"] < 13.16][-1]
            self.assertEqual(1+len(run["moves"]), length)
            last_tap = max(m["at"] for m in run["moves"] if m["technique"] == "tap")
            self.assertGreater((13.16-run["at"]-last_tap)*60/112, .18)
            self.assertLess(run["at"]+run["duration"], 13.16)

    def test_studio_mix_sums_after_quantization(self):
        band = np.full((round(32*60*RATE/112), 2), [1001, -2001], dtype=np.int64)
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                print_mix("tap", band, out)
            fmt, master = read24(out/"tap_master.wav")
            self.assertEqual(fmt, (2, 3, RATE))
            _, lead = read24(out/"tap_lead.wav")
            np.testing.assert_array_equal(lead + band, master)
            self.assertGreater(lead.std(), 0)
            self.assertTrue((out/"tap_controls.mid").read_bytes().startswith(b"MThd"))
