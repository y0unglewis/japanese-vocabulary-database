"""Measure candidate overlap while preserving every source row."""

from collections import Counter, defaultdict
import json

from scripts.collect_bebop import ACTIVE_LEVELS
from scripts.exam_evidence import bucket_exam_metrics
from scripts.vocabulary_rows import fold_reading, is_kana_reading, normalize_text, stable_id


BEBOP = "bebop-extension"
BASELINES = ("openjlpt", "open-anki-jlpt")
SOURCES = (*BASELINES, BEBOP)
SHAREABLE = {"openjlpt", BEBOP}


def staging_disposition(row: dict) -> tuple[str, str]:
    reference = row["provenance"]
    source_id = reference["source_id"]
    if row["level"] not in ACTIVE_LEVELS:
        return "cross-level-comparison-only", "level_outside_active_staging"
    if row["status"] != "valid":
        return "unresolved", "source_row_requires_validation"
    if reference.get("admission_status") == "comparison-only":
        return "comparison-only", "source_licensed_for_comparison_only"
    if reference.get("admission_status") != "staging" or source_id not in SHAREABLE:
        return "admission-blocked", "source_not_approved_for_staging"
    if source_id == BEBOP and not reference.get("website_urls"):
        return "corroboration-pending", "bebop_website_corroboration_missing"
    return "staged", "eligible_for_licensed_projection"


def has_licensed_projection(row: dict) -> bool:
    return staging_disposition(row)[0] == "staged"


def missing_fields(row: dict) -> list[str]:
    fields = [field for field in ("expression", "reading", "en_glosses", "pos", "jmdict") if not row[field]]
    examples = row["examples"] or []
    if not any(example["ja"] for example in examples):
        fields.append("example_ja")
    if not any(example["ja"] and example["en"] for example in examples):
        fields.append("paired_example_en")
    return fields


def input_index(rows: list[dict]) -> dict:
    by_key = defaultdict(list)
    by_dictionary = defaultdict(list)
    by_original_id = defaultdict(list)
    by_bucket = defaultdict(list)
    for row in rows:
        source_id = row["provenance"]["source_id"]
        by_bucket[(source_id, row["level"])].append(row)
        if row["source_record_id"]:
            by_original_id[row["source_record_id"]].append(row)
        if row["comparison_key"]:
            by_key[row["comparison_key"]].append(row)
            if row["jmdict"]:
                by_dictionary[row["jmdict"]["entry_id"]].append(row)
    return {"by_key": by_key, "by_dictionary": by_dictionary,
            "by_original_id": by_original_id, "by_bucket": by_bucket}


def report_row_ref(row: dict) -> dict:
    reference = row["provenance"]
    return {"row_id": row["row_id"], "source_id": reference["source_id"], "level": row["level"],
            "path": reference["path"], "row_number": reference["row_number"]}


def comparison_group(method: str, key, rows: list[dict]) -> dict:
    references = sorted((report_row_ref(row) for row in rows), key=lambda item: item["row_id"])
    levels = sorted({row["level"] for row in rows})
    dictionaries = sorted({row["jmdict"]["entry_id"] for row in rows if row["jmdict"]})
    senses = {row["jmdict"]["sense_index"] for row in rows if row["jmdict"] and row["jmdict"]["sense_index"]}
    can_show_key = any(has_licensed_projection(row) for row in rows)
    return {"group_id": stable_id(method, json.dumps(key, ensure_ascii=False)), "method": method,
            "key": key if can_show_key else None, "levels": levels, "row_refs": references,
            "row_count": len(rows), "source_ids": sorted({item["source_id"] for item in references}),
            "jmdict_ids": dictionaries,
            "different_glosses": len({tuple(row["en_glosses"] or []) for row in rows}) > 1,
            "different_dictionary_sense_indices": len(dictionaries) == 1 and len(senses) > 1}


def candidate_reports(index: dict) -> tuple[list[dict], list[dict]]:
    exact = index["by_key"]
    aliases = defaultdict(dict)
    kana_spellings = defaultdict(list)
    duplicate_reports, conflicts = [], []
    for key, rows in exact.items():
        expression, reading = key
        folded_expression = fold_reading(expression)
        if is_kana_reading(folded_expression):
            kana_spellings[(folded_expression, reading)].extend(rows)
        for row in rows:
            for form in row["other_forms"] or []:
                alias_key = (normalize_text(form), reading)
                if alias_key != key and alias_key in exact:
                    aliases[alias_key][row["row_id"]] = row
                    aliases[alias_key].update((match["row_id"], match) for match in exact[alias_key])
    candidate_groups = {
        "same_expression_and_reading": exact,
        "source_alternate_spelling": {key: list(rows.values()) for key, rows in aliases.items()},
        "kana_script_variant": kana_spellings,
        "shared_jmdict_entry": index["by_dictionary"],
        "repeated_source_id": index["by_original_id"],
    }
    for method, groups in candidate_groups.items():
        for key, rows in groups.items():
            if len(rows) < 2 or not any(row["level"] in ACTIVE_LEVELS for row in rows):
                continue
            if method in {"kana_script_variant", "shared_jmdict_entry"} and len({
                row["comparison_key"] for row in rows
            }) == 1:
                continue
            group = comparison_group(method, key, rows)
            duplicate_reports.append(group)
            if len(group["levels"]) > 1:
                conflicts.append(group)
            for row in rows:
                if method not in row["issues"]:
                    row["issues"].append(method)
                row["review_status"] = "needs_review"
    return duplicate_reports, conflicts


def row_audit(rows: list[dict], index: dict) -> tuple[list[dict], list[dict]]:
    reconciliation, missing = [], []
    for row in rows:
        disposition, reason = staging_disposition(row)
        entry = {**report_row_ref(row), "status": row["status"], "disposition": disposition,
                 "disposition_reason": reason, "reading_validation": row["reading_validation"],
                 "issues": row["issues"], "review_status": row["review_status"]}
        reconciliation.append(entry)
        if row["level"] in ACTIVE_LEVELS and (fields := missing_fields(row)):
            missing.append({**report_row_ref(row), "missing_fields": fields})
    if len(reconciliation) != len({row["row_id"] for row in reconciliation}):
        raise ValueError("Source row accounting contains duplicate locators")
    for bucket, entries in index["by_bucket"].items():
        if any(entry["status"] not in {"valid", "unresolved"} for entry in entries):
            raise ValueError(f"Unexpected validation state for {bucket}")
    return reconciliation, missing


def bucket_metrics(index: dict, source: str, level: str) -> dict:
    rows = index["by_bucket"][(source, level)]
    keys = {row["comparison_key"] for row in rows if row["comparison_key"]}
    other_sources = set(SOURCES) - {source}
    shared = sum(any(peer["level"] == level and peer["provenance"]["source_id"] in other_sources
                     for peer in index["by_key"][key]) for key in keys)
    conflicts = sum(len({peer["level"] for peer in index["by_key"][key]}) > 1 for key in keys)
    missing = Counter(field for row in rows for field in missing_fields(row))
    attested_keys, evidence = bucket_exam_metrics(rows, level)
    matched_rows = sum(row["comparison_key"] is not None for row in rows)
    return {
        "level": level, "source": source, "input_rows": len(rows),
        "valid_rows": sum(row["status"] == "valid" for row in rows),
        "unresolved_rows": sum(row["status"] == "unresolved" for row in rows),
        "distinct_source_ids": len({row["source_record_id"] for row in rows if row["source_record_id"]}),
        "distinct_expression_reading_keys": len(keys), "rows_without_key": len(rows) - matched_rows,
        "candidate_duplicate_rows": matched_rows - len(keys), "source_only_keys_at_level": len(keys) - shared,
        "shared_keys_at_level": shared, "exact_level_conflict_keys": conflicts,
        "missing_expression": missing["expression"], "missing_reading": missing["reading"],
        "missing_en_glosses": missing["en_glosses"], "missing_pos": missing["pos"],
        "missing_example_ja": missing["example_ja"], "missing_paired_example_en": missing["paired_example_en"],
        "missing_jmdict": missing["jmdict"], "needs_manual_review": sum(row["review_status"] == "needs_review" for row in rows),
        "official_attested_keys_in_observations": attested_keys, "official_evidence_by_kind": evidence,
    }


def bebop_additions(index: dict, candidates: list[dict]) -> tuple[list[dict], list[dict], int]:
    baseline_keys = {key for key, rows in index["by_key"].items()
                     if any(row["provenance"]["source_id"] in BASELINES for row in rows)}
    summaries, leads = [], []
    all_incremental = set()
    near_baseline = defaultdict(set)
    for candidate in candidates:
        if candidate["method"] in {"source_alternate_spelling", "kana_script_variant", "shared_jmdict_entry"} and any(
            source in BASELINES for source in candidate["source_ids"]
        ):
            for ref in candidate["row_refs"]:
                if ref["source_id"] == BEBOP:
                    near_baseline[ref["row_id"]].add(candidate["method"])
    for level in ACTIVE_LEVELS:
        bebop_by_key = defaultdict(list)
        for row in index["by_bucket"][(BEBOP, level)]:
            if row["comparison_key"]:
                bebop_by_key[row["comparison_key"]].append(row)
        level_baseline = {row["comparison_key"] for source in BASELINES for row in index["by_bucket"][(source, level)]
                          if row["comparison_key"]}
        new_in_level = set(bebop_by_key) - level_baseline
        new_in_all_levels = set(bebop_by_key) - baseline_keys
        all_incremental.update(new_in_all_levels)
        possible_variants = 0
        for key in sorted(new_in_all_levels):
            row_ids = [row["row_id"] for row in bebop_by_key[key]]
            related_methods = sorted({method for row_id in row_ids for method in near_baseline[row_id]})
            possible_variants += bool(related_methods)
            leads.append({"level": level, "expression": key[0], "reading": key[1],
                          "bebop_row_ids": row_ids, "possible_baseline_relation": related_methods})
        summaries.append({"level": level, "bebop_distinct_keys": len(bebop_by_key),
                          "absent_from_both_at_same_level": len(new_in_level),
                          "absent_from_both_across_n5_to_n1": len(new_in_all_levels),
                          "present_at_other_baseline_levels_only": len(new_in_level - new_in_all_levels),
                          "possible_baseline_relations_among_candidates": possible_variants})
    return summaries, leads, len(all_incremental)
