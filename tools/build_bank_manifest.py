"""Write synthdive/banks/manifest.json: the size and SHA-256 of every recorded bank.

Run `python3 -m tools.build_bank_manifest` after a bank changes, raise RELEASE, and
upload the .npz files to a GitHub release with that tag. A PyPI install downloads
them from there.
"""
import hashlib
import json
from pathlib import Path

BANKS = Path(__file__).resolve().parent.parent/"synthdive"/"banks"
RELEASE = "banks-1"
URL = f"https://github.com/zaffre001/synthdive/releases/download/{RELEASE}/{{name}}.npz"


def manifest():
    banks = {}
    for path in sorted(BANKS.glob("*.npz")):
        data = path.read_bytes()
        banks[path.stem] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    return dict(release=RELEASE, url=URL, banks=banks)


def main():
    spec = manifest()
    (BANKS/"manifest.json").write_text(json.dumps(spec, indent=1)+"\n", encoding="utf8")
    print(json.dumps(dict(release=RELEASE, banks=len(spec["banks"]),
                          megabytes=round(sum(b["bytes"] for b in spec["banks"].values())/1e6))))


if __name__ == "__main__":
    main()
