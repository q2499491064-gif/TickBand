"""Fetch only the upstream files listed in dependencies.json, verifying exact bytes."""
import argparse
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "firmware/TickBand"
REV = "9b5806531214b50e4d039498f875b0f1b48808ed"
BASE = f"https://raw.githubusercontent.com/No-Chicken/OV-Watch/{REV}/Software/OV_Watch/"


def prepare(source=None, check=False):
    manifest = json.loads((ROOT / "tools/dependencies.json").read_text(encoding="utf-8"))

    def get(item):
        name, expected = item
        path = APP / name
        if not path.resolve().is_relative_to(APP):
            raise ValueError(name)
        if path.exists() or check:
            data = path.read_bytes()
        elif source:
            data = (source / "Software/OV_Watch" / name).read_bytes()
        else:
            with urlopen(BASE + name, timeout=35) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}. Existing files will not be overwritten.")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as dest:
                dest.write(data)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(get, manifest.items()))
    print(f"Verified {len(manifest)} upstream inputs at {REV[:7]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Local OV-Watch source root for offline setup")
    parser.add_argument("--check", action="store_true", help="Verify existing files without downloading")
    args = parser.parse_args()
    prepare(args.source, args.check)
