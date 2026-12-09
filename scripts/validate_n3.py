"""Validate schemas and trace every Phase 2 N3 row into Phase 3 reports."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_collisions import inventory_collisions, prototype_fronts
from scripts.n3_identity import Registry
from scripts.n3_inputs import pair_key, read_handoff
from scripts.n3_prototype import PROTOTYPE_SIZE
from scripts.n3_semantics import gloss_parts
from scripts.n3_transitions import identity_report, read_baseline


def validate_gloss_claims(n3_rows: list[dict], senses: dict, dispositions: list[dict], summary: dict) -> int:
    stage = {row["row_id"]: row for row in n3_rows}
    adjudication = {row["row_id"]: row for row in dispositions}
    seen, count = set(), 0
    totals = Counter()
    for sense in senses.values():
        refs = {ref["row_id"]: ref for ref in sense["source_refs"]}
        for claim in sense["source_claims"]:
            identifier = claim["row_id"]
            source = stage[identifier]
            report = adjudication[identifier]
            if (identifier in seen or report["sense_id"] != sense["sense_id"]
                    or report["disposition"] != claim["disposition"]
                    or claim["source_glosses"] != source["en_glosses"]
                    or refs[identifier] != {**source["provenance"], "row_id": identifier,
                                            "source_record_id": source["source_record_id"]}):
                raise ValueError(f"Missing or incorrect original claim or provenance for {identifier}")
            positions = [(part["position"], part["original"], [item["text"] for item in part["parts"]])
                         for part in claim["gloss_claims"]]
            expected = [(position, original, gloss_parts(original)) for position, original in enumerate(source["en_glosses"], 1)]
            if positions != expected:
                raise ValueError(f"Gloss claims do not reconcile for {identifier}")
            classified = Counter({status: 0 for status in ("matched", "conflicting", "unassigned")})
            for gloss in claim["gloss_claims"]:
                classified.update(item["status"] for item in gloss["parts"])
            if dict(classified) != report["gloss_parts"] or (
                    (classified["unassigned"] or classified["conflicting"])
                    and claim["disposition"] == "dictionary_sense_attached"):
                raise ValueError(f"Incorrect gloss disposition for {identifier}")
            seen.add(identifier)
            count += len(positions)
            totals.update(classified)
    if seen != set(stage) or dict(totals) != summary["original_gloss_part_counts"]:
        raise ValueError("Original source claims and gloss totals do not reconcile")
    return count


def validate(input_path: Path, directory: Path, previous_path: Path | None = None) -> dict:
    from jsonschema import Draft202012Validator, FormatChecker

    config = load_json(ROOT / "sources/phase3-n3.json")
    inputs = read_handoff(input_path, config["remediation_zip"])
    existing = inputs["schema"]
    schema = load_json(ROOT / "schemas/n3-canonical.schema.json")
    Draft202012Validator.check_schema(existing)
    Draft202012Validator.check_schema(schema)
    v2 = Draft202012Validator(existing, format_checker=FormatChecker())
    v3 = Draft202012Validator(schema)
    staging_rows = [row for rows in inputs["staging"].values() for row in rows]
    for row in staging_rows:
        v2.validate(row)

    entries = load_json(directory / "canonical/n3.json")
    registry = Registry(load_json(directory / "canonical/identity-registry.json"))
    registered_senses = {item["sense_id"]: item for item in registry.data["senses"].values()}
    summary = load_json(directory / "summary.json")
    by_sense = {}
    for entry in entries:
        v3.validate(entry)
        for sense in entry["senses"]:
            if sense["entry_id"] != entry["entry_id"] or sense["sense_id"] in by_sense:
                raise ValueError("Duplicate or mismatched sense identity")
            registered = registered_senses.get(sense["sense_id"])
            if not registered or any(sense[field] != registered[field] for field in ("entry_id", "anki_guid")):
                raise ValueError("Canonical identity differs from the persistent registry")
            by_sense[sense["sense_id"]] = sense
    if (len(entries) != len({entry["entry_id"] for entry in entries})
            or len(by_sense) != len({sense["anki_guid"] for sense in by_sense.values()})
            or len(entries) != summary["canonical_entries"] or len(by_sense) != summary["canonical_senses"]):
        raise ValueError("Canonical entry, sense or Anki identity does not reconcile")

    reports = directory / "reports"
    expected_pairs = {pair_key(row) for row in inputs["staging"]["N3"]}
    represented_pairs = {(form["expression"], form["reading_key"]) for sense in by_sense.values() for form in sense["forms"]
                         if form["n3_evidence_status"] == "licensed_source"}
    if represented_pairs != expected_pairs:
        raise ValueError("Canonical N3 licensed pairs differ from the Phase 2 licensed pairs")
    checks = (
        ("source-sense-adjudication", "row_id", {row["row_id"] for row in inputs["staging"]["N3"]}),
        ("recovery-pairs", "pair_id", {row["pair_id"] for row in inputs["queue"]}),
        ("reading-annotations", "row_id", {row["row_id"] for row in inputs["unresolved"]}),
    )
    for filename, field, expected in checks:
        rows = load_json(reports / f"{filename}.json")
        if len(rows) != len(expected) or {row[field] for row in rows} != expected:
            raise ValueError(f"Report does not reconcile: {filename}")
    claims_validated = validate_gloss_claims(inputs["staging"]["N3"], by_sense,
                                           load_json(reports / "source-sense-adjudication.json"), summary)
    examples = load_json(reports / "example-semantic-screen.json")
    expected_examples = {(row["row_id"], example["source_position"]): example for row in inputs["staging"]["N3"]
                         for example in row["examples"] or []}
    actual = {(item["row_id"], item["source_example_position"]): item for item in examples}
    if len(examples) != len(expected_examples) or set(actual) != set(expected_examples):
        raise ValueError("Every rights-verified example needs one semantic screening disposition")
    retained = {}
    for sense in by_sense.values():
        for example in sense["example_candidates"]:
            key = example["row_id"], example["source_position"]
            if key in retained or example["sense_id"] != sense["sense_id"]:
                raise ValueError("An example candidate has inconsistent sense links")
            retained[key] = example
    for key, example in expected_examples.items():
        report = actual[key]
        source = example["source"]
        if (report["ja_id"] != source["japanese"]["id"] or report["en_id"] != source["english"]["id"]
                or report["status"] not in {"held", "alignment_candidate"}
                or (report["status"] == "alignment_candidate") != (key in retained)):
            raise ValueError("Example evidence and disposition differ from Phase 2")
        if key in retained and any(retained[key][field] != value for field, value in example.items() if field != "sense_id"):
            raise ValueError("Example text or its licensing provenance changed")
    cards = load_json(directory / "prototype/n3-prototype.json")
    if (len(cards) != PROTOTYPE_SIZE or len({item["anki_guid"] for item in cards}) != PROTOTYPE_SIZE
            or any(item["anki_guid"] != by_sense[item["sense_id"]]["anki_guid"] or item["human_reviewed"]
                   or by_sense[item["sense_id"]]["dictionary"] is None or not item["linguistic_review"] for item in cards)):
        raise ValueError("Prototype does not match the AI-reviewed lexical identities")
    collision_report = {"inventory": inventory_collisions(entries), "prototype": prototype_fronts(cards)}
    if collision_report != load_json(reports / "front-collisions.json"):
        raise ValueError("Front collision report differs from the licensed sense inventory or exported notes")
    if previous_path:
        baseline = read_baseline(previous_path, config["previous_handoff"])
        archived = (directory / "canonical/identity-registry-v0.1.0.json").read_bytes()
        if (archived != baseline["registry_bytes"]
                or identity_report(baseline, registry.data, cards) != load_json(reports / "identity-transitions.json")):
            raise ValueError("Identity transition report or preserved registry differs from the pinned handoff")
    elif summary.get("previous_handoff"):
        archived = (directory / "canonical/identity-registry-v0.1.0.json").read_bytes()
        if sha256(archived).hexdigest() != config["previous_handoff"]["registry_sha256"]:
            raise ValueError("The archived registry does not match the pinned SHA-256")
    return {"phase2_rows_schema_validated": len(staging_rows), "canonical_entries_schema_validated": len(entries),
            "canonical_senses_checked": len(by_sense), "original_gloss_fields_validated": claims_validated,
            "example_dispositions_validated": len(actual), "prototype_notes": len(cards)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--previous-handoff", type=Path)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.input, args.directory, args.previous_handoff), indent=2))


if __name__ == "__main__":
    main()
