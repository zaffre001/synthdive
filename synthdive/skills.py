"""Opt-in installation of the bundled Splice skill. Importing this module does no I/O."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory

NAME = "manage-splice-sounds"
FILES = (
    "SKILL.md", "agents/openai.yaml", "scripts/splice_audio.py",
    "assets/cue-sheet.md", "assets/splice-shortlist.md", "assets/project-workflow.md",
    "references/manifest.md",
)


def splice_skill(action):
    """Inspect or explicitly install the local template without touching a project."""
    if action not in ("install", "status"):
        raise ValueError("Expected status or install")
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex").expanduser()
    target = home/"skills"/NAME
    bundle = Path(__file__).with_name("optional")/NAME
    files = {name: (bundle/("SKILL.md.in" if name == "SKILL.md" else name)).read_bytes()
             for name in FILES}
    result = {"name": NAME, "path": str(target.absolute()), "changed": False}
    if target.is_symlink() or target.exists():
        matches = (not target.is_symlink() and target.is_dir() and
                   all((target/name).is_file() and not (target/name).is_symlink() and
                       (target/name).read_bytes() == data for name, data in files.items()))
        if not matches and action == "install":
            raise ValueError(f"Existing skill differs, kept unchanged: {target}")
        return {**result, "status": "installed" if matches else "conflict"}
    if action == "status":
        return {**result, "status": "not_installed"}
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)/NAME
        for name, data in files.items():
            path = stage/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        stage.rename(target)
    return {**result, "status": "installed", "changed": True}
