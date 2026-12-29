"""Where the recorded banks are, and how to download the ones an install left out.

A git checkout carries every bank in `synthdive/banks`. The wheel on PyPI leaves the
recordings out to stay small, so they are downloaded into a folder of the user's.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import urllib.request

BUNDLED = Path(__file__).with_name("banks")
FETCH = False  # Set by --fetch: download a missing bank when a render first needs it.
DOWNLOADING = threading.Lock()


class MissingBank(FileNotFoundError):
    def __init__(self, name, stale=False):
        size = catalog()["banks"].get(name, {}).get("bytes", 0)
        super().__init__(
            f'The recordings for "{name}" are {"out of date" if stale else "not installed"}. '
            f"Run `synthdive banks install {name}` ({megabytes(size)} MB), or `synthdive banks install --all` "
            f"({megabytes(total())} MB) to get every bank. Add --fetch to a render to download what it needs.")
        self.name = name

    def __str__(self):
        return self.args[0]


def megabytes(size):
    return max(1, round(size / 1e6))


def catalog():
    """The download address and, for each bank, its size in bytes and its SHA-256."""
    return json.loads((BUNDLED/"manifest.json").read_text(encoding="utf8"))


def total(names=None):
    banks = catalog()["banks"]
    return sum(banks[name]["bytes"] for name in (banks if names is None else names))


def store():
    """The user's folder for downloaded banks. SYNTHDIVE_BANKS names another one."""
    return Path(os.environ.get("SYNTHDIVE_BANKS") or Path.home()/".synthdive"/"banks")


def found(name):
    """The bank's file, or None. A downloaded file of another size belongs to another version."""
    bundled = BUNDLED/f"{name}.npz"
    if bundled.is_file():
        return bundled
    path = store()/f"{name}.npz"
    if path.is_file() and path.stat().st_size == catalog()["banks"].get(name, {}).get("bytes"):
        return path
    return None


def bank(name):
    """Path of a bank's .npz file, for np.load."""
    path = found(name)
    if path:
        return path
    if FETCH or os.environ.get("SYNTHDIVE_FETCH") == "1":
        # Notes on several threads can need the same bank. The first one downloads it.
        with DOWNLOADING:
            return found(name) or download(name)
    raise MissingBank(name, stale=(store()/f"{name}.npz").is_file())


def download(name):
    spec = catalog()
    if name not in spec["banks"]:
        raise ValueError(f"unknown bank: {name}")
    want = spec["banks"][name]
    folder = store()
    folder.mkdir(parents=True, exist_ok=True)
    partial = folder/f"{name}.npz.part"
    url = (os.environ.get("SYNTHDIVE_BANKS_URL") or spec["url"]).format(name=name)
    print(f"Downloading {name} ({megabytes(want['bytes'])} MB)", file=sys.stderr, flush=True)
    digest = hashlib.sha256()
    try:
        with urllib.request.urlopen(url, timeout=60) as response, partial.open("wb") as out:
            while chunk := response.read(1 << 20):
                digest.update(chunk)
                out.write(chunk)
    except OSError as error:
        partial.unlink(missing_ok=True)
        raise OSError(f"could not download {url}: {error}") from None
    if digest.hexdigest() != want["sha256"]:
        partial.unlink()
        raise OSError(f"{url} does not match the checksum of this SynthDive version")
    path = folder/f"{name}.npz"
    partial.replace(path)
    return path


def status():
    names = sorted(catalog()["banks"])
    missing = [name for name in names if not found(name)]
    return dict(folder=str(store()), banks=len(names), installed=len(names)-len(missing),
                missing=missing, missing_megabytes=megabytes(total(missing)) if missing else 0)


def install(names=(), everything=False):
    known = catalog()["banks"]
    unknown = sorted(set(names) - set(known))
    if unknown:
        raise ValueError(f"unknown bank: {', '.join(unknown)}. `synthdive banks status` lists the missing ones.")
    if not names and not everything:
        raise ValueError("name the banks to install, or pass --all")
    wanted = sorted(known) if everything else list(dict.fromkeys(names))
    todo = [name for name in wanted if not found(name)]
    for name in todo:
        download(name)
    return dict(folder=str(store()), downloaded=todo, megabytes=megabytes(total(todo)) if todo else 0,
                already_installed=len(wanted)-len(todo))
