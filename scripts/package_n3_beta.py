"""Package the deterministic N3 beta dataset and auditable checkpoint."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.package_audit import verify_bundle, write_verified_zip


QA_REPORT = "reports/coverage/phase-4-n3-beta4-backend-qa.json"
DOCUMENTS = ("NOTICE.md", "N3_BETA_IMPORT.md", "N3_BETA_REPRODUCING.md", "N3_REPRODUCING.md",
             "reports/coverage/phase-4-n3-beta4.md", QA_REPORT,
             "sources/phase4-n3.json",
             "sources/phase3-n3.json", "schemas/n3-canonical.schema.json", "schemas/n3-enriched.schema.json")
BUILD_MEMBERS = (
    "summary.json", "canonical/n3-enriched.json", "canonical/identity-registry.json",
    "canonical/enriched-beta-senses.jsonl", "reports/checkpoint.json", "reports/sense-queue.jsonl",
    "reports/held-senses.jsonl", "reports/held-evidence-audit.jsonl", "reports/source-dispositions.jsonl",
    "reports/held-adjudication.jsonl", "reports/held-evidence-backlog.jsonl",
    "reports/identity-associations.jsonl", "reports/cross-level-handoff.jsonl",
    "reports/gloss-fragments-to-review.jsonl",
    "reports/evidence-review-log.jsonl", "reports/recovery-cases.jsonl", "reports/reading-annotations.jsonl",
    "reports/level-conflicts.jsonl", "reports/example-dispositions.jsonl", "reports/front-collisions.json",
    "anki/Ocean_Ember_N3_Beta.tsv", "anki/Ocean_Ember_N3_Beta_Fresh.tsv",
)


def write_package(build: Path, output: Path) -> dict:
    summary = load_json(build / "summary.json")
    pin = load_json(ROOT / "sources/phase4-n3.json")
    if (summary["version"] != pin["version"] or summary["release_ready"]
            or summary["phase3_input"]["sha256"] != pin["phase3_bundle"]["sha256"]
            or summary["predecessor_beta"]["sha256"] != pin["previous_beta"]["sha256"]):
        raise ValueError("Expected the pinned private beta handoff and its scope")
    files = {filename: (build / filename).read_bytes() for filename in BUILD_MEMBERS}
    files.update({filename: (ROOT / filename).read_bytes() for filename in DOCUMENTS})
    for directory in ("enrichment/n3", "templates/anki/ocean-and-ember"):
        for path in sorted((ROOT / directory).iterdir()):
            if path.is_file() and path.suffix in {".tsv", ".json", ".html", ".css"}:
                files[str(path.relative_to(ROOT))] = path.read_bytes()
    for batch in summary["batches"]:
        for name, digest in batch.get("sha256", {}).items():
            if sha256(files[f"enrichment/n3/{name}"]).hexdigest() != digest:
                raise ValueError(f"Packaged review ledger differs from the built checkpoint: {name}")
    qa = json.loads(files[QA_REPORT])
    tsv_hashes = {Path(name).name: sha256(files[name]).hexdigest() for name in BUILD_MEMBERS if name.endswith(".tsv")}
    if qa["tsv_sha256"] != tsv_hashes or qa["default_cards_per_fresh_import"] != summary["beta_notes"]:
        raise ValueError("Backend QA belongs to a different beta export")
    return write_verified_zip(files, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build-dir", type=Path)
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    result = verify_bundle(args.archive) if args.verify else write_package(args.build_dir, args.archive)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
