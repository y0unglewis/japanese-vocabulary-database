"""Validate schemas and trace every Phase 2 N3 row into Phase 3 reports."""

import argparse
import json
from pathlib import Path

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_identity import Registry
from scripts.n3_inputs import pair_key, read_handoff
from scripts.n3_prototype import PROTOTYPE_SIZE


def validate(input_path: Path, directory: Path) -> dict:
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
    examples = load_json(reports / "example-semantic-screen.json")
    expected_examples = {(row["row_id"], example["source_position"]) for row in inputs["staging"]["N3"]
                         for example in row["examples"] or []}
    if len(examples) != len(expected_examples) or {(item["row_id"], item["source_example_position"]) for item in examples} != expected_examples:
        raise ValueError("Every rights-verified example needs one semantic screening disposition")
    cards = load_json(directory / "prototype/n3-prototype.json")
    if (len(cards) != PROTOTYPE_SIZE or len({item["anki_guid"] for item in cards}) != PROTOTYPE_SIZE
            or any(item["anki_guid"] != by_sense[item["sense_id"]]["anki_guid"] or item["human_reviewed"]
                   or by_sense[item["sense_id"]]["dictionary"] is None for item in cards)):
        raise ValueError("Prototype does not match the AI-reviewed lexical identities")
    return {"phase2_rows_schema_validated": len(staging_rows), "canonical_entries_schema_validated": len(entries),
            "canonical_senses_checked": len(by_sense), "prototype_notes": len(cards)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.input, args.directory), indent=2))


if __name__ == "__main__":
    main()
