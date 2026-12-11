"""Build the reviewed N3 beta slice and its durable checkpoint from the pinned handoffs."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build_coverage import write_json
from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_anki import read_tsv
from scripts.n3_beta_enrichment import curate
from scripts.n3_beta_evidence import GROUP_ORDER, adjudication_records, evidence_checkpoints
from scripts.n3_beta_held import build_held_audit, form_keys, pinned_dictionary
from scripts.n3_beta_inputs import read_baseline, read_predecessor
from scripts.n3_beta_reports import (compare_level_fronts, decision_for, make_sense_queue, recovery_dispositions,
                                    sort_card, source_dispositions, summarize)
from scripts.n3_collisions import inventory_collisions, prototype_fronts
from scripts.n3_prototype import export_tsv


BETA_TSV = "Ocean_Ember_N3_Beta.tsv"
APKG_INPUT_TSV = "Ocean_Ember_N3_Beta_Fresh.tsv"


def json_lines(path: Path, rows: list) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def verify_resume(previous: dict, current: dict) -> None:
    accepted_versions = {current["version"], current.get("predecessor_beta", {}).get("version")}
    if previous["version"] not in accepted_versions or previous["input_sha256"] != current["input_sha256"]:
        raise ValueError("Cannot resume from a different canonical input or version")
    if previous["version"] == current["version"] and previous.get("predecessor_beta") != current.get("predecessor_beta"):
        raise ValueError("Cannot resume from a different beta predecessor")
    if current["batches"][:len(previous["batches"])] != previous["batches"]:
        raise ValueError("Resume would skip or overwrite a recorded batch")


def verify_export(path: Path, baseline_tsv: Path, approved: list) -> None:
    base_headers, base = read_tsv(baseline_tsv)
    current_headers, current = read_tsv(path)
    current_rows = {row[0]: row for row in current}
    if current_headers != base_headers or len(current_rows) != len(current):
        raise ValueError("Beta TSV changed the note model, field mapping or GUID uniqueness")
    if any(current_rows.get(row[0]) != row for row in base):
        raise ValueError("The owner-approved prototype's TSV record changed")
    if set(current_rows) != {item["anki_guid"] for item in approved}:
        raise ValueError("TSV GUIDs differ from the admitted beta senses")


def export_update_tsv(tagged: Path, output: Path) -> None:
    """Leave existing note tags unmapped, like persistent local preference fields."""
    headers, rows = read_tsv(tagged)
    with output.open("w", encoding="utf-8", newline="") as stream:
        for line in headers:
            if not line.startswith("#tags column:"):
                stream.write(line.rstrip("\n").removesuffix("\tTags") + "\n")
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(row[:-1] for row in rows)


def add_recovery_assessments(curation: Path, recovery: list, annotations: list) -> None:
    reviews = load_json(curation / "recovery-assessments.json")
    for group, items, id_field in (("held_pairs", [item for item in recovery if item["disposition"] == "held"], "pair_id"),
                                   ("annotations", annotations, "row_id")):
        if set(reviews[group]) != {item[id_field] for item in items}:
            raise ValueError(f"Recovery assessments do not reconcile for {group}")
        for item in items:
            item["held_evidence_review"] = reviews[group][item[id_field]]


def build(output: Path, baseline: dict, curation: Path, baseline_tsv: Path, previous: dict | None,
          predecessor: dict) -> dict:
    from jsonschema import Draft202012Validator

    cards, holds, batches, hold_history, adjudications = curate(curation, baseline, predecessor)
    entries = baseline["entries"]
    senses = baseline["by_sense"]
    for sense in senses.values():
        sense["enrichment"] = decision_for(sense, cards, holds)
        judgment = adjudications.get(sense["sense_id"], {})
        if judgment.get("outcome") == "resolved_to_existing":
            sense["enrichment"] = {"status": "resolved_to_existing", "batch": judgment["batch"],
                                   "reason": judgment["reason"], "association": judgment["association"]}
        if sense["enrichment"]["status"] == "eligible_beta":
            sense["vi_glosses"] = [sense["enrichment"]["meanings"]["vi"]]
        if (sense["exam_evidence"] != {"official_exam": None, "official_sample": None}
                or sense["priority"] not in {"P3", "P4", None}):
            raise ValueError("Beta unexpectedly changed the scope of verified ranking")
    validator = Draft202012Validator(load_json(ROOT / "schemas/n3-enriched.schema.json"))
    for entry in entries:
        validator.validate(entry)

    approved = sorted((cards[identifier] for identifier, sense in senses.items()
                       if sense["enrichment"]["status"] == "eligible_beta"), key=sort_card)
    collision_groups = inventory_collisions(entries)
    front_audit = prototype_fronts(approved)
    cross_level = compare_level_fronts(approved, baseline)
    conflict_ids = {item["sense_id"] for item in baseline["conflicts"]}
    queue = make_sense_queue(entries, collision_groups, conflict_ids)
    rows, fragments = source_dispositions(baseline, senses)
    held_records, adjudication_summary = adjudication_records(baseline, predecessor, adjudications)
    still_held = [row for row in held_records if row["outcome"] == "still_held"]
    remaining_individual = [row for row in still_held if row["method"] == "evidence_comparison_only"]
    for batch in batches:
        selected = [item for item in approved if item["batch"] == batch["batch"]]
        deferred = hold_history.get(batch["batch"], {})
        batch.update({
            "ai_reviewed_exportable": len(selected), "human_reviewed": 0,
            "entries": len({item["entry_id"] for item in selected}),
            "new_identities": 0, "retired_identities": 0, "original_examples": len(selected), "source_examples": 0,
            "level_conflicts": sum(item["sense_id"] in conflict_ids for item in selected),
            "priority": dict(Counter(item["priority"] or "unknown" for item in selected)),
            "held_reasons": [{"sense_id": identifier, "reason": deferred[identifier]}
                             for identifier in sorted(deferred, key=lambda key: sort_card(senses[key]))],
        })
    summary = {
        "version": baseline["pin"]["version"], "phase3_input": baseline["bundle"],
        "predecessor_beta": predecessor["archive"], "predecessor_notes_preserved": predecessor["notes"],
        "baseline": baseline["counts"], "baseline_gloss_fields": baseline["original_gloss_fields"],
        **summarize(approved, queue, rows, cross_level),
        "identity": {"entries_unchanged": len(entries), "senses_and_guids_unchanged": len(senses), "new": 0,
                     "retired": 0, "aliased": 0, "moved": 0, "prototype_guids_preserved": len(baseline["prototype"])},
        "official_exam_attestation": None, "official_sample_attestation": None, "ranking": baseline["rank_scope"],
        "desktop_prototype": baseline["pin"]["owner_desktop_prototype"],
        "desktop_tts_playback": baseline["pin"]["desktop_tts_playback"],
        "batches": batches,
        "held_adjudication": adjudication_summary,
        "licensed_front_inventory": {name: len(groups) for name, groups in collision_groups.items()},
        "beta_groups_requiring_cues": {name: len(groups) for name, groups in front_audit["surface_groups_requiring_cues"].items()},
        "beta_redundant_kana_suppressed": len(front_audit["redundant_kana_suppressed"]),
    }
    remaining = [item for item in queue if item["status"] == "queued_bilingual"]
    checkpoint = {"version": summary["version"], "input_sha256": baseline["bundle"]["sha256"],
                  "predecessor_beta": predecessor["archive"], "batches": batches,
                  "next_batch": f"batch-{int(batches[-1]['batch'].split('-')[-1]) + 1:02}",
                  "sense_decisions": "reports/sense-queue.jsonl",
                  "next_stage": "bilingual_enrichment" if remaining else "held_evidence_review",
                  "next_sense_id": remaining[0]["sense_id"] if remaining else None,
                  "next_by_priority": dict(Counter(item["priority"] or "unknown" for item in remaining)),
                  "held_adjudication": {"path": "reports/held-adjudication.jsonl", "baseline_held": len(held_records),
                                        **evidence_checkpoints(held_records, predecessor),
                                        "next_individual_sense_id": min(remaining_individual, key=lambda row: (
                                            GROUP_ORDER.index(row["queue"]), sort_card(senses[row["sense_id"]])
                                        ))["sense_id"] if remaining_individual else None,
                                        "outstanding_by_queue": dict(Counter(row["queue"] for row in remaining_individual))}}
    verify_resume(predecessor["checkpoint"], checkpoint)
    if previous is not None:
        verify_resume(previous, checkpoint)

    canonical, reports, prototype = (output / name for name in ("canonical", "reports", "anki"))
    for directory in (canonical, reports, prototype):
        directory.mkdir()
    write_json(canonical / "n3-enriched.json", entries)
    (canonical / "identity-registry.json").write_bytes(baseline["registry_bytes"])
    json_lines(canonical / "enriched-beta-senses.jsonl", [{"entry_id": item["entry_id"], "sense_id": item["sense_id"],
                "anki_guid": item["anki_guid"], **senses[item["sense_id"]]["enrichment"]} for item in approved])
    if not predecessor["enriched_rows"] <= set((canonical / "enriched-beta-senses.jsonl").read_bytes().splitlines()):
        raise ValueError("An accepted predecessor canonical enriched row changed")
    write_json(reports / "checkpoint.json", checkpoint)
    json_lines(reports / "sense-queue.jsonl", queue)
    json_lines(reports / "held-senses.jsonl", [item for item in queue if item["status"].startswith("held_")])
    json_lines(reports / "held-adjudication.jsonl", held_records)
    json_lines(reports / "held-evidence-backlog.jsonl", still_held)
    json_lines(reports / "cross-level-handoff.jsonl",
               [row for row in held_records if row["outcome"] == "supported_other_level_candidate"])
    json_lines(reports / "identity-associations.jsonl",
               [row["assessment"]["association"] for row in held_records if row["outcome"] == "resolved_to_existing"])
    if not remaining:
        held_audit, held_summary = build_held_audit(baseline, curation, holds, hold_history)
        if held_summary["remaining"] != {state: count for state, count in summary["sense_dispositions"].items()
                                        if state.startswith("held_")}:
            raise ValueError("Held evidence audit does not reconcile with the active queue")
        json_lines(reports / "held-evidence-audit.jsonl", held_audit)
        summary["held_evidence_audit"] = held_summary
    json_lines(reports / "source-dispositions.jsonl", rows)
    json_lines(reports / "gloss-fragments-to-review.jsonl", fragments)
    json_lines(reports / "evidence-review-log.jsonl", [{"sense_id": item["sense_id"], "proof": senses[item["sense_id"]]["enrichment"]["proof"],
                                                      "review": item["review"]} for item in approved])
    recovery = recovery_dispositions(baseline["recovery"])
    annotations = [
        {**row, "phase4_status": ("n3_form_already_represented" if row["disposition"] == "already_represented"
                                  else "held_n3_evidence")} for row in baseline["annotations"]]
    add_recovery_assessments(curation, recovery, annotations)
    json_lines(reports / "recovery-cases.jsonl", recovery)
    json_lines(reports / "reading-annotations.jsonl", annotations)
    json_lines(reports / "level-conflicts.jsonl", [
        {**item, "phase4_status": "level_estimates_preserved", "sense_gate": senses[item["sense_id"]]["enrichment"]["status"]}
        for item in baseline["conflicts"]])
    json_lines(reports / "example-dispositions.jsonl", [
        {**item, "phase4_status": ("original_replacement_for_beta_sense" if item["sense_id"] in cards
                                  else "retained_for_review"), "used_in_beta": False} for item in baseline["examples"]])
    write_json(reports / "front-collisions.json", {"inventory": collision_groups, "beta": front_audit,
                                                  "cross_level_references": cross_level})
    tagged = prototype / APKG_INPUT_TSV
    export_tsv(tagged, approved)
    verify_export(tagged, baseline_tsv, approved)
    export_update_tsv(tagged, prototype / BETA_TSV)
    with TemporaryDirectory() as directory:
        predecessor_tsv = Path(directory) / "predecessor.tsv"
        predecessor_tsv.write_bytes(predecessor["update_tsv"])
        verify_export(prototype / BETA_TSV, predecessor_tsv, approved)
        if not set(predecessor["update_tsv"].splitlines()) <= set((prototype / BETA_TSV).read_bytes().splitlines()):
            raise ValueError("An accepted predecessor TSV row changed at the byte level")
    write_json(output / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase3", type=Path, required=True)
    parser.add_argument("--phase2", type=Path, required=True)
    parser.add_argument("--prototype-tsv", type=Path, required=True)
    parser.add_argument("--prototype-apkg", type=Path, required=True)
    parser.add_argument("--previous-beta", type=Path, required=True)
    parser.add_argument("--curation", type=Path, default=ROOT / "enrichment/n3")
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--resume-from", type=Path)
    args = parser.parse_args()
    if args.out_dir.exists():
        parser.error("choose a fresh output directory")
    baseline = read_baseline(args.phase3, args.phase2, args.prototype_tsv, args.prototype_apkg)
    predecessor = read_predecessor(args.previous_beta, baseline["pin"]["previous_beta"], baseline)
    keys = {key for sense in baseline["by_sense"].values() for key in form_keys(sense)}
    baseline["beta_dictionary"] = pinned_dictionary(baseline, keys)
    args.out_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.out_dir.parent) as directory:
        output = Path(directory)
        summary = build(output, baseline, args.curation, args.prototype_tsv,
                        load_json(args.resume_from) if args.resume_from else None, predecessor)
        output.rename(args.out_dir)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
