from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest import mock

from synthdive import recordings


class RecordingTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.bundled, self.source, self.store = (self.root/name for name in ("bundled", "source", "store"))
        for path in (self.bundled, self.source):
            path.mkdir()
        self.data = {"piano": b"piano recordings", "harp": b"harp"}
        for name, data in self.data.items():
            (self.source/f"{name}.npz").write_bytes(data)
        spec = dict(release="test", url=(self.source/"{name}.npz").as_uri().replace("%7B", "{").replace("%7D", "}"),
                    banks={name: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                           for name, data in self.data.items()})
        (self.bundled/"manifest.json").write_text(json.dumps(spec), encoding="utf8")
        env = {k: v for k, v in os.environ.items() if not k.startswith("SYNTHDIVE_")}
        for patch in (mock.patch.object(recordings, "BUNDLED", self.bundled),
                      mock.patch.object(recordings, "FETCH", False),
                      mock.patch.dict(os.environ, env | {"SYNTHDIVE_BANKS": str(self.store)}, clear=True)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_a_bank_in_the_package_folder_is_used_first(self):
        (self.bundled/"piano.npz").write_bytes(b"from the checkout")
        self.assertEqual(recordings.bank("piano"), self.bundled/"piano.npz")
        self.assertEqual(recordings.status()["missing"], ["harp"])

    def test_a_missing_bank_names_the_command_that_installs_it(self):
        with self.assertRaises(recordings.MissingBank) as raised:
            recordings.bank("piano")
        self.assertIsInstance(raised.exception, OSError)
        self.assertIn("synthdive banks install piano", str(raised.exception))
        self.assertFalse(self.store.exists())

    def test_install_downloads_checks_and_skips_what_is_there(self):
        self.assertEqual(recordings.install(["piano"])["downloaded"], ["piano"])
        self.assertEqual(recordings.bank("piano").read_bytes(), self.data["piano"])
        result = recordings.install(everything=True)
        self.assertEqual((result["downloaded"], result["already_installed"]), (["harp"], 1))
        self.assertEqual(recordings.status()["missing"], [])

    def test_fetch_downloads_on_first_use(self):
        with mock.patch.object(recordings, "FETCH", True):
            self.assertEqual(recordings.bank("harp"), self.store/"harp.npz")

    def test_threads_that_need_the_same_bank_download_it_once(self):
        gate = threading.Barrier(4)
        def need(_):
            gate.wait()
            return recordings.bank("harp").read_bytes()
        with (mock.patch.object(recordings, "FETCH", True),
              mock.patch.object(recordings, "download", wraps=recordings.download) as download,
              ThreadPoolExecutor(4) as pool):
            self.assertEqual(set(pool.map(need, range(4))), {self.data["harp"]})
        self.assertEqual(download.call_count, 1)

    def test_a_download_with_the_wrong_checksum_is_not_kept(self):
        (self.source/"harp.npz").write_bytes(b"something else")
        with self.assertRaisesRegex(OSError, "checksum"):
            recordings.install(["harp"])
        self.assertEqual(list(self.store.iterdir()), [])

    def test_a_downloaded_file_of_another_size_counts_as_missing(self):
        recordings.install(["piano"])
        (self.store/"piano.npz").write_bytes(b"old")
        with self.assertRaisesRegex(recordings.MissingBank, "out of date"):
            recordings.bank("piano")

    def test_unknown_names_and_an_empty_request_are_refused(self):
        with self.assertRaisesRegex(ValueError, "unknown bank: organ"):
            recordings.install(["organ"])
        with self.assertRaisesRegex(ValueError, "--all"):
            recordings.install()


class ManifestTests(unittest.TestCase):
    def test_the_manifest_lists_every_bank_in_the_checkout_with_its_size(self):
        files = {path.stem: path.stat().st_size for path in recordings.BUNDLED.glob("*.npz")}
        if not files:
            self.skipTest("this install has no bundled recordings")
        listed = {name: bank["bytes"] for name, bank in recordings.catalog()["banks"].items()}
        self.assertEqual(listed, files, "run python3 -m tools.build_bank_manifest")


if __name__ == "__main__":
    unittest.main()
