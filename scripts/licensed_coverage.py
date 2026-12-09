"""Report candidate pairs, licensed staging and pointers for unstaged vocabulary."""

from collections import Counter, defaultdict
import json
from pathlib import Path

from scripts.collect_bebop import ACTIVE_LEVELS
from scripts.coverage_metrics import report_row_ref, staging_disposition
from scripts.jmdict_candidates import dictionary_candidates
from scripts.vocabulary_rows import stable_id


def coverage_counts(members: dict, unresolved: list[dict], dictionary_matches: dict) -> dict:
    dispositions = {key: {staging_disposition(row)[0] for row in rows} for key, rows in members.items()}
    licensed = {key for key, states in dispositions.items() if "staged" in states}
    excluded = set(members) - licensed
    comparison = {key for key, states in dispositions.items() if states == {"comparison-only"}}
    return {
        "candidate_pairs": len(members), "licensed_staging_pairs": len(licensed),
        "comparison_only_source_pairs": len(comparison), "pairs_without_licensed_staging": len(excluded),
        "pairs_without_staging_with_jmdict_candidate": len(excluded.intersection(dictionary_matches)) if dictionary_matches is not None else None,
        "comparison_only_pairs_with_jmdict_candidate": len(comparison.intersection(dictionary_matches)) if dictionary_matches is not None else None,
        "rows_without_comparable_reading_pair": len(unresolved),
        "pairs_pending_release": len(members), "release_ready_pairs": 0,
        "canonical_lexical_entries": None, "canonical_senses": None,
    }


def audit_licensed_coverage(index: dict, support_dir: Path, pin: dict | None) -> tuple[dict, list[dict]]:
    levels = {level: defaultdict(list) for level in ACTIVE_LEVELS}
    groups = defaultdict(list)
    for key, rows in index["by_key"].items():
        for row in rows:
            if row["level"] in levels:
                levels[row["level"]][key].append(row)
                groups[key].append(row)
    unstaged = {(level, key): rows for level, members in levels.items() for key, rows in members.items()
                if all(staging_disposition(row)[0] != "staged" for row in rows)}
    unresolved = [row for (_, level), rows in index["by_bucket"].items() if level in levels
                  for row in rows if not row["comparison_key"]]
    dictionary_matches, scanned = None, None
    if pin:
        dictionary_matches, scanned = dictionary_candidates(support_dir / pin["archive"], {key for _, key in unstaged})
    queue = []
    for (level, key), rows in unstaged.items():
        dispositions = Counter(staging_disposition(row)[0] for row in rows)
        licensed_elsewhere = [other for other in ACTIVE_LEVELS if other != level and any(
            staging_disposition(row)[0] == "staged" for row in levels[other].get(key, [])
        )]
        queue.append({
            "level": level, "pair_id": stable_id("comparison-pair", json.dumps(key, ensure_ascii=False)),
            "comparison_only": set(dispositions) == {"comparison-only"},
            "dispositions": dict(sorted(dispositions.items())), "row_refs": [report_row_ref(row) for row in rows],
            "licensed_at_other_active_levels": licensed_elsewhere,
            "jmdict_candidates": dictionary_matches.get(key, []) if dictionary_matches is not None else None,
        })
    report = {
        "by_level": [{"level": level, **coverage_counts(members, [row for row in unresolved if row["level"] == level],
                                                       dictionary_matches)} for level, members in levels.items()],
        "unique_across_active_levels": coverage_counts(groups, unresolved, dictionary_matches),
        "unstaged_pair_levels_with_licensed_pair_at_other_active_level": sum(bool(row["licensed_at_other_active_levels"])
                                                                             for row in queue),
        "dictionary_audit": {"snapshot_version": pin["version"] if pin else None, "entries_scanned": scanned,
                             "distinct_pairs_searched": len({key for _, key in unstaged}) if pin else None},
    }
    return report, queue
