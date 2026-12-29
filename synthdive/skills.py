"""Opt-in installation of the bundled skills. Importing this module does no I/O."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

SKILLS = {
    "manage-splice-sounds": (
        "SKILL.md", "agents/openai.yaml", "scripts/splice_audio.py",
        "assets/cue-sheet.md", "assets/splice-shortlist.md", "assets/project-workflow.md",
        "references/manifest.md",
    ),
    "export-to-daw": ("SKILL.md", "agents/openai.yaml"),
}
ALIASES = {"splice": "manage-splice-sounds", "daw": "export-to-daw"}
NAMES = (*ALIASES, *SKILLS)


def skill(action, name):
    """Inspect or explicitly install one local template without touching a project."""
    if action not in ("install", "status"):
        raise ValueError("Expected status or install")
    name = ALIASES.get(name, name)
    if name not in SKILLS:
        raise ValueError(f"skill must be one of {NAMES}")
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").expanduser()
    target = home/"skills"/name
    bundle = Path(__file__).with_name("optional")/name
    files = {file: (bundle/("SKILL.md.in" if file == "SKILL.md" else file)).read_bytes()
             for file in SKILLS[name]}
    result = {"name": name, "path": str(target.absolute()), "changed": False}
    if target.is_symlink() or target.exists():
        matches = (not target.is_symlink() and target.is_dir() and
                   all((target/file).is_file() and not (target/file).is_symlink() and
                       (target/file).read_bytes() == data for file, data in files.items()))
        if not matches and action == "install":
            raise ValueError(f"Existing skill differs, kept unchanged: {target}")
        return {**result, "status": "installed" if matches else "conflict"}
    if action == "status":
        return {**result, "status": "not_installed"}
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)/name
        for file, data in files.items():
            path = stage/file
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        stage.rename(target)
    return {**result, "status": "installed", "changed": True}
