import json
import subprocess
import sys
import unittest

import numpy as np

from synthdive.engine import mix_project
from synthdive.parts import PARTS, catalog, expand


def project(events, **more):
    return dict(kind="sfx", length=3, events=events, **more)


def voices(events, **more):
    return [e["voice"] for e in expand(project(events, **more))[0]["events"]]


class PartTests(unittest.TestCase):
    def test_harmonics_use_sounding_range_with_layer_limits(self):
        event = dict(part="lead", pitch="E6", articulation="pinch_harmonic", duration=.3)
        layer = dict(voice="electric_guitar")
        parts = {"lead": {"layers": [layer]}}
        reference = mix_project(project([dict(layer, pitch="E6", articulation="pinch_harmonic",
                                              duration=.3)]))
        np.testing.assert_array_equal(mix_project(project([event], parts=parts)), reference)
        with self.assertRaisesRegex(ValueError, "no layer"):
            voices([dict(event, articulation="picking")], parts=parts)
        layer.update(octave=1, note_limit=["D5", "E5"], articulation="pinch_harmonic")
        shifted = dict(part="lead", pitch="E5", duration=.3)
        np.testing.assert_array_equal(mix_project(project([shifted], parts=parts)), reference)
        with self.assertRaisesRegex(ValueError, "no layer"):
            voices([dict(shifted, pitch="F5")], parts=parts)

    def test_every_built_in_part_sounds(self):
        listed = json.loads(subprocess.run([sys.executable, "-m", "synthdive", "list"], capture_output=True,
                                           check=True, text=True).stdout)["parts"]
        self.assertEqual(listed, json.loads(json.dumps(catalog())))
        for name, entry in listed.items():
            with self.subTest(part=name):
                for pitch in entry["range"]:
                    mix = mix_project(project([dict(at=0, duration=.5, part=name, pitch=pitch, velocity=110)]))
                    self.assertGreater(np.std(mix), .0001)
                # Every layer has notes of its own to play.
                self.assertTrue(all(one["voice"] == "drums" or one["range"] for one in entry["layers"]))

    def test_part_equals_its_layers(self):
        event = dict(at=.25, duration=1, pitch="Bb4", velocity=96, gain=.5, pan=.1)
        layers = [dict(voice="strings", gain=.8, pan=-.3, release=.4),
                  dict(voice="flute", octave=1, transpose=-2, velocity_offset=-20),
                  dict(voice="sine", gain=.2, octave=-1)]
        by_hand = [
            dict(at=.25, duration=1, voice="strings", pitch="Bb4", velocity=96, gain=.5*.8, pan=.1-.3, release=.4),
            dict(at=.25, duration=1, voice="flute", pitch="G#5", velocity=76, gain=.5, pan=.1),
            dict(at=.25, duration=1, voice="sine", pitch="A#3", gain=.5*.2, pan=.1),
        ]
        mix = mix_project(project([{**event, "part": "lead"}], parts={"lead": {"layers": layers}}))
        np.testing.assert_array_equal(mix, mix_project(project(by_hand)))
        # A score without parts is passed through untouched.
        plain = project(by_hand)
        self.assertIs(expand(plain)[0], plain)

    def test_limits_split_and_switch(self):
        self.assertEqual(voices([dict(part="bass_piano_split", pitch="B2", duration=1)]), ["finger_bass"])
        self.assertEqual(voices([dict(part="bass_piano_split", pitch="C3", duration=1)]), ["piano"])
        hit = dict(part="timpani_accent", pitch="D2", duration=1)
        self.assertEqual(voices([{**hit, "velocity": 99}]), ["timpani"])
        loud = expand(project([{**hit, "velocity": 100, "release": 1}]))[0]["events"]
        self.assertEqual([e["voice"] for e in loud], ["timpani", "drums"])
        self.assertEqual(loud[1], dict(duration=1, velocity=100, voice="drums", piece="kick", gain=1.3, pan=0))
        # A doubling drops out where its instrument cannot play; the rest of the part goes on.
        self.assertEqual(voices([dict(part="violins_woodwinds", pitch="C6", duration=1)]), ["strings", "oboe", "flute"])
        self.assertEqual(voices([dict(part="violins_woodwinds", pitch="D6", duration=1)]), ["strings", "oboe"])
        self.assertEqual(voices([dict(part="violins_woodwinds", pitch="D3", duration=1)]), ["strings", "flute"])
        self.assertEqual(voices([dict(part="violins_woodwinds", pitch="D2", duration=1)]), ["strings"])
        custom = {"keys": {"layers": [dict(voice="piano", velocity_limit=[1, 90]),
                                      dict(voice="marimba", velocity_limit=[60, 127], note_limit=["C4", "C6"])]}}
        for velocity, pitch, expected in ((50, "C5", ["piano"]), (80, "C5", ["piano", "marimba"]),
                                          (120, "C5", ["marimba"]), (80, "B3", ["piano"])):
            self.assertEqual(voices([dict(part="keys", pitch=pitch, velocity=velocity, duration=1)], parts=custom),
                             expected)
        # A custom part of the same name replaces a built-in one.
        self.assertEqual(voices([dict(part="flute_oboe", pitch="C5", duration=1)],
                                parts={"flute_oboe": {"layers": [dict(voice="harp")]}}), ["harp"])

    def test_errors_name_the_source_event(self):
        ok = dict(at=0, duration=1, voice="sine")
        cases = [
            ([ok, dict(part="flute_oboe", pitch="C2", duration=1)], {}, "events[1]: no layer of part flute_oboe"),
            ([ok, dict(part="missing", pitch="C4", duration=1)], {}, "events[1]: part must be one of"),
            ([dict(part="flute_oboe", voice="flute", pitch="C5", duration=1)], {}, "events[0]: use part or voice"),
            ([ok, ok, dict(part="violins_flute", pitch="C5", duration=9)], {}, "events[2]: duration"),
            ([ok], {"x": {"layers": [dict(voice="flute", octave=4)]}}, "parts.x: layers[0]: octave"),
            ([ok], {"x": {"layers": [dict(voice="flute", note_limit=["C5", "C4"])]}}, "parts.x: layers[0]: a limit"),
            ([ok], {"x": {"layers": []}}, "parts.x: layers must be"),
            ([ok], {"x": {"layers": [dict(voice="flute", cutoff=3)]}}, "parts.x: layers[0]: Expected object"),
        ]
        for events, parts, message in cases:
            with self.subTest(message=message):
                with self.assertRaises(ValueError) as caught:
                    mix_project(project(events, parts=parts) if parts else project(events))
                self.assertTrue(str(caught.exception).startswith(message), str(caught.exception))

    def test_built_in_names_and_categories(self):
        self.assertEqual({category for category, _ in PARTS.values()},
                         {"Strings", "Brass", "Woodwind", "Ensemble", "Keys", "Percussion"})


if __name__ == "__main__":
    unittest.main()
