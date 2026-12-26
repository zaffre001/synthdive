"""End-to-end integration tests for SynthDive (Rust DSP, SDK, Splice/Sampler, MCP, Web API)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from synthdive import (  # noqa: E402
    Note,
    PatchBuilder,
    Project,
    SynthDiveEngine,
    Track,
    build_sfx_project,
    compose_game_bgm,
)
from synthdive.mcp_server import SynthDiveMcpServer  # noqa: E402
from synthdive.samples import (  # noqa: E402
    SampleCatalog,
    SpliceLocalIndexer,
    build_chopped_track,
    build_granular_instrument,
    detect_transients,
    parse_sample_filename,
)
from synthdive.web.server import SynthDiveWebApp  # noqa: E402


class TestSynthDiveEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = SynthDiveEngine()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.tmp_path = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_01_presets_and_custom_serum_omnisphere_patch(self) -> None:
        assets = self.engine.list_presets()
        self.assertGreaterEqual(len(assets["presets"]), 20)
        self.assertIn("reese_growl", assets["wavetables"])
        self.assertIn("choir_pad", assets["soundsources"])

        # Build a hybrid Serum Wavetable + Omnisphere Granular + Shimmer Reverb patch
        patch = (
            PatchBuilder("HybridBossPad", "pad")
            .osc_a(wavetable="vocal_formant", wt_pos=0.4, warp_mode="bend_pm", warp_amount=0.3, unison_voices=5, unison_detune=0.2)
            .osc_b(wavetable="digital_fm", wt_pos=0.6, octave=1, level=0.35)
            .granular(soundsource="glass_harp", mode="granular", grain_size_ms=100.0, density=16.0, reverse_prob=0.25, level=0.7)
            .filter(filter_type="ladder", cutoff_hz=2200.0, resonance=0.3, drive=0.25)
            .lfo_1(shape="sine", rate_hz=0.4)
            .mod("lfo1", "osc_a_wt_pos", 0.35)
            .mod("lfo1", "granular_pos", 0.25)
            .add_fx("hyper_dimension", mix=0.4, detune=0.3, size=0.5)
            .add_fx("reverb", size=0.88, damping=0.35, mix=0.4, shimmer=0.35)
            .build()
        )
        out_wav = self.tmp_path / "hybrid_patch.wav"
        res = self.engine.audition_patch(out_wav, patch=patch)
        self.assertTrue(out_wav.is_file())
        self.assertFalse(res.analysis["is_silent"])
        self.assertGreater(res.analysis["stereo_width"], 0.1)

    def test_02_game_sfx_and_ogg_export(self) -> None:
        for sfx_type in ("laser", "explosion", "sword_slash", "magic_cast", "ui_confirm", "portal_warp"):
            out = self.tmp_path / f"sfx_{sfx_type}.wav"
            spec = build_sfx_project(sfx_type, variation=1, intensity=0.85)
            res = self.engine.render(spec, out)
            self.assertTrue(out.is_file())
            self.assertFalse(res.analysis["is_silent"], f"SFX {sfx_type} was silent")
            self.assertLessEqual(res.analysis["peak_dbfs"], -0.5)

        # Also test game-ready OGG export via ffmpeg
        ogg_out = self.tmp_path / "sfx_laser.ogg"
        res_ogg = self.engine.render(build_sfx_project("laser"), ogg_out, export_format="ogg")
        self.assertTrue(Path(res_ogg.output_path).is_file())
        self.assertGreater(Path(res_ogg.output_path).stat().st_size, 1000)

    def test_03_seamless_loop_game_bgm(self) -> None:
        out_bgm = self.tmp_path / "cyberpunk_loop.wav"
        spec = compose_game_bgm(style="cyberpunk_action", key="D", bpm=128.0, bars=4, loop_seamless=True)
        res = self.engine.render(spec, out_bgm)
        self.assertTrue(out_bgm.is_file())
        self.assertFalse(res.analysis["is_silent"])
        # 4 bars = 16 beats at 128 BPM = 7.5 seconds exact!
        self.assertAlmostEqual(res.analysis["duration_sec"], 7.5, places=2)
        self.assertAlmostEqual(res.analysis["integrated_lufs"], -14.0, delta=2.0)

    def test_04_splice_indexing_slicing_and_granular_sampling(self) -> None:
        # Build a realistic mock local Splice directory containing real synthesized WAVs
        splice_pack = self.tmp_path / "Splice" / "sounds" / "packs" / "CyberGamePack"
        splice_pack.mkdir(parents=True, exist_ok=True)

        drum_wav = splice_pack / "CYB_128bpm_Dm_Drum_Break_Loop_01.wav"
        kick_wav = splice_pack / "CYB_Kick_Punch_D_oneshot.wav"
        pad_wav = splice_pack / "CYB_120bpm_Am_Vocal_Choir_Pad_Loop.wav"

        # Render 3 realistic audio fixtures into the mock Splice folder
        drum_proj = Project(
            bpm=128.0,
            duration_beats=4.0,
            tail_sec=0.0,
            tracks=[
                Track(name="k", preset="punchy_kick", notes=[Note(0.0, 0.3, 36), Note(1.0, 0.3, 36), Note(2.0, 0.3, 36), Note(3.0, 0.3, 36)]),
                Track(name="s", preset="cyber_snare", notes=[Note(1.0, 0.25, 50), Note(3.0, 0.25, 50)]),
            ],
        ).to_dict()
        self.engine.render(drum_proj, drum_wav)
        self.engine.render(build_sfx_project("impact"), kick_wav)
        self.engine.audition_patch(pad_wav, preset="omnisphere_choir")

        # Verify filename parser
        parsed = parse_sample_filename(drum_wav)
        self.assertEqual(parsed["bpm"], 128.0)
        self.assertEqual(parsed["musical_key"], "Dm")
        self.assertEqual(parsed["sample_type"], "loop")

        # Index into SQLite catalog and search
        catalog = SampleCatalog(self.tmp_path / "test_catalog.db")
        indexer = SpliceLocalIndexer()
        idx_res = indexer.index_directory(catalog, self.tmp_path / "Splice", source_label="splice")
        self.assertEqual(idx_res["indexed"], 3)

        found_loops = catalog.search(source="splice", sample_type="loop", bpm_min=120, bpm_max=135)
        self.assertEqual(len(found_loops), 2)
        found_kicks = catalog.search(instrument="kick")
        self.assertEqual(len(found_kicks), 1)

        # Transient detection & chopped track render!
        slices = detect_transients(drum_wav, sensitivity=0.6)
        self.assertGreaterEqual(len(slices), 3)
        chop_track = build_chopped_track(drum_wav, pattern=[0, 2, 1, 3, 0, 1, 2, 0])
        chop_out = self.tmp_path / "chopped_splice.wav"
        chop_res = self.engine.render(
            {"bpm": 128.0, "duration_beats": 4.0, "tail_sec": 0.2, "tracks": [chop_track]},
            chop_out,
        )
        self.assertFalse(chop_res.analysis["is_silent"])

        # Turn Splice pad WAV into an Omnisphere-style playable granular synth!
        gran_patch = build_granular_instrument(pad_wav, name="SpliceGranularPad", shimmer=0.4)
        gran_out = self.tmp_path / "granular_splice.wav"
        gran_res = self.engine.audition_patch(gran_out, patch=gran_patch)
        self.assertFalse(gran_res.analysis["is_silent"])

    def test_05_mcp_server_jsonrpc(self) -> None:
        server = SynthDiveMcpServer()
        init = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertIsNotNone(init)
        assert init is not None
        self.assertEqual(init["result"]["serverInfo"]["name"], "synthdive")

        tools = server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert tools is not None
        tool_names = [t["name"] for t in tools["result"]["tools"]]
        self.assertIn("generate_game_sfx", tool_names)
        self.assertIn("compose_game_bgm", tool_names)
        self.assertIn("index_splice_library", tool_names)
        self.assertIn("search_freesound", tool_names)

        sfx_out = str(self.tmp_path / "mcp_coin.wav")
        call = server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "generate_game_sfx",
                    "arguments": {"sfx_type": "coin_pickup", "output_path": sfx_out},
                },
            }
        )
        assert call is not None
        self.assertFalse(call["result"]["isError"])
        payload = json.loads(call["result"]["content"][0]["text"])
        self.assertFalse(payload["analysis"]["is_silent"])

    def test_06_web_preview_ui_endpoints(self) -> None:
        catalog = SampleCatalog(self.tmp_path / "web_catalog.db")
        preview_dir = self.tmp_path / "web_previews"
        app = SynthDiveWebApp(self.engine, catalog, preview_dir)

        status, _, html = app.handle_get("/")
        self.assertEqual(status, 200)
        self.assertIn(b"SynthDive Studio", html)

        status, _, raw_assets = app.handle_get("/api/assets")
        self.assertEqual(status, 200)
        assets = json.loads(raw_assets.decode("utf-8"))
        self.assertIn("laser", assets["sfx_types"])

        status, _, raw_sfx = app.handle_post("/api/render/sfx", {"sfx_type": "ui_confirm"})
        self.assertEqual(status, 200)
        body = json.loads(raw_sfx.decode("utf-8"))
        self.assertTrue(body["audio_url"].startswith("/audio/"))
        self.assertFalse(body["analysis"]["is_silent"])

        status, ctype, wav_bytes = app.handle_get(body["audio_url"])
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "audio/wav")
        self.assertTrue(wav_bytes.startswith(b"RIFF"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
