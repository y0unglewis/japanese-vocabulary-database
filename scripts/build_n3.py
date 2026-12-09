"""Build canonical N3 staging, review reports and the 50-note prototype."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build_coverage import write_json, write_report
from scripts.collect_bebop import ROOT
from scripts.n3_canonical import build_canonical
from scripts.n3_dictionary import audit_dictionary
from scripts.n3_frequency import frequencies
from scripts.n3_inputs import pair_key, read_comparison_rows, read_handoff, verify_jmdict
from scripts.n3_prototype import export_tsv, make_prototype
from scripts.n3_recovery import recover_pairs, recovery_targets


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
        if any(row["disposition"] == "source_sense_pending" for row in rows):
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


def write_build(output: Path, result: dict, seed: Path) -> None:
    canonical, reports, prototype = (output / name for name in ("canonical", "reports", "prototype"))
    for directory in (canonical, reports, prototype):
        directory.mkdir()
    cards = make_prototype(seed, result["entries"], result["source_rows"])
    write_json(canonical / "n3.json", result["entries"])
    write_json(canonical / "identity-registry.json", result["registry"])
    for name, rows in result["reports"].items():
        # Recovery reports have extra evidence only on particular dispositions.
        fields = list(dict.fromkeys(key for row in rows for key in row))
        uniform = [{key: row.get(key) for key in fields} for row in rows]
        write_report(reports, name, uniform, tuple(fields))
    write_json(prototype / "n3-prototype.json", cards)
    export_tsv(prototype / "Ocean_Ember_N3_Prototype.tsv", cards)
    write_json(output / "summary.json", {**result["summary"], "prototype_notes": len(cards),
                                         "prototype_by_priority": dict(sorted(Counter(card["priority"] or "unknown" for card in cards).items()))})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--comparison-dir", type=Path, default=ROOT / "data/raw")
    parser.add_argument("--jmdict", type=Path, default=ROOT / "data/raw/support/JMdict_e.gz")
    parser.add_argument("--wordfreq", type=Path, default=ROOT / "data/raw/support/large_ja.msgpack.gz")
    parser.add_argument("--previous-identity", type=Path)
    args = parser.parse_args()
    if args.out_dir.exists():
        parser.exit(1, f"Choose an unused output directory: {args.out_dir}\n")
    config = load_json(ROOT / "sources/phase3-n3.json")
    inputs = read_handoff(args.input, config["remediation_zip"])
    result = project(inputs, args.comparison_dir, args.jmdict, args.wordfreq, config,
                     load_json(ROOT / "sources/n3-corrections.json"),
                     load_json(args.previous_identity) if args.previous_identity else None)
    args.out_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out_dir.parent) as directory:
        output = Path(directory)
        write_build(output, result, ROOT / "prototypes/n3/ai-reviewed-seed.tsv")
        output.rename(args.out_dir)
    print(json.dumps(load_json(args.out_dir / "summary.json"), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
