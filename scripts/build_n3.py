"""Build canonical N3 staging, review reports and the 50-note prototype."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build_coverage import write_json, write_report
from scripts.collect_bebop import ROOT
from scripts.n3_canonical import build_canonical
from scripts.n3_collisions import inventory_collisions, prototype_fronts
from scripts.n3_dictionary import audit_dictionary
from scripts.n3_frequency import frequencies
from scripts.n3_identity import Registry
from scripts.n3_inputs import pair_key, read_comparison_rows, read_handoff, verify_jmdict
from scripts.n3_prototype import export_tsv, make_prototype
from scripts.n3_recovery import recover_pairs, recovery_targets
from scripts.n3_transitions import identity_report, read_baseline
from scripts.vocabulary_rows import fold_reading


def load_json(path: Path):
    return json.loads(path.read_bytes())


def duplicate_report(source_rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for item in source_rows:
        groups[item["comparison_pair_id"]].append(item)
    report = []
    for pair, rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        senses = sorted({row["sense_id"] for row in rows})
        if any(row["disposition"] != "dictionary_sense_attached" for row in rows):
            action = "review_unresolved_source_sense"
        elif len(senses) == 1:
            action = "combined_corroborated_sense"
        else:
            action = "preserved_distinct_senses"
        report.append({"pair_id": pair, "row_ids": sorted(row["row_id"] for row in rows),
                       "sense_ids": senses, "disposition": action})
    return report


def project(inputs: dict, comparison_dir: Path | None, dictionary_path: Path | None, frequency_path: Path | None,
            config: dict, corrections: dict, previous: dict | None) -> dict:
    comparison, comparison_audit = read_comparison_rows(inputs, comparison_dir)
    jmdict = verify_jmdict(inputs, dictionary_path)
    stage = inputs["staging"]["N3"]
    targets = {pair_key(row) for row in stage}
    dictionary, scanned = audit_dictionary(dictionary_path if jmdict else None,
                                           targets | recovery_targets(inputs, comparison))
    corpus, corpus_audit = frequencies(frequency_path, config["wordfreq"], {form for form, _ in targets})
    recovery, annotations, candidates = recover_pairs(inputs, comparison, dictionary, jmdict is not None)
    if len(recovery) != len(inputs["queue"]) or len(annotations) != len(inputs["unresolved"]):
        raise ValueError("Recovery and reading-annotation queues did not reconcile")
    entries, registry, source_rows, examples, conflicts = build_canonical(
        inputs, dictionary, candidates, corrections if jmdict else {}, jmdict["version"] if jmdict else "unavailable", corpus, previous
    )
    senses = [sense for entry in entries for sense in entry["senses"]]
    licensed_senses = [sense for sense in senses if sense["n3_evidence_status"] == "licensed_source"]
    duplicates = duplicate_report(source_rows)
    summary = {
        "schema_version": 1, "handoff_version": config["handoff_version"], "scope": "N3",
        "input_sha256": inputs["archive"]["sha256"], "input_counts": inputs["counts"],
        "comparison_snapshot": comparison_audit, "dictionary_snapshot": jmdict, "dictionary_entries_scanned": scanned,
        "frequency_snapshot": corpus_audit, "official_exam_attestation": None, "official_sample_attestation": None,
        "canonical_entries": len(entries), "canonical_senses": len(senses),
        "licensed_n3_entries": len({sense["entry_id"] for sense in licensed_senses}),
        "licensed_n3_senses": len(licensed_senses), "recovery_only_senses_pending_level": len(senses) - len(licensed_senses),
        "source_rows_by_disposition": dict(sorted(Counter(item["disposition"] for item in source_rows).items())),
        "example_screen_by_disposition": dict(sorted(Counter(item["status"] for item in examples).items())),
        "recovery_pairs_by_disposition": dict(sorted(Counter(item["disposition"] for item in recovery).items())),
        "annotation_rows_by_disposition": dict(sorted(Counter(item["disposition"] for item in annotations).items())),
        "duplicate_pairs_by_disposition": dict(sorted(Counter(item["disposition"] for item in duplicates).items())),
        "level_conflict_senses": len(conflicts), "licensed_senses_with_frequency": sum(bool(item["frequency"]) for item in licensed_senses),
        "licensed_senses_by_priority": dict(sorted(Counter(item["priority"] or "unknown" for item in licensed_senses).items())),
        "release_ready": False,
    }
    return {"entries": entries, "registry": registry, "summary": summary, "source_rows": source_rows,
            "reports": {"recovery-pairs": recovery, "reading-annotations": annotations,
                        "source-sense-adjudication": source_rows, "example-semantic-screen": examples,
                        "duplicate-adjudication": duplicates, "level-conflicts": conflicts}}


def write_build(output: Path, result: dict, seed: Path, review: Path, baseline: dict | None) -> None:
    canonical, reports, prototype = (output / name for name in ("canonical", "reports", "prototype"))
    for directory in (canonical, reports, prototype):
        directory.mkdir()
    cards = make_prototype(seed, review, result["entries"], result["source_rows"])
    inventory = inventory_collisions(result["entries"])
    ambiguous_writings = {group["key"] for group in inventory["ambiguous_expressions"]}
    ambiguous_readings = {group["key"] for group in inventory["ambiguous_readings"]}
    for card in cards:
        if (card["Expression"] in ambiguous_writings or fold_reading(card["Reading"]) in ambiguous_readings) and not card["ContextCue"]:
            raise ValueError(f"A prototype note with multiple licensed sense candidates needs a cue: {card['Expression']}")
    fronts = prototype_fronts(cards)
    write_json(reports / "front-collisions.json", {"inventory": inventory, "prototype": fronts})
    if baseline:
        write_json(reports / "identity-transitions.json", identity_report(baseline, result["registry"], cards))
        (canonical / "identity-registry-v0.1.0.json").write_bytes(baseline["registry_bytes"])
    write_json(canonical / "n3.json", result["entries"])
    write_json(canonical / "identity-registry.json", result["registry"])
    for name, rows in result["reports"].items():
        # Recovery reports have extra evidence only on particular dispositions.
        fields = list(dict.fromkeys(key for row in rows for key in row))
        uniform = [{key: row.get(key) for key in fields} for row in rows]
        write_report(reports, name, uniform, tuple(fields))
    write_json(prototype / "n3-prototype.json", cards)
    export_tsv(prototype / "Ocean_Ember_N3_Prototype.tsv", cards)
    gloss_parts = Counter()
    for row in result["source_rows"]:
        gloss_parts.update(row["gloss_parts"])
    write_json(output / "summary.json", {**result["summary"], "prototype_notes": len(cards),
                                         "original_gloss_part_counts": dict(sorted(gloss_parts.items())),
                                         "inventory_collision_counts": {key: len(groups) for key, groups in inventory.items()},
                                         "prototype_front_collision_counts": {key: len(groups) for key, groups in
                                                                              fronts["surface_groups_requiring_cues"].items()},
                                         "prototype_redundant_kana_suppressed": len(fronts["redundant_kana_suppressed"]),
                                         "previous_handoff": baseline["pin"] if baseline else None,
                                         "prototype_by_priority": dict(sorted(Counter(card["priority"] or "unknown" for card in cards).items()))})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--comparison-dir", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--jmdict", type=Path, default=ROOT / "data/raw/support/JMdict_e.gz")
    parser.add_argument("--wordfreq", type=Path, default=ROOT / "data/raw/support/large_ja.msgpack.gz")
    parser.add_argument("--previous-identity", type=Path)
    parser.add_argument("--previous-handoff", type=Path)
    parser.add_argument("--migration-plan", type=Path)
    args = parser.parse_args()
    if args.out_dir.exists():
        parser.exit(1, f"Choose an unused output directory: {args.out_dir}\n")
    config = load_json(ROOT / "sources/phase3-n3.json")
    inputs = read_handoff(args.input, config["remediation_zip"])
    baseline = read_baseline(args.previous_handoff, config["previous_handoff"]) if args.previous_handoff else None
    previous = load_json(args.previous_identity) if args.previous_identity else baseline["registry"] if baseline else None
    if args.migration_plan:
        if previous is None:
            parser.error("an identity migration requires a previous registry")
        registry = Registry(previous)
        for decision in load_json(args.migration_plan):
            registry.migrate(decision)
        previous = registry.data
    result = project(inputs, args.comparison_dir, args.jmdict, args.wordfreq, config,
                     load_json(ROOT / "sources/n3-corrections.json"), previous)
    args.out_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out_dir.parent) as directory:
        output = Path(directory)
        write_build(output, result, ROOT / "prototypes/n3/ai-reviewed-seed.tsv",
                    ROOT / "prototypes/n3/sense-review.tsv", baseline)
        output.rename(args.out_dir)
    print(json.dumps(load_json(args.out_dir / "summary.json"), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
