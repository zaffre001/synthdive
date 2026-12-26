"""Freesound API v2 Adapter (search, filter CC0/licensed game SFX & loops, download & auto-index)."""

from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from .catalog import SampleCatalog, SampleEntry, default_cache_dir, ensure_wav, probe_wav_info
from .splice import parse_sample_filename

FREESOUND_BASE = "https://freesound.org/apiv2"


class FreesoundAdapter:
    """External sample search & download adapter backed by Freesound API v2."""

    def __init__(self, api_key: str | None = None, cache_dir: Path | None = None):
        self.api_key = api_key or os.environ.get("FREESOUND_API_KEY", "").strip()
        self.cache_dir = (cache_dir or default_cache_dir()) / "freesound"
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _get_json(self, endpoint: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError(
                "FREESOUND_API_KEY is not set. Get a free API token at https://freesound.org/apiv2/apply/ "
                "and export FREESOUND_API_KEY=<your_token>."
            )
        q = dict(params)
        q["token"] = self.api_key
        url = f"{FREESOUND_BASE}{endpoint}?{urllib.parse.urlencode(q)}"
        req = urllib.request.Request(url, headers={"User-Agent": "SynthDive/0.1"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def search(
        self,
        query: str,
        cc0_only: bool = True,
        max_duration: float = 15.0,
        min_duration: float = 0.05,
        page_size: int = 12,
    ) -> list[dict[str, Any]]:
        """Search Freesound for game SFX, instruments, or loops."""
        filters = [f"duration:[{min_duration} TO {max_duration}]"]
        if cc0_only:
            filters.append('license:"Creative Commons 0"')
        data = self._get_json(
            "/search/text/",
            {
                "query": query,
                "filter": " ".join(filters),
                "fields": "id,name,tags,duration,license,username,previews,avg_rating,num_downloads",
                "page_size": max(1, min(page_size, 30)),
                "sort": "rating_desc",
            },
        )
        results = []
        for item in data.get("results", []):
            previews = item.get("previews") or {}
            results.append(
                {
                    "id": item["id"],
                    "name": item["name"],
                    "duration_sec": round(float(item.get("duration", 0.0)), 3),
                    "tags": item.get("tags", []),
                    "license": item.get("license", ""),
                    "username": item.get("username", ""),
                    "rating": item.get("avg_rating", 0.0),
                    "preview_hq_mp3": previews.get("preview-hq-mp3"),
                    "preview_hq_ogg": previews.get("preview-hq-ogg"),
                }
            )
        return results

    def download_and_index(
        self,
        sound_id: int,
        catalog: SampleCatalog | None = None,
    ) -> SampleEntry:
        """Download a Freesound asset's HQ preview, convert to 44.1kHz WAV, and register in SampleCatalog."""
        info = self._get_json(
            f"/sounds/{sound_id}/",
            {"fields": "id,name,tags,duration,license,username,previews"},
        )
        previews = info.get("previews") or {}
        url = previews.get("preview-hq-mp3") or previews.get("preview-hq-ogg")
        if not url:
            raise RuntimeError(f"No preview URL available for Freesound ID {sound_id}")

        ext = ".mp3" if url.endswith(".mp3") else ".ogg"
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in info["name"])[:60]
        raw_path = self.cache_dir / f"fs_{sound_id}_{safe_name}{ext}"
        if not raw_path.is_file():
            req = urllib.request.Request(url, headers={"User-Agent": "SynthDive/0.1"})
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw_path.write_bytes(resp.read())

        wav_path = Path(ensure_wav(raw_path))
        parsed = parse_sample_filename(wav_path)
        dur, sr = probe_wav_info(wav_path)

        entry = SampleEntry(
            id=f"freesound_{sound_id}",
            source="freesound",
            name=info["name"],
            local_path=str(wav_path),
            pack=f"freesound/{info.get('username', 'community')}",
            instrument=parsed["instrument"],
            sample_type="loop" if "loop" in [t.lower() for t in info.get("tags", [])] else parsed["sample_type"],
            bpm=parsed["bpm"],
            musical_key=parsed["musical_key"],
            duration_sec=dur or info.get("duration"),
            sample_rate=sr or 44100,
            tags=list(info.get("tags", []))[:16],
            license=info.get("license", ""),
            remote_id=str(sound_id),
            metadata={"freesound_id": sound_id, "username": info.get("username", "")},
        )
        if catalog is not None:
            catalog.upsert(entry)
        return entry
