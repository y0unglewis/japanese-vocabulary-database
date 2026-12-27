"""Create and independently verify the deterministic licensed-staging ZIP."""

import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.collect_bebop import ACTIVE_LEVELS, ROOT
from scripts.coverage_metrics import has_licensed_projection
from scripts.example_evidence import LICENSE_URLS, SENTENCE_URL


FILE_MANIFEST = "FILE_MANIFEST.json"
REPORT_PAIRS = ("coverage", "coverage-by-level", "bebop-additions", "bebop-addition-candidates",
                "duplicate-candidates", "level-conflicts", "missing-fields", "row-reconciliation",
                "exam-evidence-by-level", "licensed-coverage-by-level", "unstaged-candidate-pairs", "example-rights")
REPO_FILES = ("NOTICE.md", "DATA_SCHEMA.md", "EXAM_PRIORITY.md", "REPRODUCING.md", "schemas/staging-row.schema.json",
              "sources/manifest.json", "sources/exam-evidence.json", "reports/coverage/phase-2-coverage.md",
              "reports/coverage/phase-2-remediation.md", "reports/coverage/phase-2-source-inventory.md",
              "reports/coverage/bebop-research-evidence.md")
HANDOFF_README = """# JLPT Phase 1–2 remediation handoff

Read [the remediation results](reports/coverage/phase-2-remediation.md) and the
[coverage audit](reports/coverage/phase-2-coverage.md) for the reconciled counts.
The `staging` directory contains the licensed N3, N4, N5 and N2 projection.
The [attribution notice](NOTICE.md) applies to the included data.

`FILE_MANIFEST.json` gives the SHA-256 and byte size of every other ZIP member.
The ZIP checksum also covers the manifest. Follow [the reproduction guide](REPRODUCING.md)
using the code in [Draft PR #2](https://github.com/y0unglewis/japanese-vocabulary-database/pull/2).
"""


def validate_projected_rows(directory: Path, summary: dict) -> None:
    if summary.get("shareable_projection") is not True:
        raise ValueError("Use the shareable build to create a handoff ZIP")
    reconciliation = json.loads((directory / "row-reconciliation.json").read_bytes())
    expected_ids = {row["row_id"] for row in reconciliation if row["disposition"] == "staged"}
    ids = set()
    for level in ACTIVE_LEVELS:
        for row in json.loads((directory / "staging" / f"{level.lower()}.json").read_bytes()):
            if ("raw" in row or row["level"] != level or row["row_id"] in ids
                    or not has_licensed_projection(row)):
                raise ValueError(f"Ineligible or duplicate row in staged {level}")
            ids.add(row["row_id"])
            for example in row["examples"] or []:
                if example.get("license_status") != "verified" or not example["ja"] or not example["en"]:
                    raise ValueError("Unverified example in licensed projection")
                for language in ("japanese", "english"):
                    proof = example["source"][language]
                    link = SENTENCE_URL.fullmatch(proof["url"])
                    if (not link or int(link[1]) != proof["id"] or not proof.get("attribution")
                            or LICENSE_URLS.get(proof["license"]) != proof["license_url"]):
                        raise ValueError("Incomplete sentence attribution in licensed projection")
    if ids != expected_ids or len(reconciliation) != summary["rows_reconciled"]:
        raise ValueError("Projection rows do not match the reconciliation report")


def bundle_entries(audit_dir: Path, repository: Path) -> dict[str, bytes]:
    summary_file = audit_dir / "summary.json"
    validate_projected_rows(audit_dir, json.loads(summary_file.read_bytes()))
    files = {path: (repository / path).read_bytes() for path in REPO_FILES}
    files["README.md"] = HANDOFF_README.encode("utf-8")
    files["reports/coverage/phase-2-summary.json"] = summary_file.read_bytes()
    for name in (*[f"{stem}.{extension}" for stem in REPORT_PAIRS for extension in ("json", "csv")],
                 "exam-evidence.json", "licensed-coverage.json"):
        files[f"reports/coverage/{name}"] = (audit_dir / name).read_bytes()
    for level in ACTIVE_LEVELS:
        path = f"staging/{level.lower()}.json"
        files[path] = (audit_dir / path).read_bytes()
    return files


def member_manifest(files: dict[str, bytes]) -> dict:
    return {"schema_version": 1, "hash_algorithm": "SHA-256", "files": [
        {"path": name, "bytes": len(contents), "sha256": sha256(contents).hexdigest()}
        for name, contents in sorted(files.items())
    ]}


def verify_bundle(path: Path) -> dict:
    with ZipFile(path) as archive:
        if (bad_member := archive.testzip()) is not None:
            raise ValueError(f"Corrupt ZIP member: {bad_member}")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP member names")
        expected = json.loads(archive.read(FILE_MANIFEST))
        identity = member_manifest({name: archive.read(name) for name in names if name != FILE_MANIFEST})
        if identity != expected:
            raise ValueError("ZIP content differs from FILE_MANIFEST.json")
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return {"file": path.name, "bytes": path.stat().st_size, "members": len(names), "sha256": digest}


def write_verified_zip(files: dict[str, bytes], output: Path) -> dict:
    if output.exists():
        raise FileExistsError(output)
    if FILE_MANIFEST in files:
        raise ValueError("The file manifest is produced by the ZIP writer")
    files = {**files, FILE_MANIFEST: (json.dumps(member_manifest(files), indent=2) + "\n").encode("utf-8")}
    output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=output.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        with ZipFile(temporary, "w") as archive:
            for name, contents in sorted(files.items()):
                info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, contents, compress_type=ZIP_DEFLATED, compresslevel=9)
        report = verify_bundle(temporary)
        output.hardlink_to(temporary)
        return {**report, "file": output.name}
    finally:
        temporary.unlink()


def write_bundle(audit_dir: Path, output: Path, repository: Path = ROOT) -> dict:
    return write_verified_zip(bundle_entries(audit_dir, repository), output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    operation = parser.add_mutually_exclusive_group(required=True)
    operation.add_argument("--audit-dir", type=Path)
    operation.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        report = verify_bundle(args.archive) if args.verify else write_bundle(args.audit_dir, args.archive)
    except (BadZipFile, OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Audit ZIP check failed: {error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
