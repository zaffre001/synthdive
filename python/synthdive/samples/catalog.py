"""Unified SQLite Sample Catalog for Splice, Freesound, and local audio packs."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import time
import wave
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


def default_cache_dir() -> Path:
    env = os.environ.get("SYNTHDIVE_CACHE_DIR")
    if env:
        p = Path(env).expanduser()
    else:
        p = Path.cwd() / ".synthdive_cache"
    p.mkdir(parents=True, exist_ok=True)
    return p


def ensure_wav(audio_path: str | Path, cache_dir: Path | None = None) -> str:
    """Ensure an audio file is a 44.1kHz WAV playable directly by the Rust DSP core."""
    src = Path(audio_path).expanduser().resolve()
    if not src.is_file():
        raise FileNotFoundError(f"Sample file not found: {src}")
    if src.suffix.lower() == ".wav":
        return str(src)

    cdir = (cache_dir or default_cache_dir()) / "wav_cache"
    cdir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha1(f"{src}:{src.stat().st_mtime_ns}".encode()).hexdigest()[:16]
    dst = cdir / f"{src.stem}_{digest}.wav"
    if dst.is_file():
        return str(dst)

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError(f"ffmpeg is required to decode non-WAV sample: {src}")
    proc = subprocess.run(
        [ffmpeg, "-y", "-v", "error", "-i", str(src), "-ar", "44100", "-ac", "2", "-c:a", "pcm_s24le", str(dst)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed decoding '{src}': {proc.stderr.strip()}")
    return str(dst)


def probe_wav_info(path: Path) -> tuple[float | None, int | None]:
    """Quick header-only duration/sample-rate probe for WAV files."""
    if path.suffix.lower() != ".wav":
        return None, None
    try:
        with wave.open(str(path), "rb") as wf:
            sr = wf.getframerate()
            frames = wf.getnframes()
            dur = frames / float(sr) if sr > 0 else None
            return (round(dur, 3) if dur is not None else None), sr
    except Exception:
        return None, None


@dataclass
class SampleEntry:
    id: str
    source: str  # "splice", "freesound", "local"
    name: str
    local_path: str
    pack: str = ""
    instrument: str = ""
    sample_type: str = "oneshot"  # "oneshot" | "loop"
    bpm: float | None = None
    musical_key: str | None = None
    duration_sec: float | None = None
    sample_rate: int | None = None
    tags: list[str] | None = None
    license: str = ""
    remote_id: str | None = None
    metadata: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SampleCatalog:
    """SQLite-backed unified catalog indexing Splice local samples, Freesound downloads, and custom packs."""

    def __init__(self, db_path: str | Path | None = None):
        if db_path:
            self.db_path = Path(db_path).expanduser().resolve()
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            self.db_path = default_cache_dir() / "sample_catalog.db"
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS samples (
                    id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    name TEXT NOT NULL,
                    local_path TEXT NOT NULL UNIQUE,
                    pack TEXT DEFAULT '',
                    instrument TEXT DEFAULT '',
                    sample_type TEXT DEFAULT 'oneshot',
                    bpm REAL,
                    musical_key TEXT,
                    duration_sec REAL,
                    sample_rate INTEGER,
                    tags TEXT DEFAULT '',
                    license TEXT DEFAULT '',
                    remote_id TEXT,
                    metadata_json TEXT DEFAULT '{}',
                    indexed_at REAL NOT NULL
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_samples_source ON samples(source)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_samples_instrument ON samples(instrument)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_samples_bpm ON samples(bpm)")

    def upsert(self, entry: SampleEntry) -> None:
        tags_str = ",".join(t.strip().lower() for t in (entry.tags or []) if t.strip())
        meta_json = json.dumps(entry.metadata or {})
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO samples (
                    id, source, name, local_path, pack, instrument, sample_type,
                    bpm, musical_key, duration_sec, sample_rate, tags, license,
                    remote_id, metadata_json, indexed_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(local_path) DO UPDATE SET
                    source=excluded.source,
                    name=excluded.name,
                    pack=excluded.pack,
                    instrument=excluded.instrument,
                    sample_type=excluded.sample_type,
                    bpm=excluded.bpm,
                    musical_key=excluded.musical_key,
                    duration_sec=excluded.duration_sec,
                    sample_rate=excluded.sample_rate,
                    tags=excluded.tags,
                    license=excluded.license,
                    remote_id=excluded.remote_id,
                    metadata_json=excluded.metadata_json,
                    indexed_at=excluded.indexed_at
                """,
                (
                    entry.id,
                    entry.source,
                    entry.name,
                    entry.local_path,
                    entry.pack,
                    entry.instrument,
                    entry.sample_type,
                    entry.bpm,
                    entry.musical_key,
                    entry.duration_sec,
                    entry.sample_rate,
                    tags_str,
                    entry.license,
                    entry.remote_id,
                    meta_json,
                    time.time(),
                ),
            )

    def _row_to_entry(self, row: sqlite3.Row) -> SampleEntry:
        return SampleEntry(
            id=row["id"],
            source=row["source"],
            name=row["name"],
            local_path=row["local_path"],
            pack=row["pack"],
            instrument=row["instrument"],
            sample_type=row["sample_type"],
            bpm=row["bpm"],
            musical_key=row["musical_key"],
            duration_sec=row["duration_sec"],
            sample_rate=row["sample_rate"],
            tags=[t for t in row["tags"].split(",") if t],
            license=row["license"],
            remote_id=row["remote_id"],
            metadata=json.loads(row["metadata_json"] or "{}"),
        )

    def search(
        self,
        query: str = "",
        source: str | None = None,
        instrument: str | None = None,
        sample_type: str | None = None,
        musical_key: str | None = None,
        bpm_min: float | None = None,
        bpm_max: float | None = None,
        max_duration: float | None = None,
        limit: int = 25,
    ) -> list[SampleEntry]:
        clauses: list[str] = []
        params: list[Any] = []

        if query.strip():
            for token in query.strip().lower().split():
                like = f"%{token}%"
                clauses.append(
                    "(LOWER(name) LIKE ? OR LOWER(pack) LIKE ? OR LOWER(tags) LIKE ? OR LOWER(instrument) LIKE ?)"
                )
                params.extend([like, like, like, like])
        if source:
            clauses.append("LOWER(source) = LOWER(?)")
            params.append(source)
        if instrument:
            clauses.append("LOWER(instrument) LIKE LOWER(?)")
            params.append(f"%{instrument}%")
        if sample_type:
            clauses.append("LOWER(sample_type) = LOWER(?)")
            params.append(sample_type)
        if musical_key:
            clauses.append("LOWER(musical_key) = LOWER(?)")
            params.append(musical_key)
        if bpm_min is not None:
            clauses.append("bpm >= ?")
            params.append(bpm_min)
        if bpm_max is not None:
            clauses.append("bpm <= ?")
            params.append(bpm_max)
        if max_duration is not None:
            clauses.append("(duration_sec IS NULL OR duration_sec <= ?)")
            params.append(max_duration)

        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"SELECT * FROM samples {where} ORDER BY indexed_at DESC LIMIT ?"
        params.append(max(1, min(limit, 200)))

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_entry(r) for r in rows]

    def get_by_id(self, sample_id: str) -> SampleEntry | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM samples WHERE id = ?", (sample_id,)).fetchone()
        return self._row_to_entry(row) if row else None

    def stats(self) -> dict[str, Any]:
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM samples").fetchone()[0]
            by_source = {
                r["source"]: r["cnt"]
                for r in conn.execute("SELECT source, COUNT(*) as cnt FROM samples GROUP BY source")
            }
            by_instrument = {
                r["instrument"] or "unknown": r["cnt"]
                for r in conn.execute(
                    "SELECT instrument, COUNT(*) as cnt FROM samples GROUP BY instrument ORDER BY cnt DESC LIMIT 15"
                )
            }
        return {
            "db_path": str(self.db_path),
            "total_samples": total,
            "by_source": by_source,
            "by_instrument": by_instrument,
        }
