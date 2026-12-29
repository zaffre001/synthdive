"""The faster paths must give the same sound as the direct ones they replace."""
from concurrent.futures import ThreadPoolExecutor
import os
import threading
import unittest
from unittest import mock

import numpy as np

from synthdive import instruments, pedals
from synthdive.audio import RATE, REACH, Memo, convolve, equalize, fast_len, scale_spectrum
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


class FilterTests(unittest.TestCase):
    def test_block_convolution_is_the_direct_sum(self):
        rng = np.random.default_rng(8)
        # Around the shortest signal and kernel that are transformed, and around the edge of a block.
        for size in (600, 4095, 4096, 16384, 60001):
            x = rng.standard_normal(size)
            for taps in (5, 23, 24, 65, 385, 513):
                kernel = rng.standard_normal(taps)
                for mode in ("full", "same", "valid"):
                    with self.subTest(size=size, taps=taps, mode=mode):
                        np.testing.assert_allclose(convolve(x, kernel, mode), np.convolve(x, kernel, mode),
                                                   rtol=0, atol=1e-11)

    def test_same_keeps_the_length_of_a_signal_shorter_than_the_kernel(self):
        x, kernel = np.arange(40.), np.ones(65)
        np.testing.assert_allclose(convolve(x, kernel, "same"), np.convolve(x, kernel)[32:72])

    def test_stereo_pair_is_filtered_as_two_channels(self):
        rng = np.random.default_rng(9)
        for n in (4000, 4001, 7919):
            for channels in (1, 2):
                with self.subTest(n=n, channels=channels):
                    x = rng.standard_normal((n, channels))
                    response = rng.random(n//2+1)
                    direct = np.fft.irfft(np.fft.rfft(x, axis=0)*response[:, None], n=n, axis=0)
                    np.testing.assert_allclose(scale_spectrum(x, response), direct, rtol=0, atol=1e-12)

    def test_a_silent_side_stays_silent(self):
        x = np.random.default_rng(10).standard_normal((4001, 2))
        x[:, 1] = 0
        self.assertFalse(scale_spectrum(x, np.linspace(1, 0, 2001))[:, 1].any())

    def test_long_loops_hear_the_same_filter(self):
        rng = np.random.default_rng(11)
        bends = lambda f: 1/np.sqrt((1+(f/7800)**4) * (1+(60/np.maximum(f, 1e-9))**4))
        corners = lambda f: 10**(np.interp(f, [0, 120, 200, 2170, 24000], [-80, -25, -6, 2, -80])/20)
        # Twice a large prime. Loud ends would expose a seam.
        n = 2*433459
        self.assertGreater(n, 4*REACH)
        self.assertNotEqual(fast_len(n), n)
        x = rng.uniform(-1, 1, (n, 2))
        for curve, error in ((bends, 1e-9), (corners, 1e-5)):
            direct = scale_spectrum(x, curve(np.fft.rfftfreq(n, 1/RATE)))
            fast = equalize(x, curve)
            np.testing.assert_allclose(fast, direct, rtol=0, atol=error)
            # Starting the loop elsewhere only moves the result.
            np.testing.assert_allclose(equalize(np.roll(x, 5000, axis=0), curve), np.roll(fast, 5000, axis=0),
                                       rtol=0, atol=1e-12)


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
        sound = memo.get("big", lambda: big)
        np.testing.assert_array_equal(sound, big)
        # Another thread may have waited for the same array, so the caller still gets a copy.
        self.assertIsNot(sound, big)
        self.assertEqual((memo.size, memo.kept), (0, {}))


    def test_threads_wait_for_one_make(self):
        memo, runs, gate = Memo(1 << 20), [], threading.Barrier(4)
        def make():
            runs.append(1)
            threading.Event().wait(.05)
            return np.arange(6.)
        def ask(_):
            gate.wait()
            return memo.get("a", make)
        with ThreadPoolExecutor(4) as pool:
            for sound in pool.map(ask, range(4)):
                np.testing.assert_array_equal(sound, np.arange(6.))
        self.assertEqual((len(runs), memo.size), (1, 48))

    def test_a_failed_make_can_be_asked_for_again(self):
        memo = Memo(1 << 20)
        with self.assertRaises(ValueError):
            memo.get("a", lambda: np.ones(3).reshape(2))
        np.testing.assert_array_equal(memo.get("a", lambda: np.ones(3)), np.ones(3))


class ThreadTests(unittest.TestCase):
    def mixed(self, project, count):
        with mock.patch.dict(os.environ, SYNTHDIVE_WORKERS=str(count)):
            return mix_project(project)

    def test_same_bits_on_any_number_of_threads(self):
        riff = [dict(voice="electric_guitar", articulation="picking", at=.5*i, duration=.45, string=5, fret=3+i % 3,
                     drive=.5, velocity=70+7*i) for i in range(8)]
        chords = [dict(voice="electric_guitar", articulation="power_chord", at=i+.02, duration=.7, pitch="E3",
                       direction=("down", "up")[i % 2], drive=.7) for i in range(4)]
        solo = [dict(voice="electric_guitar", at=i, duration=.8, string=2, fret=7, pick_contact=.6,
                     pickup_texture=.4) for i in range(4)]
        events = [*riff, *chords, *solo]
        for i in range(8):
            # Noise voices share one random sequence. Drums, strings and piano take turns between recordings.
            events += [dict(voice="hat", at=.5*i, duration=.1), dict(voice="snare", at=.5*i+.25, duration=.2),
                       dict(voice="drums", piece="closed_hat", at=.5*i), dict(voice="piano", pitch="C4", at=.5*i, duration=.4),
                       dict(voice="strings", pitch="G3", at=.5*i, duration=.6)]
        project = dict(kind="bgm", bpm=97, length=4, room=.2, events=events)
        one = self.mixed(project, 1)
        for count in (2, 7):
            with self.subTest(threads=count):
                np.testing.assert_array_equal(self.mixed(project, count), one)

    def test_stems_with_effects_on_any_number_of_threads(self):
        parts = {name: dict(layers=[dict(voice=voice)], effects=dict(chain=[dict(type=kind)], lowpass=6000))
                 for name, voice, kind in (("lead", "sine", "amp"), ("low", "bass", "overdrive"), ("top", "bell", "chorus"))}
        events = [dict(part=name, pitch="A3", at=i, duration=.8) for name in parts for i in range(3)]
        project = dict(kind="bgm", bpm=97, length=4, room=.2, parts=parts, events=events)
        split = lambda index: events[index]["part"]
        results = []
        for count in (1, 4):
            with mock.patch.dict(os.environ, SYNTHDIVE_WORKERS=str(count)):
                results.append(mix_project(project, split=split))
        one, four = results
        self.assertEqual(list(one), ["lead", "low", "top", None])
        for name in one:
            np.testing.assert_array_equal(four[name], one[name])

    def test_the_first_event_that_fails_is_reported(self):
        # The strum is only found too long while it is sounded, after the next event is read.
        late = dict(voice="electric_guitar", articulation="power_chord", at=0, duration=.02, pitch="E3", strum_ms=80)
        outside = dict(voice="sine", at=.9, duration=.5)
        with self.assertRaisesRegex(ValueError, r"^events\[0\]: strum_ms"):
            self.mixed(dict(kind="sfx", length=1, events=[late, outside]), 4)

    def test_setting_is_checked(self):
        note = dict(kind="sfx", length=1, events=[dict(voice="sine", at=0, duration=.5)])
        for value in ("0", "-2", "many", "65"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "SYNTHDIVE_WORKERS"):
                self.mixed(note, value)


    @unittest.skipUnless(hasattr(os, "fork"), "requires fork")
    def test_a_forked_process_opens_its_own_banks(self):
        instruments.names("harp")
        instruments.bank("harp")
        child = os.fork()
        if not child:
            os._exit(instruments.bank.cache_info().currsize)
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), 0)
        self.assertGreater(instruments.bank.cache_info().currsize, 0)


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
