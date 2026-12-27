"""Verify the Phase 2 handoff and reconstruct comparison keys from pinned source locators."""

import json
from pathlib import Path
import re
from zipfile import ZipFile

from scripts.audit_sources import read_audited_archive
from scripts.collect_bebop import ACTIVE_LEVELS
from scripts.coverage_metrics import has_licensed_projection
from scripts.package_audit import verify_bundle
from scripts.support_inputs import verify_file
from scripts.vocabulary_rows import normalized_row, stable_id, validate_reading, normalize_text


def pair_key(row: dict) -> tuple[str, str]:
    return tuple(row["comparison_key"])


def pair_identifier(pair: tuple[str, str]) -> str:
    return stable_id("comparison-pair", json.dumps(pair, ensure_ascii=False))


def read_handoff(path: Path, pin: dict) -> dict:
    archive_audit = verify_bundle(path)
    if archive_audit["sha256"] != pin["sha256"]:
        raise ValueError("The Phase 2 ZIP does not match the pinned remediation checksum")
    with ZipFile(path) as archive:
        def member(name):
            return json.loads(archive.read(name))

        staging = {level: member(f"staging/{level.lower()}.json") for level in ACTIVE_LEVELS}
        reconciliation = member("reports/coverage/row-reconciliation.json")
        summary = member("reports/coverage/phase-2-summary.json")
        staged = {row["row_id"] for row in reconciliation if row["disposition"] == "staged"}
        exported = [row for level, rows in staging.items() for row in rows
                    if row["level"] == level and has_licensed_projection(row) and "raw" not in row]
        if (len(reconciliation) != len({row["row_id"] for row in reconciliation})
                or len(reconciliation) != summary["rows_reconciled"]
                or {row["row_id"] for row in exported} != staged
                or len(exported) != len(staged) or len(exported) != sum(map(len, staging.values()))):
            raise ValueError("Phase 2 licensed staging and reconciliation differ")
        manifest = member("sources/manifest.json")
        queue = [row for row in member("reports/coverage/unstaged-candidate-pairs.json") if row["level"] == "N3"]
        unresolved = [row for row in reconciliation if row["level"] == "N3" and row["disposition"] == "unresolved"]
        conflicts = member("reports/coverage/level-conflicts.json")
        schema = member("schemas/staging-row.schema.json")
    n3 = staging["N3"]
    pairs = {pair_key(row) for row in n3}
    rights_examples = [example for row in n3 for example in row["examples"] or []]
    if any(example["license_status"] != "verified" for example in rights_examples):
        raise ValueError("Phase 2 staging includes an example with unresolved rights")
    example_pairs = {pair_key(row) for row in n3 if row["examples"]}
    queue_ids = {row["pair_id"] for row in queue}
    if len(queue) != len(queue_ids) or any(pair_identifier(pair) in queue_ids for pair in pairs):
        raise ValueError("Duplicate unstaged pairs in Phase 2")
    return {"archive": archive_audit, "manifest": manifest, "staging": staging, "schema": schema,
            "queue": queue, "unresolved": unresolved, "conflicts": conflicts, "summary": summary,
            "counts": {"input_rows_reconciled": len(reconciliation), "n3_licensed_rows": len(n3),
                       "n3_licensed_pairs": len(pairs), "n3_comparable_pairs": len(pairs) + len(queue),
                       "n3_unstaged_pairs": len(queue), "n3_with_jmdict_pointers": sum(bool(row["jmdict_candidates"]) for row in queue),
                       "n3_unresolved_source_rows": len(unresolved), "rights_verified_examples": len(rights_examples),
                       "pairs_without_rights_verified_example": len(pairs - example_pairs)}}


def read_comparison_rows(handoff: dict, directory: Path | None) -> tuple[dict, dict | None]:
    pin = next(source for source in handoff["manifest"]["sources"] if source["id"] == "open-anki-jlpt")
    if directory is None or not (directory / pin["archive"]).is_file():
        return {}, None
    audit, rows = read_audited_archive(pin, directory)
    reconciled = {}
    for index, raw in enumerate(rows["N3"], 1):
        reference = {"source_id": pin["id"], "level": "N3", "row_number": index,
                     "path": pin["path_pattern"].format(level="n3"), "admission_status": "comparison-only"}
        row = normalized_row(raw, reference)
        reconciled[row["row_id"]] = {"key": row["comparison_key"], "form": row["expression"], "kana": row["reading"]}
    return reconciled, audit


def comparison_pair(record: dict, comparison: dict) -> tuple[str, str] | None:
    if not comparison:
        return None
    keys = {comparison[ref["row_id"]]["key"] for ref in record["row_refs"]}
    if len(keys) != 1 or None in keys or pair_identifier(next(iter(keys))) != record["pair_id"]:
        raise ValueError(f"Comparison locator disagrees with Phase 2 pair {record['pair_id']}")
    return next(iter(keys))


def detached_annotation(record: dict) -> tuple[str, str] | None:
    """Propose only a duplicated, terminal interjection annotation for corroboration."""
    if match := re.fullmatch(r"(.+?)\s*\(かん\)", record["form"] or ""):
        if kana := re.fullmatch(r"(.+?)\s*\(かん\)", record["kana"] or ""):
            verification, key = validate_reading(kana[1].strip())
            if verification["status"] == "valid":
                return normalize_text(match[1]), key
    return None


def verify_jmdict(handoff: dict, path: Path | None) -> dict | None:
    if path is None or not path.is_file():
        return None
    source = handoff["manifest"]["verification_sources"]["jmdict"]
    pin = source["files"][source["archive"]]
    verify_file(path, pin)
    return {**pin, "version": source["version"], "license": source["license"], "license_url": source["license_url"],
            "attribution": source["attribution"]}
