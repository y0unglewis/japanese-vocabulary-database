"""Audit exact local source snapshots; never extract or change archives."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def audit_source(source, raw_dir):
    archive = raw_dir / source["archive"]
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != source["sha256"]:
        raise ValueError(f"{archive.name}: unexpected SHA-256")
    counts = {}
    with zipfile.ZipFile(archive) as snapshot:
        if snapshot.testzip() is not None:
            raise ValueError(f"{archive.name}: corrupt ZIP")
        for level, expected in source["counts"].items():
            path = source["path_pattern"].format(level=level)
            contents = snapshot.read(path).decode("utf-8-sig")
            if source["format"] == "json":
                rows = json.loads(contents)
                if not isinstance(rows, list):
                    raise ValueError(f"{path}: expected JSON array")
            elif source["format"] == "csv":
                rows = list(csv.DictReader(io.StringIO(contents)))
            else:
                raise ValueError("Unsupported source format")
            if len(rows) != expected:
                raise ValueError(f"{path}: expected {expected}, got {len(rows)}")
            counts[level] = len(rows)
    return {"source": source["id"], "sha256": digest, "counts": counts, "total": sum(counts.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "sources" / "manifest.json").read_text(encoding="utf-8"))
    print(json.dumps([audit_source(source, args.raw_dir) for source in manifest["sources"]], indent=2))


if __name__ == "__main__":
    main()
