"""Unified CLI for SynthDive (render, sfx, bgm, presets, analyze, samples, mcp, ui)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import SynthDiveEngine
from .music_theory import BGM_STYLES, compose_game_bgm
from .samples.catalog import SampleCatalog, ensure_wav
from .samples.freesound import FreesoundAdapter
from .samples.sampler_ops import build_granular_instrument, detect_transients
from .samples.splice import SpliceLocalIndexer
from .sfx_recipes import SFX_TYPES, build_sfx_project


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="synthdive",
        description="SynthDive — Rust DSP Sound Engine for AI Agents (Game SFX & BGM)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    # presets
    p_pres = sub.add_parser("presets", help="List built-in Serum/Omnisphere presets, wavetables, and SFX/BGM styles")
    p_pres.add_argument("--spec", help="Dump full JSON PatchSpec for a specific preset")

    # sfx
    p_sfx = sub.add_parser("sfx", help="Generate parametric Game SFX")
    p_sfx.add_argument("sfx_type", choices=SFX_TYPES)
    p_sfx.add_argument("-o", "--out", required=True, help="Output path (.wav/.ogg/.mp3)")
    p_sfx.add_argument("--variations", type=int, default=1, help="Number of variations to render")
    p_sfx.add_argument("--intensity", type=float, default=0.75)
    p_sfx.add_argument("--pitch", type=float, default=0.0, help="Pitch shift in semitones")
    p_sfx.add_argument("--duration-scale", type=float, default=1.0)
    p_sfx.add_argument("--sample-layer", help="Optional Splice/Freesound sample path to layer")

    # bgm
    p_bgm = sub.add_parser("bgm", help="Compose and render looping multi-track Game BGM")
    p_bgm.add_argument("style", choices=BGM_STYLES)
    p_bgm.add_argument("-o", "--out", required=True, help="Output path (.wav/.ogg/.mp3)")
    p_bgm.add_argument("--key", default="D")
    p_bgm.add_argument("--bpm", type=float, default=None)
    p_bgm.add_argument("--bars", type=int, default=8)
    p_bgm.add_argument("--seed", type=int, default=42)
    p_bgm.add_argument("--no-loop", action="store_true", help="Disable seamless loop tail-wrap")
    p_bgm.add_argument("--sample-drum", help="Optional Splice/Freesound drum loop path to layer")
    p_bgm.add_argument("--save-spec", help="Also save the generated ProjectSpec JSON to this path")

    # render
    p_ren = sub.add_parser("render", help="Render a custom ProjectSpec JSON file")
    p_ren.add_argument("spec_file", help="Path to project JSON file")
    p_ren.add_argument("-o", "--out", required=True, help="Output audio path")
    p_ren.add_argument("--format", choices=["wav", "ogg", "mp3", "flac"], default=None)

    # analyze
    p_ana = sub.add_parser("analyze", help="Analyze loudness, spectrum, stereo width, and loop clicks")
    p_ana.add_argument("audio_file", help="Path to audio file")

    # samples
    p_sam = sub.add_parser("samples", help="Splice local indexing, Freesound API, and slicing")
    sam_sub = p_sam.add_subparsers(dest="sam_cmd", required=True)

    s_idx = sam_sub.add_parser("index", help="Index local Splice or custom sample directory")
    s_idx.add_argument("--dir", help="Explicit folder path (auto-detects ~/Splice/sounds if omitted)")
    s_idx.add_argument("--source", default="splice")

    s_sea = sam_sub.add_parser("search", help="Search indexed local sample catalog")
    s_sea.add_argument("query", nargs="?", default="")
    s_sea.add_argument("--source", default=None)
    s_sea.add_argument("--instrument", default=None)
    s_sea.add_argument("--type", dest="sample_type", choices=["oneshot", "loop"], default=None)
    s_sea.add_argument("--key", default=None)
    s_sea.add_argument("--bpm-min", type=float, default=None)
    s_sea.add_argument("--bpm-max", type=float, default=None)
    s_sea.add_argument("--limit", type=int, default=20)

    s_fs = sam_sub.add_parser("freesound-search", help="Search Freesound API v2")
    s_fs.add_argument("query")
    s_fs.add_argument("--all-licenses", action="store_true")
    s_fs.add_argument("--max-duration", type=float, default=15.0)

    s_fg = sam_sub.add_parser("freesound-get", help="Download Freesound sample by ID and index it")
    s_fg.add_argument("sound_id", type=int)

    s_sl = sam_sub.add_parser("slice", help="Detect transient slices in a WAV/audio sample")
    s_sl.add_argument("audio_file")
    s_sl.add_argument("--sensitivity", type=float, default=0.5)

    s_gr = sam_sub.add_parser("granularize", help="Turn a sample into an Omnisphere-style granular synth & audition it")
    s_gr.add_argument("audio_file")
    s_gr.add_argument("-o", "--out", required=True, help="Output audition WAV path")

    # mcp
    sub.add_parser("mcp", help="Run the SynthDive MCP Server over stdio")

    # ui
    p_ui = sub.add_parser("ui", help="Launch the lightweight SynthDive Web Preview Studio UI")
    p_ui.add_argument("--host", default="127.0.0.1")
    p_ui.add_argument("--port", type=int, default=8765)

    args = parser.parse_args(argv)

    if args.cmd == "mcp":
        from .mcp_server import SynthDiveMcpServer
        SynthDiveMcpServer().run_stdio()
        return 0

    if args.cmd == "ui":
        from .web.server import run_web_server
        run_web_server(host=args.host, port=args.port)
        return 0

    engine = SynthDiveEngine()

    if args.cmd == "presets":
        if args.spec:
            print(json.dumps(engine.get_preset_spec(args.spec), indent=2))
        else:
            data = engine.list_presets()
            data["sfx_types"] = SFX_TYPES
            data["bgm_styles"] = BGM_STYLES
            print(json.dumps(data, indent=2))
        return 0

    if args.cmd == "sfx":
        out_p = Path(args.out)
        sample_layer = ensure_wav(args.sample_layer) if args.sample_layer else None
        results = []
        for v in range(max(1, args.variations)):
            target = out_p if args.variations == 1 else out_p.with_stem(f"{out_p.stem}_v{v + 1}")
            spec = build_sfx_project(
                sfx_type=args.sfx_type,
                variation=v,
                intensity=args.intensity,
                pitch_shift=args.pitch,
                duration_scale=args.duration_scale,
                sample_layer_path=sample_layer,
            )
            res = engine.render(spec, target)
            results.append({"output": res.output_path, "elapsed_ms": res.elapsed_ms, "analysis": res.analysis})
        print(json.dumps(results[0] if len(results) == 1 else results, indent=2))
        return 0

    if args.cmd == "bgm":
        sample_drum = ensure_wav(args.sample_drum) if args.sample_drum else None
        spec = compose_game_bgm(
            style=args.style,
            key=args.key,
            bpm=args.bpm,
            bars=args.bars,
            seed=args.seed,
            loop_seamless=not args.no_loop,
            sample_drum_path=sample_drum,
        )
        if args.save_spec:
            Path(args.save_spec).write_text(json.dumps(spec, indent=2))
        res = engine.render(spec, args.out)
        print(
            json.dumps(
                {
                    "style": args.style,
                    "bpm": spec["bpm"],
                    "output": res.output_path,
                    "elapsed_ms": res.elapsed_ms,
                    "analysis": res.analysis,
                },
                indent=2,
            )
        )
        return 0

    if args.cmd == "render":
        spec = json.loads(Path(args.spec_file).read_text())
        res = engine.render(spec, args.out, export_format=args.format)
        print(json.dumps({"output": res.output_path, "elapsed_ms": res.elapsed_ms, "analysis": res.analysis}, indent=2))
        return 0

    if args.cmd == "analyze":
        print(json.dumps(engine.analyze(args.audio_file), indent=2))
        return 0

    if args.cmd == "samples":
        catalog = SampleCatalog()
        if args.sam_cmd == "index":
            indexer = SpliceLocalIndexer()
            res = (
                indexer.index_directory(catalog, args.dir, source_label=args.source)
                if args.dir
                else indexer.auto_index(catalog)
            )
            print(json.dumps(res, indent=2))
            return 0
        if args.sam_cmd == "search":
            entries = catalog.search(
                query=args.query,
                source=args.source,
                instrument=args.instrument,
                sample_type=args.sample_type,
                musical_key=args.key,
                bpm_min=args.bpm_min,
                bpm_max=args.bpm_max,
                limit=args.limit,
            )
            print(json.dumps([e.to_dict() for e in entries], indent=2))
            return 0
        if args.sam_cmd == "freesound-search":
            fs = FreesoundAdapter()
            print(
                json.dumps(
                    fs.search(args.query, cc0_only=not args.all_licenses, max_duration=args.max_duration),
                    indent=2,
                )
            )
            return 0
        if args.sam_cmd == "freesound-get":
            fs = FreesoundAdapter()
            entry = fs.download_and_index(args.sound_id, catalog)
            print(json.dumps(entry.to_dict(), indent=2))
            return 0
        if args.sam_cmd == "slice":
            print(json.dumps(detect_transients(args.audio_file, sensitivity=args.sensitivity), indent=2))
            return 0
        if args.sam_cmd == "granularize":
            patch = build_granular_instrument(args.audio_file)
            res = engine.audition_patch(args.out, patch=patch)
            print(json.dumps({"output": res.output_path, "elapsed_ms": res.elapsed_ms, "analysis": res.analysis}, indent=2))
            return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
