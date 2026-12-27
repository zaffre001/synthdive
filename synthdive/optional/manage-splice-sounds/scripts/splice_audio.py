#!/usr/bin/env python3
"""Initialize, register, render, and audit private Splice Sounds evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Iterable
from urllib.parse import urlsplit


SCHEMA_VERSION = 1
MANIFEST_NAME = ".splice-sounds.json"
DEFAULT_PATHS = {
    "work_root": ".audio-work",
    "source_dir": "source/splice",
    "license_dir": "licenses/splice",
    "sessions_dir": "sessions",
    "candidates_dir": "candidates",
    "masters_dir": "masters",
    "cue_sheet": "docs/audio/cue-sheet.md",
    "shortlist": "docs/audio/splice-shortlist.md",
    "source_register": "docs/audio/source-register.md",
    "project_workflow": "docs/audio/splice-workflow.md",
}
PRIVATE_DIR_KEYS = (
    "source_dir",
    "license_dir",
    "sessions_dir",
    "candidates_dir",
    "masters_dir",
)
TRACKED_FILE_KEYS = ("cue_sheet", "shortlist", "source_register", "project_workflow")
REQUIRED_SOURCE_FIELDS = (
    "id",
    "provider",
    "source_url",
    "original_filename",
    "acquired_on",
    "credits",
    "license_pdf_ref",
    "sha256",
    "used_by",
    "notes",
)
SOURCE_ID_RE = re.compile(r"^[a-z0-9]+_[0-9]{4}$")
PREFIX_RE = re.compile(r"^[a-z0-9]+$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SUPPORTED_AUDIO_SUFFIXES = {".aif", ".aiff", ".flac", ".mp3", ".ogg", ".wav"}


class ToolError(RuntimeError):
    """An actionable user-facing error."""


def _relative_path(value: Any, label: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ToolError(f"{label} must be a non-empty relative path")
    path = Path(value)
    if path.anchor or not path.parts or ".." in path.parts:
        raise ToolError(f"{label} must stay inside the project: {value!r}")
    return path


def _manifest_path(project_root: Path) -> Path:
    return project_root / MANIFEST_NAME


def _load_manifest(project_root: Path) -> dict[str, Any]:
    path = _manifest_path(project_root)
    if path.is_symlink():
        raise ToolError("Expected a local manifest, not a symlink")
    if not path.is_file():
        raise ToolError(f"{MANIFEST_NAME} not found; run init first")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ToolError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ToolError(f"{MANIFEST_NAME} must contain a JSON object")
    if data.get("schema_version") != SCHEMA_VERSION or not isinstance(data.get("sources"), list):
        raise ToolError("Expected schema_version 1 and a sources array")
    return data


def _write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        temporary = Path(folder)/"new"
        temporary.write_text(content, encoding="utf-8")
        os.replace(temporary, path)


def _write_manifest(project_root: Path, manifest: dict[str, Any]) -> None:
    content = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    _write_text_atomic(_manifest_path(project_root), content)


def _resolved_paths(project_root: Path, manifest: dict[str, Any]) -> dict[str, Path]:
    configured = manifest.get("paths")
    if not isinstance(configured, dict):
        raise ToolError("manifest paths must be an object")
    for key in DEFAULT_PATHS:
        if key not in configured:
            raise ToolError(f"manifest paths.{key} is missing")
    work_root = project_root / _relative_path(configured["work_root"], "paths.work_root")
    result = {"work_root": work_root}
    for key in PRIVATE_DIR_KEYS:
        result[key] = work_root / _relative_path(configured[key], f"paths.{key}")
    for key in TRACKED_FILE_KEYS:
        result[key] = project_root / _relative_path(configured[key], f"paths.{key}")
    for key, path in result.items():
        if path.resolve() != path or not path.is_relative_to(project_root):
            raise ToolError(f"Unsafe project path for {key}: {path}")
        if key in TRACKED_FILE_KEYS and (path.suffix != ".md" or path.is_relative_to(work_root)):
            raise ToolError(f"Expected a public Markdown path for {key}")
    return result


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _is_pdf(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            return handle.read(5) == b"%PDF-"
    except OSError:
        return False


def _copy_private(source: Path, destination: Path) -> None:
    source = source.resolve()
    if destination.is_symlink():
        raise ToolError(f"Refusing a symlink for private evidence: {destination}")
    if not source.is_file():
        raise ToolError(f"Private evidence file not found: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if source == destination.resolve() or _sha256(source) == _sha256(destination):
            return
        raise ToolError(f"Refusing to overwrite different private evidence: {destination}")
    shutil.copy2(source, destination)


def _ensure_private_directories(paths: dict[str, Path]) -> None:
    for key in PRIVATE_DIR_KEYS:
        paths[key].mkdir(parents=True, exist_ok=True)


def _ensure_gitignore(project_root: Path, work_root: str) -> None:
    ignore_path = project_root / ".gitignore"
    if ignore_path.is_symlink():
        raise ToolError("Refusing to change a symlinked .gitignore")
    existing = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    entry = f"{work_root.rstrip('/')}/"
    normalized = {line.strip().lstrip("/").rstrip("/") for line in existing.splitlines()}
    if entry.rstrip("/") in normalized:
        return
    prefix = "" if not existing or existing.endswith("\n") else "\n"
    addition = f"{prefix}# Private licensed audio sources and evidence\n{entry}\n"
    _write_text_atomic(ignore_path, existing + addition)


def _copy_template(asset_name: str, destination: Path) -> bool:
    if destination.exists():
        return False
    asset = Path(__file__).resolve().parents[1] / "assets" / asset_name
    if not asset.is_file():
        raise ToolError(f"Bundled template missing: {asset}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(asset, destination)
    return True


def _md_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def _md_code(value: Any) -> str:
    escaped = _md_cell(value).replace("`", "\\`")
    return f"`{escaped}`"


def _source_register(manifest: dict[str, Any]) -> str:
    sources = manifest.get("sources") if isinstance(manifest.get("sources"), list) else []
    lines = [
        "# Audio source and license register",
        "",
        f"> Generated from `{MANIFEST_NAME}`; do not edit this file by hand.",
        "> Keep source audio, Certified License PDFs, names, email addresses, and account details out of Git.",
        "",
        "| Source ID | Alias | Provider | Source URL | Original filename | Acquired on | Credits | License PDF ref | SHA-256 | Used by | Notes |",
        "| --- | --- | --- | --- | --- | --- | ---: | --- | --- | --- | --- |",
    ]
    for source in sources:
        if not isinstance(source, dict):
            continue
        alias = _md_code(source["alias"]) if source.get("alias") else "—"
        license_ref = _md_code(source["license_pdf_ref"]) if source.get("license_pdf_ref") else "—"
        used_by = ";".join(source.get("used_by", [])) or "—"
        source_url = _md_cell(source.get("source_url", ""))
        source_link = f"[source]({source_url})" if source_url else "—"
        lines.append(
            "| "
            + " | ".join(
                (
                    _md_code(source.get("id", "")),
                    alias,
                    _md_cell(source.get("provider", "")),
                    source_link,
                    _md_code(source.get("original_filename", "")),
                    _md_cell(source.get("acquired_on", "")),
                    str(source["credits"]) if source.get("credits") is not None else "—",
                    license_ref,
                    _md_code(source.get("sha256", "")),
                    _md_code(used_by) if used_by != "—" else used_by,
                    _md_cell(source.get("notes", "")) or "—",
                )
            )
            + " |"
        )
    total_credits = sum(
        source.get("credits", 0)
        for source in sources
        if isinstance(source, dict) and isinstance(source.get("credits"), int)
    )
    licensed = sum(1 for source in sources if isinstance(source, dict) and source.get("license_pdf_ref"))
    lines.extend(
        (
            "",
            "## Summary",
            "",
            f"- Registered sources: {len(sources)}",
            f"- Recorded credits: {total_credits}",
            f"- Certified License references: {licensed}",
            "",
        )
    )
    return "\n".join(lines)


def _render_register(project_root: Path, manifest: dict[str, Any]) -> Path:
    paths = _resolved_paths(project_root, manifest)
    _write_text_atomic(paths["source_register"], _source_register(manifest))
    return paths["source_register"]


def _split_values(values: Iterable[str] | None) -> list[str]:
    result: list[str] = []
    for value in values or ():
        for item in value.split(","):
            item = item.strip()
            if item and item not in result:
                result.append(item)
    return result


def _validate_date(value: str) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ToolError(f"Invalid ISO acquisition date: {value}") from exc


def _next_source_id(manifest: dict[str, Any]) -> str:
    prefix = manifest.get("source_id_prefix", "splice")
    if not isinstance(prefix, str) or not PREFIX_RE.fullmatch(prefix):
        raise ToolError("source_id_prefix must contain lowercase letters and digits only")
    highest = 0
    for source in manifest.get("sources", []):
        if not isinstance(source, dict):
            continue
        match = re.fullmatch(re.escape(prefix) + r"_([0-9]{4})", str(source.get("id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    if highest >= 9999:
        raise ToolError("Source ID range is exhausted")
    return f"{prefix}_{highest + 1:04d}"


def _git_result(project_root: Path, arguments: list[str]) -> subprocess.CompletedProcess[str] | None:
    if not any((parent / ".git").exists() for parent in (project_root, *project_root.parents)):
        return None
    try:
        return subprocess.run(
            ["git", "-C", str(project_root), *arguments],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return None


def _audit(project_root: Path, manifest: dict[str, Any], require_local: bool) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []
    sources = manifest.get("sources")
    if manifest.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if not isinstance(manifest.get("project_name"), str) or not manifest.get("project_name", "").strip():
        errors.append("project_name must be a non-empty string")
    prefix = manifest.get("source_id_prefix")
    if not isinstance(prefix, str) or not PREFIX_RE.fullmatch(prefix):
        errors.append("source_id_prefix must contain lowercase letters and digits only")
    if not isinstance(sources, list):
        errors.append("sources must be an array")
        sources = []
    try:
        paths = _resolved_paths(project_root, manifest)
    except ToolError as exc:
        errors.append(str(exc))
        return errors, warnings, {"sources": len(sources), "local_sources": 0, "licenses": 0, "credits": 0}

    ids: set[str] = set()
    aliases: set[str] = set()
    filenames: set[str] = set()
    hashes: set[str] = set()
    local_sources = 0
    local_licenses = 0
    total_credits = 0
    for index, source in enumerate(sources):
        label = f"sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        missing = [field for field in REQUIRED_SOURCE_FIELDS if field not in source]
        if missing:
            errors.append(f"{label} is missing: {', '.join(missing)}")
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
            errors.append(f"{label}.id must match <prefix>_NNNN")
        elif isinstance(prefix, str) and PREFIX_RE.fullmatch(prefix) and not source_id.startswith(f"{prefix}_"):
            errors.append(f"{label}.id must use the configured prefix: {prefix}")
        elif source_id in ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            ids.add(source_id)
        alias = source.get("alias")
        if alias is not None:
            if not isinstance(alias, str) or not alias.strip():
                errors.append(f"{label}.alias must be null or a non-empty string")
            elif alias in aliases:
                errors.append(f"duplicate source alias: {alias}")
            else:
                aliases.add(alias)
        filename = source.get("original_filename")
        if not isinstance(filename, str) or Path(filename).name != filename or not filename:
            errors.append(f"{label}.original_filename must be a basename")
            continue
        if Path(filename).suffix.lower() not in SUPPORTED_AUDIO_SUFFIXES:
            errors.append(f"{label}.original_filename has an unsupported audio extension")
        if filename in filenames:
            errors.append(f"duplicate original filename: {filename}")
        filenames.add(filename)
        source_url = source.get("source_url")
        if not isinstance(source_url, str) or not source_url.startswith("https://"):
            errors.append(f"{label}.source_url must be an https URL")
        try:
            _validate_date(str(source.get("acquired_on")))
        except ToolError as exc:
            errors.append(f"{label}: {exc}")
        credits = source.get("credits")
        if credits is not None:
            if type(credits) is not int or credits < 0:
                errors.append(f"{label}.credits must be a non-negative integer or null")
            else:
                total_credits += credits
        digest = source.get("sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            errors.append(f"{label}.sha256 must be 64 lowercase hex characters")
        elif digest in hashes:
            warnings.append(f"duplicate source content hash: {digest}")
        else:
            hashes.add(digest)
        used_by = source.get("used_by")
        if not isinstance(used_by, list) or not all(isinstance(item, str) and item for item in used_by):
            errors.append(f"{label}.used_by must be an array of non-empty strings")
        if not isinstance(source.get("provider"), str) or not source.get("provider", "").strip():
            errors.append(f"{label}.provider must be a non-empty string")
        if not isinstance(source.get("notes"), str):
            errors.append(f"{label}.notes must be a string")

        source_path = paths["source_dir"] / filename
        if source_path.is_symlink():
            errors.append(f"unsafe source symlink: {source_id}")
        elif source_path.is_file():
            local_sources += 1
            if isinstance(digest, str) and SHA256_RE.fullmatch(digest) and _sha256(source_path) != digest:
                errors.append(f"source hash mismatch: {source_path}")
        elif require_local:
            errors.append(f"local source missing: {source_path}")
        else:
            warnings.append(f"local source unavailable: {source_id}")

        license_ref = source.get("license_pdf_ref")
        if license_ref is None:
            (errors if require_local else warnings).append(f"Certified License pending: {source_id}")
        elif not isinstance(license_ref, str) or Path(license_ref).name != license_ref or not license_ref.lower().endswith(".pdf"):
            errors.append(f"{label}.license_pdf_ref must be null or a PDF basename")
        else:
            license_path = paths["license_dir"] / license_ref
            if license_path.is_symlink():
                errors.append(f"unsafe license symlink: {source_id}")
            elif license_path.is_file():
                local_licenses += 1
                if not _is_pdf(license_path):
                    errors.append(f"invalid PDF header: {license_path}")
            elif require_local:
                errors.append(f"local license missing: {license_path}")
            else:
                warnings.append(f"local license unavailable: {source_id}")

    register_path = paths["source_register"]
    if not register_path.is_file():
        errors.append(f"generated source register missing: {register_path}")
    elif not errors and register_path.read_text(encoding="utf-8") != _source_register(manifest):
        errors.append(f"generated source register is stale: {register_path}")

    work_relative = _relative_path(manifest["paths"]["work_root"], "paths.work_root").as_posix()
    ignore_probe = f"{work_relative.rstrip('/')}/__splice_audit_probe__"
    ignored = _git_result(project_root, ["check-ignore", "-q", "--no-index", ignore_probe])
    if ignored is None:
        warnings.append("Git isolation not checked because this is not a Git worktree")
    elif ignored.returncode != 0:
        errors.append(f"private work root is not ignored by Git: {work_relative}")
    tracked = _git_result(project_root, ["ls-files", "--", work_relative])
    if tracked is not None and tracked.stdout.strip():
        errors.append(f"private files are tracked by Git: {tracked.stdout.strip()}")

    if not sources:
        warnings.append("no Splice sources are registered")
    return errors, warnings, {
        "sources": len(sources),
        "local_sources": local_sources,
        "licenses": local_licenses,
        "credits": total_credits,
    }


def command_init(project_root: Path, args: argparse.Namespace) -> None:
    manifest_path = _manifest_path(project_root)
    if manifest_path.exists():
        manifest = _load_manifest(project_root)
        print(f"Using existing {manifest_path}")
    else:
        existing_register = project_root / DEFAULT_PATHS["source_register"]
        if existing_register.exists():
            raise ToolError(
                f"Existing register found at {existing_register}; migrate it into {MANIFEST_NAME} before init"
            )
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "project_name": args.project_name or project_root.name,
            "source_id_prefix": "splice",
            "paths": DEFAULT_PATHS.copy(),
            "sources": [],
        }
        _write_manifest(project_root, manifest)
        print(f"Created {manifest_path}")
    paths = _resolved_paths(project_root, manifest)
    _ensure_private_directories(paths)
    _ensure_gitignore(project_root, manifest["paths"]["work_root"])
    created = []
    for asset_name, path_key in (
        ("cue-sheet.md", "cue_sheet"),
        ("splice-shortlist.md", "shortlist"),
        ("project-workflow.md", "project_workflow"),
    ):
        if _copy_template(asset_name, paths[path_key]):
            created.append(paths[path_key])
    _render_register(project_root, manifest)
    for path in created:
        print(f"Created {path}")
    print(f"Initialized private workspace at {paths['work_root']}")


def _check_private(project_root: Path, destination: Path) -> None:
    relative = destination.relative_to(project_root).as_posix()
    ignored = _git_result(project_root, ["check-ignore", "-q", "--", relative])
    if ignored is not None and ignored.returncode != 0:
        raise ToolError(f"Private file would be visible to Git: {relative}")


def command_register(project_root: Path, args: argparse.Namespace) -> None:
    manifest = _load_manifest(project_root)
    paths = _resolved_paths(project_root, manifest)
    _ensure_private_directories(paths)
    sources = manifest.get("sources")
    if not isinstance(sources, list):
        raise ToolError("manifest sources must be an array")
    input_file = args.file.resolve()
    if not input_file.is_file():
        raise ToolError(f"Source file not found: {input_file}")
    if input_file.stat().st_size == 0 or input_file.suffix.lower() not in SUPPORTED_AUDIO_SUFFIXES:
        raise ToolError(f"Source must be a non-empty supported audio file: {input_file}")
    source_id = args.id or _next_source_id(manifest)
    if not SOURCE_ID_RE.fullmatch(source_id):
        raise ToolError("Source ID must match <prefix>_NNNN")
    expected_prefix = str(manifest.get("source_id_prefix", ""))
    if not source_id.startswith(f"{expected_prefix}_"):
        raise ToolError(f"Source ID must use the configured prefix: {expected_prefix}")
    if any(isinstance(item, dict) and item.get("id") == source_id for item in sources):
        raise ToolError(f"Source ID already exists: {source_id}")
    if args.alias and any(isinstance(item, dict) and item.get("alias") == args.alias for item in sources):
        raise ToolError(f"Source alias already exists: {args.alias}")
    if args.alias is not None and (not args.alias.strip() or SOURCE_ID_RE.fullmatch(args.alias)):
        raise ToolError("Use a nonempty alias distinct from source IDs")
    if any(isinstance(item, dict) and item.get("original_filename") == input_file.name for item in sources):
        raise ToolError(f"Original filename already exists: {input_file.name}")
    digest = _sha256(input_file)
    if any(isinstance(item, dict) and item.get("sha256") == digest for item in sources):
        raise ToolError("This exact source content is already registered")
    url = urlsplit(args.url)
    if (url.scheme != "https" or not url.hostname or
            not (url.hostname == "splice.com" or url.hostname.endswith(".splice.com")) or
            url.username is not None or url.query or url.fragment):
        raise ToolError("Use a public https Splice sample or pack URL without credentials or tracking parameters")
    acquired_on = args.acquired_on or date.today().isoformat()
    _validate_date(acquired_on)
    license_ref = None
    license_input = None
    if args.license_pdf:
        license_input = args.license_pdf.resolve()
        if not _is_pdf(license_input):
            raise ToolError(f"Certified License is not a readable PDF: {license_input}")
        license_ref = f"{source_id}-certified-license.pdf"
    destination = paths["source_dir"] / input_file.name
    _check_private(project_root, destination)
    if license_ref:
        _check_private(project_root, paths["license_dir"] / license_ref)
    _copy_private(input_file, destination)
    if license_input and license_ref:
        _copy_private(license_input, paths["license_dir"] / license_ref)
    record = {
        "id": source_id,
        "alias": args.alias,
        "provider": args.provider,
        "source_url": args.url,
        "original_filename": input_file.name,
        "acquired_on": acquired_on,
        "credits": args.credits,
        "license_pdf_ref": license_ref,
        "sha256": digest,
        "used_by": _split_values(args.used_by),
        "notes": args.notes,
    }
    sources.append(record)
    _write_manifest(project_root, manifest)
    _render_register(project_root, manifest)
    print(f"Registered {source_id}: {input_file.name}")


def command_attach_license(project_root: Path, args: argparse.Namespace) -> None:
    if not SOURCE_ID_RE.fullmatch(args.id):
        raise ToolError("Invalid source ID")
    manifest = _load_manifest(project_root)
    paths = _resolved_paths(project_root, manifest)
    sources = manifest.get("sources", [])
    source = next((item for item in sources if isinstance(item, dict) and item.get("id") == args.id), None)
    if source is None:
        raise ToolError(f"Unknown source ID: {args.id}")
    license_input = args.license_pdf.resolve()
    if not _is_pdf(license_input):
        raise ToolError(f"Certified License is not a readable PDF: {license_input}")
    license_ref = f"{args.id}-certified-license.pdf"
    _check_private(project_root, paths["license_dir"] / license_ref)
    _copy_private(license_input, paths["license_dir"] / license_ref)
    source["license_pdf_ref"] = license_ref
    _write_manifest(project_root, manifest)
    _render_register(project_root, manifest)
    print(f"Attached Certified License to {args.id}")


def command_resolve(project_root: Path, args: argparse.Namespace) -> None:
    """Hand a verified local WAV to the SynthDive sampler without exposing license data."""
    manifest = _load_manifest(project_root)
    paths = _resolved_paths(project_root, manifest)
    matches = [s for s in manifest["sources"] if isinstance(s, dict)
               and args.ref in (s.get("id"), s.get("alias"))]
    if len(matches) != 1:
        raise ToolError(f"Expected one registered source for {args.ref!r}, found {len(matches)}")
    source = matches[0]
    name = source.get("original_filename")
    source_id = source.get("id")
    if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
        raise ToolError("Invalid source ID")
    if not isinstance(name, str) or Path(name).name != name or Path(name).suffix.lower() != ".wav":
        raise ToolError("SynthDive needs a registered WAV filename")
    path = paths["source_dir"] / name
    if path.is_symlink() or not path.is_file():
        raise ToolError(f"Local WAV unavailable for {source_id}")
    if _sha256(path) != source.get("sha256"):
        raise ToolError(f"Source hash mismatch for {source_id}")
    print(json.dumps({"source_id": source_id, "file": str(path), "sha256": source["sha256"],
                      "samples": {source_id: {"file": path.relative_to(project_root).as_posix()}}}))


def command_render(project_root: Path, _args: argparse.Namespace) -> None:
    manifest = _load_manifest(project_root)
    path = _render_register(project_root, manifest)
    print(f"Rendered {path}")


def command_audit(project_root: Path, args: argparse.Namespace) -> None:
    manifest = _load_manifest(project_root)
    errors, warnings, stats = _audit(project_root, manifest, args.require_local)
    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARN: {message}")
    print(
        "SUMMARY: "
        f"sources={stats['sources']} "
        f"local_sources={stats['local_sources']} "
        f"licenses={stats['licenses']} "
        f"recorded_credits={stats['credits']} "
        f"errors={len(errors)} warnings={len(warnings)}"
    )
    if errors:
        raise ToolError("Splice Sounds audit failed")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path.cwd(), help="project directory")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_parser = subparsers.add_parser("init", help="initialize a project manifest and private workspace")
    init_parser.add_argument("--project-name", help="display name stored in the manifest")
    init_parser.set_defaults(handler=command_init)

    register_parser = subparsers.add_parser("register", help="copy and register a licensed source")
    register_parser.add_argument("--file", type=Path, required=True, help="downloaded source audio")
    register_parser.add_argument("--url", required=True, help="permanent Splice sample or pack URL")
    register_parser.add_argument("--id", help="stable source ID; generated when omitted")
    register_parser.add_argument("--alias", help="optional project-code lookup key")
    register_parser.add_argument("--provider", default="Splice")
    register_parser.add_argument("--acquired-on", help="ISO date; defaults to today")
    register_parser.add_argument("--credits", type=int, help="displayed acquisition cost, omitted if unknown")
    register_parser.add_argument("--used-by", action="append", help="cue ID; repeat or comma-separate")
    register_parser.add_argument("--license-pdf", type=Path, help="optional Certified License PDF")
    register_parser.add_argument("--notes", default="", help="non-personal operational note")
    register_parser.set_defaults(handler=command_register)

    license_parser = subparsers.add_parser("attach-license", help="attach a Certified License PDF")
    license_parser.add_argument("--id", required=True, help="registered source ID")
    license_parser.add_argument("--license-pdf", type=Path, required=True)
    license_parser.set_defaults(handler=command_attach_license)

    resolve_parser = subparsers.add_parser("resolve", help="verify a WAV and print its SynthDive sample as JSON")
    resolve_parser.add_argument("ref", help="registered source ID or alias")
    resolve_parser.set_defaults(handler=command_resolve)

    render_parser = subparsers.add_parser("render-register", help="regenerate the Markdown register")
    render_parser.set_defaults(handler=command_render)

    audit_parser = subparsers.add_parser("audit", help="validate metadata, hashes, licenses, and Git isolation")
    audit_parser.add_argument("--require-local", action="store_true", help="fail when private evidence is absent")
    audit_parser.set_defaults(handler=command_audit)
    return parser


def main() -> int:
    parser = _parser()
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    if not project_root.is_dir():
        parser.error(f"project root is not a directory: {project_root}")
    if getattr(args, "credits", 0) < 0:
        parser.error("--credits must be non-negative")
    try:
        args.handler(project_root, args)
    except (ToolError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
