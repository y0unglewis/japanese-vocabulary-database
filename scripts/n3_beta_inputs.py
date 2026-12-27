"""Verify the exact Phase 2 and Phase 3 inputs and recalculate N3 baseline counts."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_identity import Registry
from scripts.n3_inputs import pair_key, read_handoff
from scripts.package_audit import verify_bundle
from scripts.support_inputs import verify_file
from scripts.validate_n3 import validate_gloss_claims


def read_predecessor(path: Path, pin: dict, baseline: dict) -> dict:
    archive = verify_bundle(path)
    if archive["sha256"] != pin["sha256"]:
        raise ValueError("Expected the exact accepted predecessor beta ZIP")
    with ZipFile(path) as bundle:
        checkpoint = json.loads(bundle.read("reports/checkpoint.json"))
        summary = json.loads(bundle.read("summary.json"))
        if bundle.read("canonical/identity-registry.json") != baseline["registry_bytes"]:
            raise ValueError("The predecessor registry differs from the pinned canonical registry")
        update_tsv = bundle.read("anki/Ocean_Ember_N3_Beta.tsv")
        enriched = bundle.read("canonical/enriched-beta-senses.jsonl").splitlines()
        queue = [json.loads(line) for line in bundle.read("reports/sense-queue.jsonl").splitlines()]
        held_audit = [json.loads(line) for line in bundle.read("reports/held-evidence-audit.jsonl").splitlines()]
    if (checkpoint["version"], checkpoint["input_sha256"]) != (pin["version"], baseline["bundle"]["sha256"]):
        raise ValueError("The predecessor checkpoint belongs to a different beta or Phase 3 input")
    by_id = check_index(queue, lambda row: row["sense_id"], baseline["by_sense"], "Predecessor queue")
    admitted = {key for key, row in by_id.items() if row["status"] == "eligible_beta"}
    check_index(enriched, lambda line: json.loads(line)["sense_id"], admitted, "Accepted enriched rows")
    held = {key: row for key, row in by_id.items() if row["status"].startswith("held_")}
    audit = check_index([row for row in held_audit if row["sense_id"] in held],
                        lambda row: row["sense_id"], held, "Predecessor held audit")
    if len(admitted) != summary["beta_notes"] or any(audit[key]["current_status"] != row["status"] for key, row in held.items()):
        raise ValueError("The predecessor active queue and held audit differ")
    return {"archive": {**archive, "file": pin["filename"], "version": pin["version"], "commit": pin["commit"]},
            "checkpoint": checkpoint, "update_tsv": update_tsv, "enriched_rows": frozenset(enriched),
            "queue": by_id, "held_audit": audit, "notes": summary["beta_notes"]}


def check_index(rows, key, expected, label):
    index = {key(row): row for row in rows}
    if len(index) != len(rows) or set(index) != set(expected):
        raise ValueError(f"{label} does not reconcile")
    return index


def verify_examples(entries, examples, phase2):
    expected = {(row["row_id"], example["source_position"]): example for row in phase2["staging"]["N3"]
                for example in row["examples"] or []}
    locate = lambda item: (item["row_id"], item["source_example_position"])
    indexed = check_index(examples, locate, expected, "Example disposition")
    retained = {(ex["row_id"], ex["source_position"]): ex for sense in entries.values() for ex in sense["example_candidates"]}
    for key, verdict in indexed.items():
        source = expected[key]["source"]
        if (verdict["ja_id"] != source["japanese"]["id"] or verdict["en_id"] != source["english"]["id"]
                or verdict["status"] not in {"alignment_candidate", "held"}
                or (key in retained) != (verdict["status"] == "alignment_candidate")):
            raise ValueError(f"Example evidence mismatch: {key}")
        if key in retained and any(value != retained[key][field] for field, value in expected[key].items()
                                   if field != "sense_id"):
            raise ValueError(f"Licensed example provenance has changed: {key}")


def verify_recovery(recovery, annotations, phase2):
    check_index(recovery, lambda row: row["pair_id"], {row["pair_id"] for row in phase2["queue"]}, "Recovery")
    check_index(annotations, lambda row: row["row_id"], {row["row_id"] for row in phase2["unresolved"]}, "Annotations")
    admitted = {row["row_id"]: row for rows in phase2["staging"].values() for row in rows}
    for case in recovery:
        if case["disposition"] != "licensed_elsewhere":
            continue
        pairs = {tuple(values) for values in case["verified_pairs"]}
        if not case["approved_level_refs"]:
            raise ValueError("A recovery at another level has no licensed reference")
        for ref in case["approved_level_refs"]:
            original = admitted.get(ref["row_id"])
            if (not original or original["level"] == "N3" or original["level"] != ref["level"]
                    or original["provenance"]["source_id"] != ref["source_id"] or pair_key(original) not in pairs):
                raise ValueError(f"Cross-level recovery has invalid provenance: {ref['row_id']}")


def read_baseline(phase3: Path, phase2: Path, tsv: Path, apkg: Path) -> dict:
    from jsonschema import Draft202012Validator

    pin = load_json(ROOT / "sources/phase4-n3.json")
    phase3_pin = load_json(ROOT / "sources/phase3-n3.json")
    bundle = verify_bundle(phase3)
    if bundle["sha256"] != pin["phase3_bundle"]["sha256"]:
        raise ValueError("Expected the pinned Phase 3 v0.1.1 ZIP")
    bundle["file"] = pin["phase3_bundle"]["filename"]
    verify_file(tsv, pin["prototype_tsv"])
    verify_file(apkg, pin["prototype_apkg"])
    with ZipFile(apkg) as deck:
        if deck.testzip() is not None:
            raise ValueError("The prototype APKG has a corrupt member")

    old = read_handoff(phase2, phase3_pin["remediation_zip"])
    with ZipFile(phase3) as archive:
        def member(name):
            return json.loads(archive.read(name))
        if archive.read("prototype/Ocean_Ember_N3_Prototype.tsv") != tsv.read_bytes():
            raise ValueError("The standalone prototype TSV differs from the Phase 3 bundle")
        entries = member("canonical/n3.json")
        registry_bytes = archive.read("canonical/identity-registry.json")
        source_rows = member("reports/source-sense-adjudication.json")
        examples = member("reports/example-semantic-screen.json")
        recovery = member("reports/recovery-pairs.json")
        annotations = member("reports/reading-annotations.json")
        conflicts = member("reports/level-conflicts.json")
        prototype = member("prototype/n3-prototype.json")
        summary = member("summary.json")
        schema = member("schemas/n3-canonical.schema.json")
        dictionary_hash = sha256(archive.read("replay/JMdict_e.gz")).hexdigest()
        frequency_hash = sha256(archive.read("replay/large_ja.msgpack.gz")).hexdigest()
    if (dictionary_hash != summary["dictionary_snapshot"]["sha256"]
            or frequency_hash != phase3_pin["wordfreq"]["sha256"]):
        raise ValueError("Pinned replay support differs")
    schema_validator = Draft202012Validator(schema)
    for entry in entries:
        schema_validator.validate(entry)
    validator = Draft202012Validator(old["schema"])
    for rows in old["staging"].values():
        for row in rows:
            validator.validate(row)
    if len({entry["entry_id"] for entry in entries}) != len(entries):
        raise ValueError("Duplicate baseline entry IDs")

    registry = Registry(json.loads(registry_bytes))
    registered = {sense["sense_id"]: sense for sense in registry.data["senses"].values()}
    senses = [sense for entry in entries for sense in entry["senses"]]
    by_id = check_index(senses, lambda sense: sense["sense_id"], set(registered), "Registry")
    for identifier, item in by_id.items():
        record = registered[identifier]
        if (record["anki_guid"], record["entry_id"]) != (item["anki_guid"], item["entry_id"]):
            raise ValueError(f"Baseline sense identity differs from the registry: {identifier}")
    check_index(source_rows, lambda row: row["row_id"], {row["row_id"] for row in old["staging"]["N3"]}, "Source claims")
    original_fields = validate_gloss_claims(old["staging"]["N3"], by_id, source_rows, summary)
    verify_examples(by_id, examples, old)
    verify_recovery(recovery, annotations, old)
    conflict_ids = {sense["sense_id"] for sense in senses if len({e["level"] for e in sense["level_evidence"]}) > 1}
    check_index(conflicts, lambda row: row["sense_id"], conflict_ids, "Level conflict report")

    licensed = [sense for sense in senses if sense["n3_evidence_status"] == "licensed_source"]
    pairs = {(form["expression"], form["reading_key"]) for sense in licensed for form in sense["forms"]
             if form["n3_evidence_status"] == "licensed_source"}
    if pairs != {pair_key(row) for row in old["staging"]["N3"]}:
        raise ValueError("Licensed Phase 3 forms differ from the Phase 2 staging projection")
    if len({card["anki_guid"] for card in prototype}) != len(prototype) or any(
            card["anki_guid"] != by_id[card["sense_id"]]["anki_guid"] for card in prototype):
        raise ValueError("Prototype identities do not reconcile")
    counts = {
        "input_counts": old["counts"],
        "canonical_entries": len(entries), "canonical_senses": len(senses),
        "licensed_n3_entries": len({sense["entry_id"] for sense in licensed}), "licensed_n3_senses": len(licensed),
        "recovery_only_senses_pending_level": len(senses) - len(licensed),
        "source_rows_by_disposition": dict(Counter(row["disposition"] for row in source_rows)),
        "original_gloss_part_counts": dict(Counter(part["status"] for sense in senses for claim in sense["source_claims"]
                                                  for original in claim["gloss_claims"] for part in original["parts"])),
        "recovery_pairs_by_disposition": dict(Counter(case["disposition"] for case in recovery)),
        "annotation_rows_by_disposition": dict(Counter(case["disposition"] for case in annotations)),
        "example_screen_by_disposition": dict(Counter(item["status"] for item in examples)),
        "level_conflict_senses": len(conflict_ids),
        "licensed_senses_by_priority": dict(Counter(sense["priority"] or "unknown" for sense in licensed)),
        "prototype_notes": len(prototype),
    }
    if any(value != summary[key] for key, value in counts.items()):
        raise ValueError("Recomputed Phase 3 baseline differs from its summary")
    return {"pin": pin, "bundle": bundle, "phase3_archive": phase3, "entries": entries, "by_sense": by_id,
            "prototype": prototype,
            "registry_bytes": registry_bytes, "registry": registry.data, "source_rows": source_rows,
            "examples": examples, "recovery": recovery, "annotations": annotations, "conflicts": conflicts,
            "phase2": old, "original_gloss_fields": original_fields, "counts": counts,
            "rank_scope": summary["frequency_snapshot"]}
