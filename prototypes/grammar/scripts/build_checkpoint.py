"""Build local resumable grammar v0.2.0 checkpoint and optional Acceptance Pack ZIP outside git."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import N5_BATCH_FILES, export_apkg, export_tsv, load_entries
from build_previews import build_previews

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
DEFAULT_OUT = Path(r"C:\Users\LEWIS\.gemini\antigravity\scratch\grammar-checkpoints\v0.2.0")
DEFAULT_ACCEPTANCE_ZIP = Path(r"C:\Users\LEWIS\Downloads\Ocean_Ember_Grammar_N5_v0.2.0_Acceptance_Pack.zip")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_acceptance_pack(out_dir: Path, zip_path: Path, lessons: list[int]) -> dict[str, dict[str, object]]:
    artifacts = out_dir / "artifacts"
    lessons_dir = artifacts / "lessons"
    previews = out_dir / "previews"

    entries: list[tuple[str, Path]] = [
        ("ocean-ember-grammar-n5-v0.2.0.apkg", artifacts / "ocean-ember-grammar-n5-v0.2.0.apkg"),
        ("ocean-ember-grammar-n5-v0.2.0.tsv", artifacts / "ocean-ember-grammar-n5-v0.2.0.tsv"),
        ("ocean-ember-grammar-n5-v0.2.0.json", artifacts / "ocean-ember-grammar-n5-v0.2.0.json"),
        ("ocean-ember-grammar-qa-fixture-v0.2.0.apkg", artifacts / "ocean-ember-grammar-qa-fixture-v0.2.0.apkg"),
        ("ocean-ember-grammar-qa-fixture-v0.2.0.tsv", artifacts / "ocean-ember-grammar-qa-fixture-v0.2.0.tsv"),
        ("qa_fixture.json", DATA_DIR / "qa_fixture.json"),
        ("coverage_matrix.tsv", DATA_DIR / "coverage_matrix.tsv"),
        ("review_queue.tsv", DATA_DIR / "review_queue.tsv"),
        ("IMPORT.md", ROOT / "IMPORT.md"),
        ("previews/index.html", previews / "index.html"),
        ("previews/desktop_preview.html", previews / "desktop_preview.html"),
        ("previews/mobile_preview.html", previews / "mobile_preview.html"),
    ]
    for opt in (
        "LINGUISTIC_REVIEW_v0.2.0.md",
        "test_results_v0.2.0_unittest.txt",
        "test_results_v0.2.0_anki_backend.txt",
    ):
        p = ROOT / opt
        if p.is_file():
            entries.append((opt, p))
    for lesson in lessons:
        entries.append((
            f"lessons/ocean-ember-grammar-l{lesson:02d}-v0.2.0.apkg",
            lessons_dir / f"ocean-ember-grammar-l{lesson:02d}-v0.2.0.apkg",
        ))

    sha_map: dict[str, dict[str, object]] = {}
    zip_dt = (2027, 1, 2, 0, 0, 0)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for arcname, src in sorted(entries, key=lambda pair: pair[0]):
            assert src.is_file(), f"Missing pack member: {src}"
            data = src.read_bytes()
            zi = zipfile.ZipInfo(arcname, date_time=zip_dt)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, data)
            sha_map[arcname] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

        manifest_bytes = (json.dumps(sha_map, indent=2) + "\n").encode("utf-8")
        zi = zipfile.ZipInfo("SHA256SUMS.json", date_time=zip_dt)
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = 0o644 << 16
        zf.writestr(zi, manifest_bytes)

    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Acceptance pack CRC error on {bad}")
    return sha_map


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--acceptance-zip", action="store_true")
    parser.add_argument("--zip-path", type=Path, default=DEFAULT_ACCEPTANCE_ZIP)
    args = parser.parse_args()

    out_dir = args.out
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    artifacts_dir = out_dir / "artifacts"
    lessons_dir = artifacts_dir / "lessons"
    lessons_dir.mkdir(parents=True)

    snap = out_dir / "grammar"
    shutil.copytree(ROOT, snap, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}

    n5_entries, _ = load_entries("n5")
    qa_entries, _ = load_entries("qa-fixture")
    lessons = sorted({int(e["minna_lesson"]) for e in n5_entries})

    # Write combined canonical N5 JSON
    (artifacts_dir / "ocean-ember-grammar-n5-v0.2.0.json").write_text(
        json.dumps(
            {
                "version": "0.2.0",
                "scope": "Minna no Nihongo Lessons 01-25 (N5 study grouping)",
                "count": len(n5_entries),
                "source_files": [f for f in N5_BATCH_FILES if (DATA_DIR / f).exists()],
                "entries": n5_entries,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Full/cumulative N5 TSV + APKG
    export_tsv(n5_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-n5-v0.2.0.tsv")
    export_apkg(n5_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-n5-v0.2.0.apkg")

    # Individual lesson packages
    for lesson in lessons:
        l_entries = [e for e in n5_entries if e["minna_lesson"] == lesson]
        export_tsv(l_entries, inv_lookup, lessons_dir / f"ocean-ember-grammar-l{lesson:02d}-v0.2.0.tsv")
        export_apkg(l_entries, inv_lookup, lessons_dir / f"ocean-ember-grammar-l{lesson:02d}-v0.2.0.apkg")

    # Separate QA fixture TSV + APKG
    export_tsv(qa_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-qa-fixture-v0.2.0.tsv", use_qa_deck=True)
    export_apkg(qa_entries, inv_lookup, artifacts_dir / "ocean-ember-grammar-qa-fixture-v0.2.0.apkg", use_qa_deck=True)

    # Offline desktop/mobile previews
    build_previews(out_dir / "previews")

    manifest: dict[str, dict[str, object]] = {}
    for file_path in sorted(p for p in out_dir.rglob("*") if p.is_file()):
        rel = file_path.relative_to(out_dir).as_posix()
        manifest[rel] = {"bytes": file_path.stat().st_size, "sha256": sha256_file(file_path)}
    (out_dir / "SHA256SUMS.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Checkpoint created: {out_dir}")
    print(f"  N5 cumulative notes/cards: {len(n5_entries)} across {len(lessons)} lessons")
    print(f"  Remaining QA fixture notes/cards: {len(qa_entries)}")
    print(f"  Checkpoint hashed files: {len(manifest)}")

    if args.acceptance_zip:
        pack_sha = _write_acceptance_pack(out_dir, args.zip_path, lessons)
        print(f"Acceptance pack created: {args.zip_path}")
        print(f"  Size: {args.zip_path.stat().st_size:,} bytes | SHA-256: {sha256_file(args.zip_path)}")
        print(f"  Members (excl. SHA256SUMS.json): {len(pack_sha)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
