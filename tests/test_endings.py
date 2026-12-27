import json
import math
import unittest
from unittest import mock

import numpy as np

from synthdive import instruments, winds
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.instruments import BANKS, WINDS, endings, names, play, roots


def rms(x):
    return float(np.sqrt(np.mean(x*x)))


def hz(key):
    return 440 * 2**((key-69)/12)


class EndingTests(unittest.TestCase):
    def test_bank_matches_the_wind_banks(self):
        sources = json.loads((BANKS/"sources.json").read_text(encoding="utf8"))
        recorded = {name for name in sources if name.startswith("wind_endings/")}
        self.assertEqual(recorded, {"wind_endings/"+name for name in endings()})
        for voice in WINDS:
            held = {name[:-2] for name in names(voice)}
            mine = {name[len(voice)+1:] for name in endings() if name.startswith(voice+"_")}
            with self.subTest(voice=voice):
                self.assertLessEqual(mine, held)
                # At most three notes of a voice (the clarinet) lack a usable ending.
                self.assertGreaterEqual(len(mine), len(held)-3)
                for name in mine:
                    # The ending is the same recording as its sustain.
                    self.assertEqual(sources[f"wind_endings/{voice}_{name}"], sources[f"{voice}/{name}_0"])

    def test_every_ending_joins_and_dies_away(self):
        held, tail, window = RATE//2, round(.6*RATE), RATE//50
        for voice in WINDS:
            for key in roots(voice):
                for velocity in (40, 115):
                    layer = int(velocity > 100 and f"{key}_1_0" in names(voice))
                    if f"{voice}_{key}_{layer}" not in endings():
                        continue
                    with self.subTest(voice=voice, key=key, velocity=velocity):
                        x = play(voice, hz(key), velocity, held, tail, .0004).mean(axis=1)
                        before = max(rms(x[i:i+window]) for i in range(held-RATE*3//10, held-window, window//2))
                        after = [rms(x[i:i+window]) for i in range(held, len(x)-window, window//2)]
                        # No louder than two tones of one level adding up, and no click at the join.
                        self.assertLess(max(after[:8]), 1.42*before)
                        steps = np.abs(np.diff(x))
                        self.assertLess(steps[held-RATE//100:held+RATE//10].max(), 1.5*steps[held//2:held].max())
                        # Gone within half a second, silent at the end of the release.
                        self.assertLess(min(after[:50]), .1*before)
                        self.assertLess(rms(x[-RATE//20:]), .01*before)

    def test_ending_keeps_the_note_and_the_held_part(self):
        held, tail = RATE, round(.5*RATE)
        for voice, key in (("horn", 55), ("flute", 81), ("oboe", 70), ("trombone", 53)):
            with self.subTest(voice=voice):
                x = play(voice, hz(key), 100, held, tail, .0004)
                short = play(voice, hz(key), 100, held, 0, .0004)
                # Everything before note-off is untouched (the last 6 ms of a note without release fades).
                np.testing.assert_array_equal(x[:held-RATE//100], short[:held-RATE//100])
                frame = x[held+RATE//50:held+RATE//50+RATE//8].mean(axis=1)
                peak = np.argmax(np.abs(np.fft.rfft(frame*np.hanning(len(frame)))))*8/hz(key)
                self.assertLess(abs(peak-round(peak)), .03*round(peak))
                # It is a different sound from the held tone faded out.
                faded = play(voice, hz(key), 100, held+tail, 0, .0004)[held:held+tail//2]
                self.assertGreater(rms(x[held:held+tail//2]-faded), .2*rms(faded))

    def test_notes_without_an_ending_still_fade(self):
        missing = [(voice, key, layer) for voice in WINDS for key in roots(voice)
                   for layer in range(1 + (f"{key}_1_0" in names(voice)))
                   if f"{voice}_{key}_{layer}" not in endings()]
        self.assertTrue(missing)
        held, tail = RATE//2, RATE//2
        for voice, key, layer in missing:
            with self.subTest(voice=voice, key=key, layer=layer):
                x = play(voice, hz(key), 127 if layer else 30, held, tail, .0004).mean(axis=1)
                body = rms(x[held//2:held])
                self.assertLess(rms(x[held+tail//2:]), .2*body)
                self.assertGreater(rms(x[held:held+tail//4]), .05*body)

    def test_release_sets_how_long_the_ending_rings(self):
        def tail(release):
            mix = mix_project(dict(kind="sfx", length=3, events=[
                dict(at=0, duration=1, voice="clarinet", pitch="F4", velocity=110, release=release)]))
            return mix[RATE:]
        short, long = tail(.15), tail(.8)
        self.assertEqual(np.abs(short[round(.16*RATE):]).max(), 0)
        self.assertGreater(rms(long[round(.16*RATE):round(.4*RATE)]), 0)
        self.assertEqual(np.abs(long[round(.81*RATE):]).max(), 0)
        # Both velocities of a blended note take their own ending.
        for velocity in (40, 77, 120):
            blended = play("trumpet", hz(72), velocity, RATE//2, RATE//2, .0004)
            self.assertTrue(np.isfinite(blended).all())
            self.assertLess(rms(blended[-RATE//20:]), .01*rms(blended[RATE//4:RATE//2]))

    def test_held_techniques_and_slurs_end_the_same_way(self):
        window = RATE//50

        def after(events):
            x = mix_project(dict(kind="sfx", length=3, events=events)).mean(axis=1)
            stop = round(max(e["at"]+e["duration"] for e in events)*RATE)
            before = max(rms(x[i:i+window]) for i in range(stop-RATE*3//10, stop-window, window//2))
            return [rms(x[i:i+window])/before for i in range(stop, stop+RATE//2-window, window//2)]

        def faded(events):
            # The same notes with no recorded endings to use.
            with mock.patch.object(instruments, "endings", dict), mock.patch.object(winds, "endings", dict):
                return after(events)

        for voice, pitch in (("flute", "A5"), ("oboe", "D5"), ("clarinet", "F4"), ("horn", "G3"),
                             ("trumpet", "C5"), ("trombone", "F3"), ("tuba", "A#1"), ("bassoon", "D3")):
            for style in ("vibrato", "legato"):
                with self.subTest(voice=voice, style=style):
                    note = [dict(at=0, duration=1, voice=voice, pitch=pitch, velocity=90,
                                 release=.5, articulation=style)]
                    level = after(note)
                    self.assertLess(max(level[:8]), 1.5)
                    self.assertLess(min(level[:45]), .1)
                    self.assertGreater(max(abs(a-b) for a, b in zip(level, faded(note))), .05)
        # Inside a slur nothing ends: only the last note of the line stops.
        slur = [dict(at=.5*i, duration=.5, voice="flute", pitch=pitch, velocity=90, release=.5,
                     articulation="legato") for i, pitch in enumerate(("E5", "F5", "G5"))]
        x = mix_project(dict(kind="sfx", length=3, events=slur)).mean(axis=1)
        body = rms(x[RATE//4:RATE*5//4])
        for change in (RATE//2, RATE):
            dip = min(rms(x[i:i+window]) for i in range(change-RATE//10, change+RATE//10, window//2))
            self.assertGreater(dip, .3*body)
        ending = after(slur)
        self.assertLess(min(ending[:25]), .1)
        self.assertGreater(max(abs(a-b) for a, b in zip(ending, faded(slur))), .05)


if __name__ == "__main__":
    unittest.main()
