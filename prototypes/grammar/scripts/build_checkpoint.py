"""Build the local resumable grammar v0.1.0 checkpoint outside the git repository."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import export_apkg, export_tsv, load_entries

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
DEFAULT_OUT = Path(r"C:\Users\LEWIS\.gemini\antigravity\scratch\grammar-checkpoints\v0.1.0")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    artifacts_dir = out_dir / "artifacts"
    lessons_dir = artifacts_dir / "lessons"
    lessons_dir.mkdir(parents=True)

    # Copy repository grammar directory snapshot (excluding __pycache__)
    snap = out_dir / "grammar"
    shutil.copytree(ROOT, snap, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}

    pilot_entries, _ = load_entries("pilot")
    qa_entries, _ = load_entries("qa-fixture")

    # Build pilot full TSV + APKG
    export_tsv(pilot_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-n5-pilot-l01-l05-v0.1.0.tsv")
    export_apkg(pilot_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-n5-pilot-l01-l05-v0.1.0.apkg")

    # Build individual lesson packages (L01-L05)
    for lesson in range(1, 6):
        l_entries = [e for e in pilot_entries if e["minna_lesson"] == lesson]
        export_tsv(l_entries, inv_lookup, lessons_dir / f"ocean-ember-grammar-l{lesson:02d}-v0.1.0.tsv")
        export_apkg(l_entries, inv_lookup, lessons_dir / f"ocean-ember-grammar-l{lesson:02d}-v0.1.0.apkg")

    # Build separate QA fixture TSV + APKG (preview deck)
    export_tsv(qa_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-qa-fixture-v0.1.0.tsv", use_qa_deck=True)
    export_apkg(qa_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-qa-fixture-v0.1.0.apkg", use_qa_deck=True)

    # Write SHA-256 manifest
    manifest: dict[str, dict[str, object]] = {}
    for file_path in sorted(p for p in out_dir.rglob("*") if p.is_file()):
        rel = file_path.relative_to(out_dir).as_posix()
        manifest[rel] = {"bytes": file_path.stat().st_size, "sha256": sha256_file(file_path)}
    (out_dir / "SHA256SUMS.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Checkpoint created: {out_dir}")
    print(f"  Pilot notes/cards: {len(pilot_entries)} (L01-L05)")
    print(f"  QA fixture notes/cards: {len(qa_entries)}")
    print(f"  Total hashed files: {len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
