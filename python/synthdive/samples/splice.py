"""Local Splice Library Indexer (folder scanner + Splice sounds.db metadata parser)."""

from __future__ import annotations

import hashlib
import os
import re
import sqlite3
from pathlib import Path
from typing import Any

from .catalog import SampleCatalog, SampleEntry, probe_wav_info

AUDIO_EXTS = {".wav", ".aif", ".aiff", ".flac", ".mp3", ".ogg", ".m4a"}

INSTRUMENT_KEYWORDS = {
    "kick": ["kick", "bd", "bassdrum"],
    "snare": ["snare", "sd", "rimshot", "clap"],
    "hihat": ["hat", "hihat", "hh", "cymbal", "ride", "crash", "shaker", "perc"],
    "drums": ["drum", "break", "top_loop", "toploop", "fill", "tom", "taiko"],
    "bass": ["bass", "808", "sub", "reese"],
    "synth": ["synth", "lead", "pluck", "arp", "chord", "stab"],
    "pad": ["pad", "atmos", "atmosphere", "drone", "texture", "ambient"],
    "vocal": ["vox", "vocal", "choir", "voice", "chant", "acapella"],
    "fx": ["fx", "sfx", "riser", "sweep", "impact", "whoosh", "hit", "foley", "laser", "explosion"],
    "keys": ["piano", "keys", "rhodes", "epiano", "organ", "bell", "mallet"],
    "strings": ["string", "violin", "cello", "orchestra", "brass", "horn"],
    "guitar": ["guitar", "gtr", "acoustic"],
}

BPM_RE = re.compile(r"(?:^|[^0-9])([6-9][0-9]|1[0-9]{2}|200)(?:\s*bpm)?(?:$|[^0-9])", re.IGNORECASE)
KEY_RE = re.compile(
    r"(?:^|[_\-\s])([A-G](?:#|b)?(?:maj|min|major|minor|m)?)(?:$|[_\-\s\.])"
)


def parse_sample_filename(path: Path) -> dict[str, Any]:
    """Infer BPM, musical key, instrument category, loop/oneshot type, and tags from a Splice filename."""
    stem = path.stem
    lower_full = str(path).lower()
    tokens = [t for t in re.split(r"[\s_\-\.\(\)\[\]]+", stem.lower()) if t]

    # BPM extraction (prefer explicit 'bpm' match first, then bounded numeric token)
    bpm: float | None = None
    explicit_bpm = re.search(r"(\d{2,3})\s*bpm", stem, re.IGNORECASE)
    if explicit_bpm:
        val = int(explicit_bpm.group(1))
        if 55 <= val <= 210:
            bpm = float(val)
    else:
        for tok in tokens:
            if tok.isdigit():
                val = int(tok)
                if 65 <= val <= 190:
                    bpm = float(val)
                    break

    # Musical Key extraction
    musical_key: str | None = None
    for m in KEY_RE.finditer(stem):
        cand = m.group(1)
        # Skip single uppercase letters that are commonly prefixes unless followed by #/b/m/min/maj
        if len(cand) == 1 and cand in ("A", "C", "D", "E", "F", "G", "B"):
            # Only accept single-letter key if preceded/followed by bpm or musical cue
            if bpm is not None or "key" in lower_full or "loop" in lower_full:
                musical_key = cand
        elif len(cand) >= 2:
            norm = (
                cand.replace("minor", "m")
                .replace("min", "m")
                .replace("major", "")
                .replace("maj", "")
            )
            musical_key = norm
            break

    # Sample type: loop vs oneshot
    sample_type = "loop" if ("loop" in tokens or "loops" in lower_full or bpm is not None and "one" not in lower_full) else "oneshot"
    if "oneshot" in lower_full or "one_shot" in lower_full or "one-shot" in lower_full or "hit" in tokens:
        sample_type = "oneshot"

    # Instrument detection
    instrument = "other"
    for inst, kws in INSTRUMENT_KEYWORDS.items():
        if any(kw in tokens or kw in lower_full for kw in kws):
            instrument = inst
            break

    # Pack name heuristic (Splice usually puts samples under .../packs/<pack_name>/...)
    parts = path.parts
    pack = path.parent.name
    for idx, part in enumerate(parts):
        if part.lower() == "packs" and idx + 1 < len(parts):
            pack = parts[idx + 1]
            break

    tags = sorted(set(t for t in tokens if len(t) >= 2 and not t.isdigit()))
    return {
        "bpm": bpm,
        "musical_key": musical_key,
        "sample_type": sample_type,
        "instrument": instrument,
        "pack": pack,
        "tags": tags[:16],
    }


class SpliceLocalIndexer:
    """Indexes locally synced Splice libraries (and Splice Desktop SQLite metadata if present)."""

    @staticmethod
    def discover_splice_dirs() -> list[Path]:
        candidates: list[Path] = []
        env_dir = os.environ.get("SYNTHDIVE_SPLICE_DIR")
        if env_dir:
            candidates.append(Path(env_dir).expanduser())
        home = Path.home()
        candidates.extend(
            [
                home / "Splice" / "sounds",
                home / "Splice",
                home / "Documents" / "Splice" / "sounds",
                home / "Music" / "Splice",
            ]
        )
        return [p.resolve() for p in candidates if p.is_dir()]

    @staticmethod
    def discover_splice_db() -> Path | None:
        home = Path.home()
        db_candidates = [
            home / "Library" / "Application Support" / "com.splice.Splice" / "users" / "default" / "sounds.db",
            home / "AppData" / "Local" / "SpliceSettings" / "users" / "default" / "sounds.db",
        ]
        for p in db_candidates:
            if p.is_file():
                return p
        return None

    def _load_splice_db_metadata(self, db_path: Path) -> dict[str, dict[str, Any]]:
        """Best-effort read of Splice Desktop's local SQLite metadata (schema varies across versions)."""
        meta_by_filename: dict[str, dict[str, Any]] = {}
        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            tables = [
                r[0]
                for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            ]
            for tbl in ("samples", "sounds", "assets"):
                if tbl not in tables:
                    continue
                cols = {r[1].lower() for r in conn.execute(f"PRAGMA table_info({tbl})").fetchall()}
                path_col = next((c for c in ("local_path", "path", "filename", "file_name") if c in cols), None)
                if not path_col:
                    continue
                for row in conn.execute(f"SELECT * FROM {tbl}").fetchall():
                    d = dict(row)
                    raw_p = str(d.get(path_col) or "")
                    if raw_p:
                        key = Path(raw_p).name.lower()
                        meta_by_filename[key] = d
            conn.close()
        except Exception:
            pass
        return meta_by_filename

    def index_directory(
        self,
        catalog: SampleCatalog,
        root_dir: str | Path,
        source_label: str = "splice",
        splice_db_path: str | Path | None = None,
    ) -> dict[str, Any]:
        root = Path(root_dir).expanduser().resolve()
        if not root.is_dir():
            raise FileNotFoundError(f"Sample directory not found: {root}")

        db_meta: dict[str, dict[str, Any]] = {}
        db_p = Path(splice_db_path).expanduser() if splice_db_path else self.discover_splice_db()
        if db_p and db_p.is_file():
            db_meta = self._load_splice_db_metadata(db_p)

        indexed = 0
        skipped = 0
        for dirpath, _, filenames in os.walk(root):
            for fname in filenames:
                fpath = Path(dirpath) / fname
                if fpath.suffix.lower() not in AUDIO_EXTS:
                    continue
                try:
                    parsed = parse_sample_filename(fpath)
                    dur, sr = probe_wav_info(fpath)
                    extra = db_meta.get(fname.lower(), {})

                    bpm = extra.get("bpm") or parsed["bpm"]
                    musical_key = extra.get("audio_key") or extra.get("key") or parsed["musical_key"]
                    tags = list(parsed["tags"])
                    if isinstance(extra.get("tags"), str) and extra["tags"]:
                        tags.extend(t.strip().lower() for t in extra["tags"].split(",") if t.strip())
                    tags = sorted(set(tags))

                    sid = hashlib.sha1(str(fpath).encode()).hexdigest()[:16]
                    entry = SampleEntry(
                        id=f"{source_label}_{sid}",
                        source=source_label,
                        name=fpath.stem,
                        local_path=str(fpath),
                        pack=str(extra.get("pack_name") or parsed["pack"]),
                        instrument=str(extra.get("instrument") or parsed["instrument"]),
                        sample_type=str(extra.get("sample_type") or parsed["sample_type"]),
                        bpm=float(bpm) if bpm is not None else None,
                        musical_key=str(musical_key) if musical_key else None,
                        duration_sec=dur,
                        sample_rate=sr,
                        tags=tags,
                        license="Splice Royalty-Free" if source_label == "splice" else "Local",
                        metadata={"splice_db_matched": bool(extra)},
                    )
                    catalog.upsert(entry)
                    indexed += 1
                except Exception:
                    skipped += 1

        return {
            "root_dir": str(root),
            "source": source_label,
            "indexed": indexed,
            "skipped": skipped,
            "splice_db_used": str(db_p) if db_p and db_meta else None,
        }

    def auto_index(self, catalog: SampleCatalog) -> dict[str, Any]:
        """Auto-detect and index all local Splice directories on this machine."""
        dirs = self.discover_splice_dirs()
        if not dirs:
            return {
                "status": "not_found",
                "message": "No local Splice folder detected. Pass a folder path explicitly or set SYNTHDIVE_SPLICE_DIR.",
                "checked_defaults": ["~/Splice/sounds", "~/Splice", "~/Documents/Splice/sounds"],
                "indexed": 0,
            }
        results = []
        total = 0
        for d in dirs[:1]:  # Avoid double-walking ~/Splice/sounds and ~/Splice
            r = self.index_directory(catalog, d, source_label="splice")
            results.append(r)
            total += r["indexed"]
        return {"status": "ok", "total_indexed": total, "directories": results}
