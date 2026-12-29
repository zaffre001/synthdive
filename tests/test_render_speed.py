"""The faster paths must give the same sound as the direct ones they replace."""
import unittest

import numpy as np

from synthdive import instruments, pedals
from synthdive.audio import RATE, Memo, fast_len
from synthdive.engine import mix_project
from synthdive.instruments import add_room, interpolate


def cubic(source, pos):
    """The four-point interpolation as it is written out, on the whole padded source."""
    idx = pos.astype(int)
    u = (pos-idx)[:, None]
    x = np.pad(source, ((1, 2), (0, 0)), mode="edge").astype(float) / 32768
    a, b, c, d = (x[idx+i] for i in range(4))
    return b + .5*u*((c-a) + u*((2*a-5*b+4*c-d) + u*(3*(b-c)+d-a)))


class FastLengthTests(unittest.TestCase):
    def test_smallest_length_made_of_small_primes(self):
        def smooth(n):
            for p in (2, 3, 5):
                while n % p == 0:
                    n //= p
            return n == 1
        for n in (*range(1, 2000), 4430769, 5760000, 999983):
            with self.subTest(n=n):
                best = fast_len(n)
                self.assertGreaterEqual(best, n)
                self.assertTrue(smooth(best))
                self.assertFalse(any(smooth(m) for m in range(n, min(best, n+500))))


class InterpolateTests(unittest.TestCase):
    def test_same_bits_as_the_written_cubic(self):
        rng = np.random.default_rng(3)
        pcm = rng.integers(-32768, 32767, (4000, 2)).astype(np.int16)
        cases = {
            "rising": np.arange(900)*1.0595,
            "whole source": np.arange(3999*3)/3,
            "both edges": np.array([0, .25, 3998.5, 3999]),
            "inside only": 1500+np.arange(40)*.37,
            "backwards": np.linspace(3200, 10, 700),
            "one frame": np.array([17.5]),
        }
        for name, pos in cases.items():
            for source in (pcm, pcm[:, :1], pcm.astype(float)):
                with self.subTest(case=name, shape=source.shape, dtype=source.dtype):
                    np.testing.assert_array_equal(interpolate(source, pos), cubic(source, pos))

    def test_no_positions(self):
        self.assertEqual(interpolate(np.zeros((8, 2), np.int16), np.zeros(0)).shape, (0, 2))


class RoomTests(unittest.TestCase):
    def circular(self, dry, frames, decay):
        """Convolve at the loop's own length, which is slow when that length holds a large prime."""
        wet = np.zeros((frames, 2))
        size = int(1.65*RATE) if decay is None else round((.026+1.15*decay)*RATE)
        # A one-shot fades the end of its room. Keep that past the end of the response.
        probe = np.zeros((size+RATE, 2))
        probe[0] = 1
        add_room(probe, 1, False, decay)
        for side in range(2):
            ir = probe[:size, side].copy()
            ir[0] -= 1
            ir = np.bincount(np.arange(size) % frames, weights=ir, minlength=frames)
            wet[:, side] = np.fft.irfft(np.fft.rfft(dry.mean(axis=1))*np.fft.rfft(ir), n=frames)
        return dry + wet

    def test_loop_wraps_its_tail_at_any_length(self):
        rng = np.random.default_rng(5)
        # A prime number of frames, and a loop shorter than the room's response.
        for frames, decay in ((100003, None), (30011, None), (100003, .8), (20011, 2.5)):
            with self.subTest(frames=frames, decay=decay):
                dry = rng.standard_normal((frames, 2)) * np.exp(-np.arange(frames)/9000)[:, None]
                mix = dry.copy()
                add_room(mix, 1, True, decay)
                np.testing.assert_allclose(mix, self.circular(dry, frames, decay), atol=1e-9)

    def test_pedal_reverb_wraps_its_tail_at_any_length(self):
        rng = np.random.default_rng(6)
        settings = dict(decay=1.4, predelay_ms=12, style="hall", tone=.5)
        for frames in (100003, 30011):
            with self.subTest(frames=frames):
                bus = rng.standard_normal((frames, 2)) * np.exp(-np.arange(frames)/9000)[:, None]
                once = pedals.reverb(bus, settings, True)
                # As a one-shot played five times, the fourth pass hears the whole tail of those before it.
                passes = pedals.reverb(np.tile(bus, (5, 1)), settings, False)
                np.testing.assert_allclose(once, passes[3*frames:4*frames], atol=1e-9)


class MemoTests(unittest.TestCase):
    def test_returns_copies_and_runs_once(self):
        memo, runs = Memo(1 << 20), []
        def make():
            runs.append(1)
            return np.arange(6.)
        first = memo.get("a", make)
        first *= 0
        np.testing.assert_array_equal(memo.get("a", make), np.arange(6.))
        self.assertEqual(len(runs), 1)

    def test_drops_the_least_recently_used(self):
        memo = Memo(3*800)
        for key in "abc":
            memo.get(key, lambda: np.zeros(100))
        memo.get("a", lambda: self.fail("a is kept"))
        memo.get("d", lambda: np.zeros(100))
        self.assertEqual(set(memo.kept), {"a", "c", "d"})
        self.assertEqual(memo.size, 3*800)

    def test_passes_through_a_sound_over_the_limit(self):
        memo = Memo(100)
        big = np.zeros(1000)
        self.assertIs(memo.get("big", lambda: big), big)
        self.assertEqual((memo.size, memo.kept), (0, {}))


class RepeatTests(unittest.TestCase):
    def test_repeated_notes_match_first_renders(self):
        """A note taken from the memo, then shaped, is the note rendered from the bank."""
        note = dict(duration=.5, velocity=90)
        voices = [dict(voice="piano", pitch="C4"), dict(voice="strings", pitch="G3"), dict(voice="drums", piece="snare"),
                  dict(voice="sampler", sample="house.horizon", pitch="E4"), dict(voice="synth_vocal_chop", pitch="A3")]
        for voice in voices:
            with self.subTest(voice=voice["voice"]):
                event = {**note, **voice}
                if voice["voice"] == "drums":
                    del event["duration"]
                project = dict(kind="sfx", length=3, events=[dict(at=0, **event)])
                instruments.TUNED.__init__(instruments.TUNED.limit)
                cold = mix_project(project)
                warm = mix_project(project)
                np.testing.assert_array_equal(warm, cold)
                # Round robin gives the second strike another take. The third returns to the first.
                again = mix_project(dict(project, length=12, events=[dict(at=i, **event) for i in (0, 4, 8)]))
                np.testing.assert_array_equal(again[:RATE], cold[:RATE])
                np.testing.assert_array_equal(again[8*RATE:9*RATE], cold[:RATE])

    def test_another_pitch_at_the_same_length_is_not_a_repeat(self):
        pairs = [(dict(voice="piano"), "C4", "C#4"), (dict(voice="strings"), "G3", "A3"),
                 (dict(voice="sampler", sample="house.horizon"), "E4", "G4"),
                 (dict(voice="synth_vocal_chop"), "A3", "B3"), (dict(voice="synth_vocal_chop", breath=.6), "A3", "A3")]
        for voice, first, second in pairs:
            with self.subTest(voice=voice):
                plain = {k: v for k, v in voice.items() if k != "breath"}
                notes = [dict(plain, pitch=first, duration=.5), dict(voice, pitch=second, duration=.5)]
                solo = [mix_project(dict(kind="sfx", length=3, events=[dict(at=0, **note)])) for note in notes]
                both = mix_project(dict(kind="sfx", length=8, events=[dict(at=4*i, **note) for i, note in enumerate(notes)]))
                self.assertGreater(np.abs(solo[0]-solo[1]).max(), 1e-3)
                np.testing.assert_array_equal(both[:RATE], solo[0][:RATE])
                np.testing.assert_array_equal(both[4*RATE:5*RATE], solo[1][:RATE])


if __name__ == "__main__":
    unittest.main()
