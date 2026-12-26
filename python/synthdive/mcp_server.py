"""SynthDive MCP Server (Model Context Protocol JSON-RPC 2.0 over stdio).

Allows AI Agents (Antigravity, Claude, Cursor, custom agents) to design Serum/Omnisphere patches,
index & sample Splice/Freesound audio, compose looping game BGM, synthesize game SFX, and run
closed-loop audio analysis.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from .engine import SynthDiveEngine
from .music_theory import BGM_STYLES, compose_game_bgm
from .samples.catalog import SampleCatalog, ensure_wav
from .samples.freesound import FreesoundAdapter
from .samples.sampler_ops import build_chopped_track, build_granular_instrument, detect_transients
from .samples.splice import SpliceLocalIndexer
from .sfx_recipes import SFX_TYPES, build_sfx_project

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "synthdive", "version": "0.1.0"}


TOOLS: list[dict[str, Any]] = [
    {
        "name": "list_sound_assets",
        "description": "List all built-in Serum/Omnisphere presets, wavetables, granular soundsources, Game SFX archetypes, and Game BGM styles.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_preset_spec",
        "description": "Get the full editable JSON PatchSpec of a built-in preset (oscillators, warp, granular, filters, envelopes, LFOs, mod_matrix, FX rack).",
        "inputSchema": {
            "type": "object",
            "properties": {"preset_name": {"type": "string", "description": "Name of the preset (e.g. 'supersaw_lead', 'omnisphere_choir', 'reese_bass')"}},
            "required": ["preset_name"],
        },
    },
    {
        "name": "render_project",
        "description": "Render a full SynthDive ProjectSpec JSON (multi-track BGM or custom layered SFX) to WAV/OGG/MP3/FLAC and return loudness/spectral/stereo analysis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_spec": {"type": "object", "description": "Complete ProjectSpec JSON object"},
                "output_path": {"type": "string", "description": "Target output audio path (e.g. 'output/track.wav' or 'output/bgm.ogg')"},
                "export_format": {"type": "string", "enum": ["wav", "ogg", "mp3", "flac"], "description": "Optional format override"},
            },
            "required": ["project_spec", "output_path"],
        },
    },
    {
        "name": "generate_game_sfx",
        "description": "Synthesize parametric Game SFX (laser, explosion, impact, sword_slash, magic_cast, ui_confirm, ui_cancel, ui_hover, coin_pickup, powerup, footstep, hit_damage, portal_warp, ambient_drone) with optional variations and Splice/Freesound sample layering.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sfx_type": {"type": "string", "enum": SFX_TYPES},
                "output_path": {"type": "string", "description": "Output WAV/OGG file path"},
                "variation": {"type": "integer", "default": 0, "description": "Seed index for sound variations"},
                "intensity": {"type": "number", "default": 0.75, "description": "0.1 to 1.0 intensity/aggression"},
                "pitch_shift": {"type": "number", "default": 0.0, "description": "Pitch shift in semitones"},
                "duration_scale": {"type": "number", "default": 1.0, "description": "Duration multiplier (0.25 to 4.0)"},
                "sample_layer_path": {"type": "string", "description": "Optional local Splice/Freesound WAV path to layer into the SFX"},
            },
            "required": ["sfx_type", "output_path"],
        },
    },
    {
        "name": "compose_game_bgm",
        "description": "Compose and render a seamless-looping multi-track instrumental Game BGM (drums, sidechained bass, Omnisphere pad, arp, melody lead).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "style": {"type": "string", "enum": BGM_STYLES, "default": "cyberpunk_action"},
                "output_path": {"type": "string", "description": "Output WAV/OGG file path"},
                "key": {"type": "string", "default": "D", "description": "Musical root key (e.g. C, D, F#, Bb)"},
                "bpm": {"type": "number", "description": "Optional BPM override"},
                "bars": {"type": "integer", "default": 8, "description": "Number of 4/4 bars"},
                "seed": {"type": "integer", "default": 42},
                "loop_seamless": {"type": "boolean", "default": True, "description": "Wrap reverb/delay tails for seamless game looping"},
                "sample_drum_path": {"type": "string", "description": "Optional Splice/Freesound loop WAV path to blend as a percussion layer"},
            },
            "required": ["output_path"],
        },
    },
    {
        "name": "audition_patch",
        "description": "Render a quick preview of a preset or custom Serum/Omnisphere PatchSpec JSON.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_path": {"type": "string"},
                "preset": {"type": "string", "description": "Built-in preset name (omit if passing custom patch)"},
                "patch": {"type": "object", "description": "Custom PatchSpec JSON"},
                "notes": {"type": "array", "items": {"type": "object"}, "description": "Optional NoteEvent list"},
                "bpm": {"type": "number", "default": 120.0},
            },
            "required": ["output_path"],
        },
    },
    {
        "name": "analyze_audio",
        "description": "Analyze any audio file (WAV/OGG/MP3) for LUFS, peak/RMS, 7-band frequency balance, spectral centroid, stereo correlation/width, loop click risk, and diagnostics.",
        "inputSchema": {
            "type": "object",
            "properties": {"audio_path": {"type": "string"}},
            "required": ["audio_path"],
        },
    },
    {
        "name": "index_splice_library",
        "description": "Index local Splice synced sample folder (and Splice sounds.db metadata if present) or any local sample pack directory into the searchable catalog.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "description": "Optional explicit directory path (auto-detects ~/Splice/sounds if omitted)"},
                "source_label": {"type": "string", "default": "splice"},
            },
        },
    },
    {
        "name": "search_local_samples",
        "description": "Search the indexed local Splice/Freesound sample catalog by query, instrument, BPM range, musical key, and loop/oneshot type.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "default": ""},
                "source": {"type": "string", "description": "splice, freesound, or local"},
                "instrument": {"type": "string", "description": "kick, snare, hihat, drums, bass, synth, pad, vocal, fx, keys, strings"},
                "sample_type": {"type": "string", "enum": ["oneshot", "loop"]},
                "musical_key": {"type": "string"},
                "bpm_min": {"type": "number"},
                "bpm_max": {"type": "number"},
                "limit": {"type": "integer", "default": 20},
            },
        },
    },
    {
        "name": "search_freesound",
        "description": "Search Freesound API v2 for game SFX, instruments, or loops (requires FREESOUND_API_KEY).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "cc0_only": {"type": "boolean", "default": True},
                "max_duration": {"type": "number", "default": 15.0},
                "page_size": {"type": "integer", "default": 10},
            },
            "required": ["query"],
        },
    },
    {
        "name": "download_freesound_sample",
        "description": "Download a Freesound sample by ID, convert to 44.1kHz WAV, and add it to the local catalog for immediate sampling/granular use.",
        "inputSchema": {
            "type": "object",
            "properties": {"sound_id": {"type": "integer"}},
            "required": ["sound_id"],
        },
    },
    {
        "name": "sample_to_instrument",
        "description": "Turn a Splice/Freesound sample into either an Omnisphere-style playable granular synth PatchSpec OR a transient-sliced chopped TrackSpec, optionally rendering an audition.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "sample_path": {"type": "string", "description": "Path to local sample file"},
                "mode": {"type": "string", "enum": ["granular", "chop"], "default": "granular"},
                "output_audition_path": {"type": "string", "description": "Optional WAV path to render an immediate audition"},
                "root_note": {"type": "number", "default": 60.0},
                "grain_size_ms": {"type": "number", "default": 95.0},
                "density": {"type": "number", "default": 18.0},
                "shimmer": {"type": "number", "default": 0.35},
                "pattern": {"type": "array", "items": {"type": "integer"}, "description": "Slice index sequence for 'chop' mode"},
            },
            "required": ["sample_path"],
        },
    },
]


class SynthDiveMcpServer:
    def __init__(self) -> None:
        self.engine = SynthDiveEngine()
        self.catalog = SampleCatalog()
        self.splice = SpliceLocalIndexer()
        self.freesound = FreesoundAdapter()

    def call_tool(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "list_sound_assets":
            assets = self.engine.list_presets()
            assets["sfx_types"] = SFX_TYPES
            assets["bgm_styles"] = BGM_STYLES
            assets["sample_catalog_stats"] = self.catalog.stats()
            assets["freesound_configured"] = self.freesound.is_configured()
            return assets

        if name == "get_preset_spec":
            return self.engine.get_preset_spec(args["preset_name"])

        if name == "render_project":
            res = self.engine.render(
                args["project_spec"],
                args["output_path"],
                export_format=args.get("export_format"),
            )
            return {
                "output_path": res.output_path,
                "elapsed_ms": res.elapsed_ms,
                "analysis": res.analysis,
            }

        if name == "generate_game_sfx":
            sample_layer = args.get("sample_layer_path")
            if sample_layer:
                sample_layer = ensure_wav(sample_layer)
            spec = build_sfx_project(
                sfx_type=args["sfx_type"],
                variation=int(args.get("variation", 0)),
                intensity=float(args.get("intensity", 0.75)),
                pitch_shift=float(args.get("pitch_shift", 0.0)),
                duration_scale=float(args.get("duration_scale", 1.0)),
                sample_layer_path=sample_layer,
            )
            res = self.engine.render(spec, args["output_path"])
            return {
                "sfx_type": args["sfx_type"],
                "output_path": res.output_path,
                "elapsed_ms": res.elapsed_ms,
                "analysis": res.analysis,
            }

        if name == "compose_game_bgm":
            sample_drum = args.get("sample_drum_path")
            if sample_drum:
                sample_drum = ensure_wav(sample_drum)
            spec = compose_game_bgm(
                style=args.get("style", "cyberpunk_action"),
                key=args.get("key", "D"),
                bpm=args.get("bpm"),
                bars=int(args.get("bars", 8)),
                seed=int(args.get("seed", 42)),
                loop_seamless=bool(args.get("loop_seamless", True)),
                sample_drum_path=sample_drum,
            )
            res = self.engine.render(spec, args["output_path"])
            return {
                "style": args.get("style", "cyberpunk_action"),
                "bpm": spec["bpm"],
                "output_path": res.output_path,
                "elapsed_ms": res.elapsed_ms,
                "analysis": res.analysis,
            }

        if name == "audition_patch":
            res = self.engine.audition_patch(
                output_path=args["output_path"],
                preset=args.get("preset"),
                patch=args.get("patch"),
                notes=args.get("notes"),
                bpm=float(args.get("bpm", 120.0)),
            )
            return {
                "output_path": res.output_path,
                "elapsed_ms": res.elapsed_ms,
                "analysis": res.analysis,
            }

        if name == "analyze_audio":
            return self.engine.analyze(args["audio_path"])

        if name == "index_splice_library":
            directory = args.get("directory")
            if directory:
                return self.splice.index_directory(
                    self.catalog, directory, source_label=args.get("source_label", "splice")
                )
            return self.splice.auto_index(self.catalog)

        if name == "search_local_samples":
            entries = self.catalog.search(
                query=args.get("query", ""),
                source=args.get("source"),
                instrument=args.get("instrument"),
                sample_type=args.get("sample_type"),
                musical_key=args.get("musical_key"),
                bpm_min=args.get("bpm_min"),
                bpm_max=args.get("bpm_max"),
                limit=int(args.get("limit", 20)),
            )
            return {"count": len(entries), "samples": [e.to_dict() for e in entries]}

        if name == "search_freesound":
            results = self.freesound.search(
                query=args["query"],
                cc0_only=bool(args.get("cc0_only", True)),
                max_duration=float(args.get("max_duration", 15.0)),
                page_size=int(args.get("page_size", 10)),
            )
            return {"count": len(results), "results": results}

        if name == "download_freesound_sample":
            entry = self.freesound.download_and_index(int(args["sound_id"]), self.catalog)
            return entry.to_dict()

        if name == "sample_to_instrument":
            mode = args.get("mode", "granular")
            sample_p = ensure_wav(args["sample_path"])
            out_path = args.get("output_audition_path")
            if mode == "chop":
                slices = detect_transients(sample_p)
                track = build_chopped_track(
                    sample_p,
                    pattern=args.get("pattern"),
                )
                result: dict[str, Any] = {"mode": "chop", "slices": slices, "track_spec": track}
                if out_path:
                    proj = {"bpm": 120.0, "duration_beats": 4.0, "tail_sec": 0.4, "tracks": [track]}
                    r = self.engine.render(proj, out_path)
                    result["audition"] = {"output_path": r.output_path, "analysis": r.analysis}
                return result
            else:
                patch = build_granular_instrument(
                    sample_p,
                    name=Path(sample_p).stem,
                    root_note=float(args.get("root_note", 60.0)),
                    grain_size_ms=float(args.get("grain_size_ms", 95.0)),
                    density=float(args.get("density", 18.0)),
                    shimmer=float(args.get("shimmer", 0.35)),
                )
                result = {"mode": "granular", "patch_spec": patch}
                if out_path:
                    r = self.engine.audition_patch(out_path, patch=patch)
                    result["audition"] = {"output_path": r.output_path, "analysis": r.analysis}
                return result

        raise ValueError(f"Unknown tool: {name}")

    def handle_request(self, req: dict[str, Any]) -> dict[str, Any] | None:
        method = req.get("method", "")
        req_id = req.get("id")
        params = req.get("params") or {}

        # Notifications have no id and expect no response
        if req_id is None and method.startswith("notifications/"):
            return None

        try:
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": {"tools": {}},
                        "serverInfo": SERVER_INFO,
                    },
                }
            if method == "ping":
                return {"jsonrpc": "2.0", "id": req_id, "result": {}}
            if method == "tools/list":
                return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
            if method == "tools/call":
                t_name = params.get("name", "")
                t_args = params.get("arguments") or {}
                out = self.call_tool(t_name, t_args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(out, indent=2)}],
                        "isError": False,
                    },
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        except Exception as exc:
            if method == "tools/call":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                        "isError": True,
                    },
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32000, "message": str(exc)},
            }

    def run_stdio(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
            except json.JSONDecodeError as e:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {e}"},
                }
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue
            resp = self.handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def main() -> None:
    server = SynthDiveMcpServer()
    server.run_stdio()


if __name__ == "__main__":
    main()
