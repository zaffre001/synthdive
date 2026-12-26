"""Lightweight HTTP server for the SynthDive Web Preview Studio UI."""

from __future__ import annotations

import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from ..engine import SynthDiveEngine
from ..music_theory import BGM_STYLES, compose_game_bgm
from ..samples.catalog import SampleCatalog, default_cache_dir
from ..samples.freesound import FreesoundAdapter
from ..samples.splice import SpliceLocalIndexer
from ..sfx_recipes import SFX_TYPES, build_sfx_project

HTML_PATH = Path(__file__).parent / "index.html"


class SynthDiveWebApp:
    """Transport-agnostic request router for SynthDive Studio UI (usable via HTTP or direct tests)."""

    def __init__(self, engine: SynthDiveEngine, catalog: SampleCatalog, preview_dir: Path):
        self.engine = engine
        self.catalog = catalog
        self.preview_dir = preview_dir
        self.preview_dir.mkdir(parents=True, exist_ok=True)
        self.splice = SpliceLocalIndexer()
        self.freesound = FreesoundAdapter()

    def handle_get(self, raw_path: str) -> tuple[int, str, bytes]:
        parsed = urlparse(raw_path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            return 200, "text/html; charset=utf-8", HTML_PATH.read_bytes()

        if path == "/api/assets":
            data = self.engine.list_presets()
            data["sfx_types"] = SFX_TYPES
            data["bgm_styles"] = BGM_STYLES
            data["catalog_stats"] = self.catalog.stats()
            data["freesound_configured"] = self.freesound.is_configured()
            return 200, "application/json; charset=utf-8", json.dumps(data).encode("utf-8")

        if path == "/api/preset-spec":
            qs = parse_qs(parsed.query)
            name = qs.get("name", [""])[0]
            try:
                spec = self.engine.get_preset_spec(name)
                return 200, "application/json; charset=utf-8", json.dumps(spec).encode("utf-8")
            except Exception as e:
                return 400, "application/json; charset=utf-8", json.dumps({"error": str(e)}).encode("utf-8")

        if path == "/api/samples":
            qs = parse_qs(parsed.query)
            q = qs.get("q", [""])[0]
            source = qs.get("source", [None])[0] or None
            entries = self.catalog.search(query=q, source=source, limit=50)
            payload = {"samples": [e.to_dict() for e in entries], "stats": self.catalog.stats()}
            return 200, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

        if path.startswith("/audio/"):
            fname = Path(path[len("/audio/") :]).name
            fpath = self.preview_dir / fname
            if fpath.is_file():
                return 200, "audio/wav", fpath.read_bytes()
            return 404, "text/plain; charset=utf-8", b"Not Found"

        return 404, "text/plain; charset=utf-8", b"Not Found"

    def handle_post(self, raw_path: str, body: dict[str, Any]) -> tuple[int, str, bytes]:
        path = urlparse(raw_path).path
        ts = int(time.time() * 1000)
        try:
            if path == "/api/render/sfx":
                out = self.preview_dir / f"sfx_{body.get('sfx_type', 'fx')}_{ts}.wav"
                spec = build_sfx_project(
                    sfx_type=body.get("sfx_type", "laser"),
                    variation=int(body.get("variation", 0)),
                    intensity=float(body.get("intensity", 0.75)),
                    pitch_shift=float(body.get("pitch_shift", 0.0)),
                    duration_scale=float(body.get("duration_scale", 1.0)),
                )
                res = self.engine.render(spec, out)
                payload = {
                    "audio_url": f"/audio/{out.name}",
                    "elapsed_ms": res.elapsed_ms,
                    "analysis": res.analysis,
                    "spec": spec,
                }
                return 200, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

            if path == "/api/render/bgm":
                out = self.preview_dir / f"bgm_{body.get('style', 'cyber')}_{ts}.wav"
                spec = compose_game_bgm(
                    style=body.get("style", "cyberpunk_action"),
                    key=body.get("key", "D"),
                    bpm=float(body["bpm"]) if body.get("bpm") else None,
                    bars=int(body.get("bars", 4)),
                    seed=int(body.get("seed", 42)),
                    loop_seamless=bool(body.get("loop_seamless", True)),
                )
                res = self.engine.render(spec, out)
                payload = {
                    "audio_url": f"/audio/{out.name}",
                    "elapsed_ms": res.elapsed_ms,
                    "analysis": res.analysis,
                    "spec": spec,
                }
                return 200, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

            if path == "/api/render/preset":
                out = self.preview_dir / f"preset_{ts}.wav"
                res = self.engine.audition_patch(
                    out,
                    preset=body.get("preset"),
                    patch=body.get("patch"),
                )
                payload = {
                    "audio_url": f"/audio/{out.name}",
                    "elapsed_ms": res.elapsed_ms,
                    "analysis": res.analysis,
                }
                return 200, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

            if path == "/api/render/project":
                out = self.preview_dir / f"custom_{ts}.wav"
                res = self.engine.render(body["spec"], out)
                payload = {
                    "audio_url": f"/audio/{out.name}",
                    "elapsed_ms": res.elapsed_ms,
                    "analysis": res.analysis,
                }
                return 200, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8")

            if path == "/api/samples/index":
                d = body.get("directory")
                res = self.splice.index_directory(self.catalog, d) if d else self.splice.auto_index(self.catalog)
                return 200, "application/json; charset=utf-8", json.dumps(res).encode("utf-8")

            return 404, "application/json; charset=utf-8", json.dumps({"error": "Unknown endpoint"}).encode("utf-8")
        except Exception as exc:
            return 400, "application/json; charset=utf-8", json.dumps({"error": str(exc)}).encode("utf-8")


def create_handler(engine: SynthDiveEngine, catalog: SampleCatalog, preview_dir: Path):
    app = SynthDiveWebApp(engine, catalog, preview_dir)

    class SynthDiveHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _write(self, status: int, content_type: str, data: bytes) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:
            status, ctype, data = app.handle_get(self.path)
            self._write(status, ctype, data)

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            body = json.loads(raw.decode("utf-8"))
            status, ctype, data = app.handle_post(self.path, body)
            self._write(status, ctype, data)

    return SynthDiveHandler


def run_web_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    engine = SynthDiveEngine()
    catalog = SampleCatalog()
    preview_dir = default_cache_dir() / "web_previews"
    handler = create_handler(engine, catalog, preview_dir)
    server = ThreadingHTTPServer((host, port), handler)
    print(f"SynthDive Studio UI listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
