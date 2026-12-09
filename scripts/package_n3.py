"""Package the Phase 3 canonical staging, reports and study prototype."""

import argparse
import json
from pathlib import Path

from scripts.collect_bebop import ROOT
from scripts.package_audit import verify_bundle, write_verified_zip
from scripts.support_inputs import verify_file


BUILD_FILES = ("summary.json", "canonical/n3.json", "canonical/identity-registry.json",
               "canonical/identity-registry-v0.1.0.json", "reports/front-collisions.json",
               "reports/identity-transitions.json", "prototype/n3-prototype.json", "prototype/Ocean_Ember_N3_Prototype.tsv")
REPORTS = ("recovery-pairs", "reading-annotations", "source-sense-adjudication", "duplicate-adjudication",
           "example-semantic-screen", "level-conflicts")
DOCUMENTS = ("NOTICE.md", "N3_REPRODUCING.md", "REPRODUCING.md", "EXAM_PRIORITY.md", "prototypes/n3/IMPORT.md",
             "prototypes/n3/sense-review.tsv", "prototypes/n3/ai-reviewed-seed.tsv",
             "schemas/n3-canonical.schema.json", "schemas/staging-row.schema.json", "sources/phase3-n3.json",
             "sources/n3-corrections.json", "sources/manifest.json", "sources/exam-evidence.json",
             "reports/coverage/phase-2-source-inventory.md", "reports/coverage/bebop-research-evidence.md",
             "reports/coverage/phase-3-n3-normalization.md", "reports/coverage/phase-3-n3-evidence.md",
             "reports/coverage/phase-3-n3-remediation.md",
             "templates/anki/ocean-and-ember/style.css", "templates/anki/ocean-and-ember/back.html",
             "templates/anki/ocean-and-ember/kanji-front.html", "templates/anki/ocean-and-ember/kana-front.html",
             "templates/anki/ocean-and-ember/listening-front.html")
HANDOFF_README = """# JLPT Phase 3 N3 handoff · v0.1.1

- [Independent review remediation](reports/coverage/phase-3-n3-remediation.md)
- [Official evidence and provisional corpus ranking](reports/coverage/phase-3-n3-evidence.md)
- [50-note Anki prototype import guide](prototypes/n3/IMPORT.md)
- [Reproduction and identity registry](N3_REPRODUCING.md)
- [Attribution and licensing](NOTICE.md)

The canonical data and both registry versions are in `canonical/`. Audits and
reconciliation tables are in `reports/`. `FILE_MANIFEST.json` covers every other member
by SHA-256 and size. The separately delivered APKG is for a new disposable profile.
"""


def write_package(build: Path, output: Path, jmdict: Path, wordfreq: Path) -> dict:
    summary = json.loads((build / "summary.json").read_bytes())
    if (summary["scope"] != "N3" or summary["release_ready"] or summary["prototype_notes"] != 50
            or summary["handoff_version"] != "0.1.1" or not summary.get("previous_handoff")):
        raise ValueError("The build is not the expected Phase 3 N3 prototype staging")
    if (not summary["comparison_snapshot"] or not summary["dictionary_snapshot"]
            or summary["frequency_snapshot"]["status"] != "verified"):
        raise ValueError("The versioned handoff requires all of the verified Phase 3 snapshots")
    files = {name: (build / name).read_bytes() for name in BUILD_FILES}
    for stem in REPORTS:
        for extension in ("csv", "json"):
            name = f"reports/{stem}.{extension}"
            files[name] = (build / name).read_bytes()
    files.update({name: (ROOT / name).read_bytes() for name in DOCUMENTS})
    files["README.md"] = HANDOFF_README.encode("utf-8")
    for name, path, snapshot in (("JMdict_e.gz", jmdict, "dictionary_snapshot"),
                                 ("large_ja.msgpack.gz", wordfreq, "frequency_snapshot")):
        pin = summary[snapshot]
        verify_file(path, pin)
        files[f"replay/{name}"] = path.read_bytes()
    return write_verified_zip(files, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--build-dir", type=Path)
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--jmdict", type=Path, default=ROOT / "data/raw/support/JMdict_e.gz")
    parser.add_argument("--wordfreq", type=Path, default=ROOT / "data/raw/support/large_ja.msgpack.gz")
    args = parser.parse_args()
    result = verify_bundle(args.archive) if args.verify else write_package(args.build_dir, args.archive, args.jmdict, args.wordfreq)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
