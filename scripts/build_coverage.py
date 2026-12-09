"""Build a deterministic local vocabulary staging area and Phase 2 reports."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from scripts.audit_sources import read_audited_archive
from scripts.bebop_extension import read_extension
from scripts.collect_bebop import ACTIVE_LEVELS, LEVELS, ROOT, inspect_cached
from scripts.coverage_metrics import (
    BASELINES, BEBOP, SOURCES, bebop_additions, bucket_metrics,
    candidate_reports, has_licensed_projection, input_index, row_audit,
)
from scripts.exam_evidence import attach_exam_evidence
from scripts.example_evidence import audit_examples, shareable_example
from scripts.licensed_coverage import audit_licensed_coverage
from scripts.support_inputs import verify_inputs
from scripts.vocabulary_rows import corroborate_website, normalized_row


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_rows(manifest: dict, raw_dir: Path, extension_path: Path, web_dir: Path):
    inputs, rows = [], []
    for source in manifest["sources"]:
        audit, archive_rows = read_audited_archive(source, raw_dir)
        inputs.append(audit)
        for level in LEVELS:
            path = source["path_pattern"].format(level=level.lower())
            for number, raw in enumerate(archive_rows[level], 1):
                reference = {
                    "source_id": source["id"], "source_version": source["version"], "level": level,
                    "commit": source["commit"], "snapshot_sha256": source["sha256"], "row_number": number,
                    "path": path, "url": f"{source['url']}/blob/{source['commit']}/{path.split('/', 1)[1]}",
                    "admission_status": source.get("status"),
                }
                rows.append(normalized_row(raw, reference))
    extension = manifest["bebop_extension"]
    packs, notices = read_extension(extension_path, extension)
    web_audit, website = inspect_cached(web_dir)
    if any(web_audit[key] != manifest["bebop_web"][key] for key in ("files", "vocabulary_projection_sha256", "counts")):
        raise ValueError("Bebop website cache differs from the pinned snapshot")
    website_comparisons, urls = corroborate_website(packs, website)
    for level, pack_rows in packs.items():
        pack = extension["packs"][level]
        for number, raw in enumerate(pack_rows, 1):
            reference = {
                "source_id": BEBOP, "source_version": extension["version"], "pack_version": pack["version"],
                "level": level, "snapshot_sha256": extension["sha256"], "member_sha256": pack["sha256"],
                "row_number": number, "path": "content/" + pack["path"], "url": extension["url"],
                "website_urls": urls.get((level, raw["id"]), []), "admission_status": extension.get("status"),
            }
            rows.append(normalized_row(raw, reference))
    inputs.append({"source": BEBOP, "sha256": extension["sha256"],
                   "counts": {level.lower(): len(entries) for level, entries in packs.items()},
                   "total": sum(map(len, packs.values()))})
    if len(rows) != sum(item["total"] for item in inputs):
        raise ValueError("Source row count differs from the number of reconciled records")
    return rows, inputs, website_comparisons, notices


def shareable_row(row: dict) -> dict | None:
    if not has_licensed_projection(row):
        return None
    shareable = {key: value for key, value in row.items() if key != "raw"}
    shareable["examples"] = [item for example in row["examples"] or [] if (item := shareable_example(example))] or None
    shareable["source_example_count"] = len(row["examples"] or [])
    shareable["held_example_count"] = shareable["source_example_count"] - len(shareable["examples"] or [])
    if row["classification"]:
        classification = row["classification"]
        fields = ("level", "sourceId", "sourceEntryId", "method")
        shareable["classification"] = {field: classification[field] for field in fields if field in classification}
        if previous := classification.get("previous"):
            shareable["classification"]["previous"] = {field: previous[field] for field in fields if field in previous}
    return shareable


def summarize_levels(index: dict) -> list[dict]:
    summaries = []
    for level in ACTIVE_LEVELS:
        by_source = {source: {row["comparison_key"] for row in index["by_bucket"][(source, level)]
                              if row["comparison_key"]} for source in SOURCES}
        base_union = set.union(*(by_source[source] for source in BASELINES))
        all_keys = set.union(*by_source.values())
        summaries.append({"level": level, "baseline_union_keys": len(base_union),
                          "combined_union_keys": len(all_keys),
                          "overlap_between_baselines": len(set.intersection(*(by_source[source] for source in BASELINES))),
                          "keys_in_multiple_sources": sum(sum(key in keys for keys in by_source.values()) > 1
                                                          for key in all_keys)})
    return summaries


def evidence_report(inventory: dict, rows: list[dict], buckets: list[dict], attached: int) -> dict:
    return {
        "status": inventory["status"], "inventory_sources": inventory["sources"],
        "attached_evidence_records_in_all_loaded_rows": attached,
        "official_exam_token_total": None, "official_sample_token_total": None,
        "distinct_administered_exam_documents_total": None,
        "by_level_and_source": [
            {"level": bucket["level"], "source": bucket["source"],
             "official_attested_keys_in_observations": bucket["official_attested_keys_in_observations"],
             "official_evidence_by_kind": bucket["official_evidence_by_kind"],
             "priority_counts": dict(sorted(Counter(row["exam_priority"] for row in rows
                if row["level"] == bucket["level"] and row["provenance"]["source_id"] == bucket["source"]
                and row["exam_priority"]).items()))}
            for bucket in buckets
        ],
    }


def write_json(path: Path, data) -> None:
    with path.open("w", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def write_report(out_dir: Path, name: str, records: list[dict], fields: tuple = ()) -> None:
    write_json(out_dir / f"{name}.json", records)
    with (out_dir / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]) if records else fields)
        writer.writeheader()
        for item in records:
            writer.writerow({key: json.dumps(value, ensure_ascii=False)
                             if isinstance(value, (tuple, list, dict)) else value for key, value in item.items()})


def build(manifest: dict, inventory: dict, raw_dir: Path, extension_path: Path,
          web_dir: Path, out_dir: Path, shareable: bool, support_dir: Path | None = None) -> dict:
    support_dir = support_dir or raw_dir / "support"
    verification_sources = manifest.get("verification_sources", {})
    input_verification = verify_inputs(support_dir, verification_sources)
    rows, inputs, website_comparisons, notices = load_rows(manifest, raw_dir, extension_path, web_dir)
    active_rows = [row for row in rows if row["level"] in ACTIVE_LEVELS]
    observations = attach_exam_evidence(active_rows, inventory)
    example_rights, example_summary = audit_examples(active_rows, support_dir, verification_sources.get("tatoeba"), notices)
    index = input_index(rows)
    candidates, conflicts = candidate_reports(index)
    reconciliation, missing = row_audit(rows, index)
    buckets = [bucket_metrics(index, source, level) for level in ACTIVE_LEVELS for source in SOURCES]
    additions, leads, unique_additions = bebop_additions(index, candidates)
    licensed_coverage, unstaged = audit_licensed_coverage(index, support_dir, verification_sources.get("jmdict"))
    licensed_ids = {row["row_id"] for row in rows if has_licensed_projection(row)}
    if shareable:
        for lead in leads:
            if not licensed_ids.intersection(lead["bebop_row_ids"]):
                lead["expression"] = lead["reading"] = None
    classification_counts = {
        level: dict(sorted(Counter(row["classification"]["sourceId"] for row in index["by_bucket"][(BEBOP, level)]
                                   if row["classification"]).items()))
        for level in ACTIVE_LEVELS
    }
    stage_counts = []
    exported_ids = []
    staging = out_dir / "staging"
    staging.mkdir()
    for level in ACTIVE_LEVELS:
        level_rows = [row for row in rows if row["level"] == level]
        to_write = ([item for row in level_rows if (item := shareable_row(row))]
                    if shareable else level_rows)
        exported_ids.extend(row["row_id"] for row in to_write)
        write_json(staging / f"{level.lower()}.json", to_write)
        stage_counts.append({"level": level, "local_rows": len(level_rows), "written_rows": len(to_write),
                             "example_pairs_in_staging": sum(len(row["examples"] or []) for row in to_write)})
    expected_ids = {row["row_id"] for row in reconciliation if row["disposition"] == "staged"} if shareable else {
        row["row_id"] for row in active_rows
    }
    if set(exported_ids) != expected_ids or len(exported_ids) != len(expected_ids):
        raise ValueError("Staging export does not reconcile to the expected source rows")
    report = evidence_report(inventory, rows, buckets, observations)
    summary = {
        "schema_version": 2, "active_levels": ACTIVE_LEVELS, "input_audits": inputs,
        "verification_input_audits": input_verification,
        "rows_reconciled": len(reconciliation), "row_dispositions": dict(Counter(row["disposition"] for row in reconciliation)),
        "source_families": {"openjlpt": "waller", "open-anki-jlpt": "waller",
                            "bebop-extension": "bebop (with Waller and JMdict input)", "bebop-web": "bebop"},
        "coverage": buckets, "level_coverage": summarize_levels(index),
        "bebop_additions": additions, "bebop_distinct_new_keys_across_active_levels": unique_additions,
        "bebop_web_corroboration": website_comparisons,
        "bebop_classification_source_counts": classification_counts,
        "duplicate_candidate_groups_by_method": dict(Counter(group["method"] for group in candidates)),
        "level_conflict_groups_by_method": dict(Counter(group["method"] for group in conflicts)),
        "reading_validation_by_level_and_source": [
            {"level": level, "source": source,
             "statuses": dict(sorted(Counter(row["reading_validation"]["status"]
                                             for row in index["by_bucket"][(source, level)]).items())),
             "affix_notation_rows": sum(row["reading_validation"]["reason"] == "affix_placeholder"
                                        for row in index["by_bucket"][(source, level)])}
            for level in LEVELS for source in SOURCES
        ],
        "licensed_coverage": licensed_coverage, "example_rights": example_summary,
        "attested_exam_evidence_status": report["status"], "staging": stage_counts, "shareable_projection": shareable,
    }
    write_json(out_dir / "summary.json", summary)
    write_report(out_dir, "coverage", buckets)
    write_report(out_dir, "coverage-by-level", summary["level_coverage"])
    write_report(out_dir, "bebop-additions", additions)
    write_report(out_dir, "bebop-addition-candidates", leads,
                 ("level", "expression", "reading", "bebop_row_ids", "possible_baseline_relation"))
    group_fields = ("group_id", "method", "key", "levels", "row_refs", "row_count", "source_ids", "jmdict_ids",
                    "different_glosses", "different_dictionary_sense_indices")
    write_report(out_dir, "duplicate-candidates", candidates, group_fields)
    write_report(out_dir, "level-conflicts", conflicts, group_fields)
    write_report(out_dir, "missing-fields", missing, ("row_id", "source_id", "level", "path", "row_number", "missing_fields"))
    write_report(out_dir, "row-reconciliation", reconciliation)
    write_report(out_dir, "licensed-coverage-by-level", licensed_coverage["by_level"])
    write_json(out_dir / "licensed-coverage.json", licensed_coverage)
    write_report(out_dir, "unstaged-candidate-pairs", unstaged,
                 ("level", "pair_id", "comparison_only", "dispositions", "row_refs",
                  "licensed_at_other_active_levels", "jmdict_candidates"))
    write_report(out_dir, "example-rights", example_rights,
                 ("row_id", "source_id", "level", "path", "row_number", "source_example_position",
                  "source_example_id", "status", "reason", "japanese_id", "english_id"))
    write_report(out_dir, "exam-evidence-by-level", report["by_level_and_source"])
    write_json(out_dir / "exam-evidence.json", report)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--bebop-extension", type=Path)
    parser.add_argument("--bebop-web-dir", type=Path)
    parser.add_argument("--support-dir", type=Path, help="directory containing pinned JMdict and Tatoeba files")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--shareable", action="store_true", help="write the rights-reviewed vocabulary projection")
    args = parser.parse_args()
    manifest = read_json(ROOT / "sources" / "manifest.json")
    inventory = read_json(ROOT / "sources" / "exam-evidence.json")
    extension = args.bebop_extension or args.raw_dir / manifest["bebop_extension"]["archive"]
    web_dir = args.bebop_web_dir or args.raw_dir / "bebop-web"
    if args.out_dir.exists():
        parser.exit(1, f"Choose an unused output directory: {args.out_dir}\n")
    args.out_dir.parent.mkdir(parents=True, exist_ok=True)
    try:
        with TemporaryDirectory(dir=args.out_dir.parent) as directory:
            temp = Path(directory)
            result = build(manifest, inventory, args.raw_dir, extension, web_dir, temp, args.shareable,
                           args.support_dir)
            temp.rename(args.out_dir)
    except (BadZipFile, OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"Coverage build failed: {error}\n")
    print(f"Reconciled {result['rows_reconciled']} source rows. Reports: {args.out_dir}")


if __name__ == "__main__":
    main()
