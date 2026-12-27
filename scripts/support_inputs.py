"""Verify or download the exact dictionary and sentence evidence snapshots."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

from scripts.collect_bebop import ROOT, USER_AGENT


def verify_file(path: Path, pin: dict) -> None:
    if path.stat().st_size != pin["bytes"]:
        raise ValueError(f"{path.name}: pinned byte size differs")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != pin["sha256"]:
        raise ValueError(f"{path.name}: pinned SHA-256 differs")


def download_file(path: Path, pin: dict) -> None:
    request = Request(pin["url"], headers={"User-Agent": USER_AGENT})
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with urlopen(request, timeout=35) as reply, temporary.open("wb") as stream:
            if reply.status != 200 or reply.geturl() != pin["url"]:
                raise ValueError(f"{path.name}: unexpected snapshot URL or response")
            remaining = pin["bytes"]
            while chunk := reply.read(min(1_048_576, remaining + 1)):
                remaining -= len(chunk)
                if remaining < 0:
                    raise ValueError(f"{path.name}: download exceeds pinned size")
                stream.write(chunk)
        verify_file(temporary, pin)
        try:
            path.hardlink_to(temporary)
        except FileExistsError:
            verify_file(path, pin)
    finally:
        temporary.unlink()


def verify_inputs(directory: Path, sources: dict, download: bool = False) -> list[dict]:
    audited = []
    if download:
        directory.mkdir(parents=True, exist_ok=True)
    for source_id, source in sources.items():
        for name, pin in source["files"].items():
            path = directory / name
            if download and not path.exists():
                download_file(path, pin)
            verify_file(path, pin)
            audited.append({"source": source_id, "version": source["version"], "name": name,
                            "bytes": pin["bytes"], "sha256": pin["sha256"]})
    return audited


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--support-dir", type=Path, default=ROOT / "data" / "raw" / "support")
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "sources" / "manifest.json").read_text(encoding="utf-8"))
    try:
        audit = verify_inputs(args.support_dir, manifest["verification_sources"], args.download)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Verification snapshot check failed: {error}\n")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
