"""Package the verified N3 beta for ordered study in fresh Anki profiles."""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
from hashlib import file_digest
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.collect_bebop import ROOT
from scripts.n3_anki import assert_default_notes, read_tsv
from scripts.package_audit import FILE_MANIFEST, verify_bundle, write_verified_zip
from scripts.qa_n3_beta import load_package
from scripts.qa_n3_study import verify_study_decks
from scripts.support_inputs import verify_file


STUDY = ROOT / "enrichment/study"
DECK = "日本語::JLPT N3::語彙 Vocabulary"
EDITION = "Ocean_Ember_N3_Study"
ZIP_NAME = "JLPT_N3_Vocabulary_Study.zip"
UNIT_MANIFEST = "N3_STUDY_UNITS.json"
UPDATE = EDITION + "_Update.tsv"
MANAGED_TAGS = "anki/Ocean_Ember_N3_Beta_Fresh.tsv"
SOURCE_TSV = "anki/Ocean_Ember_N3_Beta.tsv"
BASELINE_RECORDS = {
    "checkpoint/beta4-summary.json": "summary.json",
    "checkpoint/beta4-resume.json": "reports/checkpoint.json",
    "checkpoint/identity-registry.json": "canonical/identity-registry.json",
    "checkpoint/admitted-senses.jsonl": "canonical/enriched-beta-senses.jsonl",
    "checkpoint/held-evidence-backlog.jsonl": "reports/held-evidence-backlog.jsonl",
    "checkpoint/cross-level-handoff.jsonl": "reports/cross-level-handoff.jsonl",
    "checkpoint/identity-associations.jsonl": "reports/identity-associations.jsonl",
    "checkpoint/beta4-front-collisions.json": "reports/front-collisions.json",
    "checkpoint/beta4-coverage.md": "reports/coverage/phase-4-n3-beta4.md",
}


def read_jsonl(data: bytes) -> list[dict]:
    return [json.loads(line) for line in data.splitlines()]


def reconcile_checkpoint(output: Path, summary: dict, accepted: list[dict]) -> dict:
    checkpoint = output / "checkpoint"
    registry = json.loads((checkpoint / "identity-registry.json").read_bytes())["senses"]
    dispositions = {
        "admitted": accepted,
        "held": read_jsonl((checkpoint / "held-evidence-backlog.jsonl").read_bytes()),
        "other_level_candidates": read_jsonl((checkpoint / "cross-level-handoff.jsonl").read_bytes()),
        "associated": [row["source"] for row in read_jsonl((checkpoint / "identity-associations.jsonl").read_bytes())],
    }
    expected = {identity["sense_id"]: (identity["entry_id"], identity["anki_guid"]) for identity in registry.values()}
    decisions = [row for group in dispositions.values() for row in group]
    actual = {row["sense_id"]: (row["entry_id"], row["anki_guid"]) for row in decisions}
    if (len(actual) != len(decisions) or expected != actual
            or len(expected) != summary["baseline"]["canonical_senses"]):
        raise ValueError("Admitted, held, associated and cross-level senses must reconcile to the registry")
    return {"canonical_senses": len(actual), **{name: len(group) for name, group in dispositions.items()}}


def study_inputs(bundle: Path, package: Path, output: Path, config: dict) -> tuple[dict, list, dict]:
    pin = config["checkpoint"]
    verify_file(package, pin["apkg"])
    verify_file(bundle, pin["zip"])
    verify_bundle(bundle)
    with ZipFile(bundle) as archive:
        for target, origin in {**BASELINE_RECORDS, UPDATE: SOURCE_TSV, MANAGED_TAGS: MANAGED_TAGS}.items():
            path = output / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(origin))
    verify_file(output / UPDATE, pin["tsv"])
    summary = json.loads((output / "checkpoint/beta4-summary.json").read_text(encoding="utf-8"))
    accepted = read_jsonl((output / "checkpoint/admitted-senses.jsonl").read_bytes())
    by_guid = {row["anki_guid"]: row for row in accepted}
    _, rows = read_tsv(output / MANAGED_TAGS)
    if (summary["version"] != pin["version"] or summary["release_ready"]
            or len(accepted) != len(by_guid) or len(rows) != len(by_guid)
            or {row[0] for row in rows} != set(by_guid)
            or len({row["sense_id"] for row in accepted}) != len(accepted)
            or any(row["status"] != "eligible_beta" for row in accepted)):
        raise ValueError("The admitted sense ledger, tags and pinned checkpoint disagree")
    return summary, rows, by_guid


def read_assignments(path: Path, units: list[dict], accepted: set[str]) -> dict[str, dict]:
    unit_metadata = {unit["id"]: unit for unit in units}
    if len(unit_metadata) != len(units) or len({unit["title"] for unit in units}) != len(units):
        raise ValueError("Unit IDs and titles must be unique")
    assignments = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != ["sense_id", "unit_id", "wordlist_page"]:
            raise ValueError("Unexpected unit assignment columns")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("A study assignment must have exactly three columns")
            sense_id, unit_id, page = (row[key] for key in reader.fieldnames)
            if sense_id not in accepted or sense_id in assignments or unit_id not in unit_metadata:
                raise ValueError(f"Invalid or duplicate study assignment for {sense_id}")
            unit = unit_metadata[unit_id]
            if unit["kind"] == "textbook_lesson":
                if not page.isdecimal() or not unit["wordlist_pages"][0] <= int(page) <= unit["wordlist_pages"][1]:
                    raise ValueError(f"Missing or out-of-lesson Irodori page for {sense_id}")
            elif unit["kind"] != "self_study" or page != "-":
                raise ValueError(f"Invalid source claim for self-study sense {sense_id}")
            assignments[sense_id] = row
    if set(assignments) != accepted or {row["unit_id"] for row in assignments.values()} != set(unit_metadata):
        raise ValueError("Every admitted sense must have a unit and every unit must contain notes")
    return assignments


def plan_units(config: dict, rows: list, by_guid: dict, assignments: dict) -> tuple[list[dict], list[dict]]:
    members = defaultdict(list)
    for row in rows:
        guid = row[0]
        record = by_guid[guid]
        placement = assignments[record["sense_id"]]
        priority = next((tag.split("::")[1] for tag in row[-1].split() if tag.startswith("Priority::")), None)
        if priority not in {"P3", "P4", None}:
            raise ValueError(f"Unexpected Beta.4 priority for {guid}")
        members[placement["unit_id"]].append({
            "sense_id": record["sense_id"], "entry_id": record["entry_id"], "guid": guid,
            "priority": priority, "wordlist_page": None if placement["wordlist_page"] == "-" else int(placement["wordlist_page"]),
        })
    units = []
    ordered = []
    for index, unit in enumerate(config["units"], 1):
        group = members[unit["id"]]
        order = [{"P3": 0, "P4": 1, None: 2}[member["priority"]] for member in group]
        if order != sorted(order):
            raise ValueError(f"The checkpoint priority ordering was lost in {unit['id']}")
        units.append({**unit, "order": index,
                      "deck": f"{DECK}::Unit {index:02d} - {unit['title']}",
                      "file": f"units/{index:02d}_{unit['id']}.apkg",
                      "notes": len(group), "default_cards": len(group),
                      "priority_counts": dict(Counter(member["priority"] or "unknown" for member in group))})
        ordered.extend(dict(member, unit_id=unit["id"]) for member in group)
    return units, ordered


def export_decks(collection, output: Path, units: list[dict], ordered: list[dict], notes: dict) -> None:
    from anki.collection import DeckIdLimit
    from anki.import_export_pb2 import ExportAnkiPackageOptions

    card_ids = defaultdict(list)
    for item in ordered:
        card_ids[item["unit_id"]].append(notes[item["guid"]].cards()[0].id)
    for unit in units:
        collection.set_deck(card_ids[unit["id"]], collection.decks.id(unit["deck"]))
    all_cards = [card_id for unit in units for card_id in card_ids[unit["id"]]]
    collection.sched.reposition_new_cards(all_cards, 1, 1, False, False)
    packages = [(EDITION + ".apkg", DECK, len(notes))]
    packages.extend((unit["file"], unit["deck"], unit["default_cards"]) for unit in units)
    for name, deck, count in packages:
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        exported = collection.export_anki_package(
            out_path=str(path.resolve()), options=ExportAnkiPackageOptions(),
            limit=DeckIdLimit(collection.decks.id(deck)),
        )
        if exported != count:
            raise ValueError(f"{name}: expected {count} cards, exported {exported}")


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_mapping(path: Path, ordered: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(ordered[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(ordered)


def write_delivery(output: Path) -> dict:
    files = {str(path.relative_to(output)): path.read_bytes() for path in output.rglob("*") if path.is_file()}
    archive = output / ZIP_NAME
    result = write_verified_zip(files, archive)
    with ZipFile(archive) as bundle:
        (output / FILE_MANIFEST).write_bytes(bundle.read(FILE_MANIFEST))
    checks = [ZIP_NAME, EDITION + ".apkg", UPDATE, UNIT_MANIFEST, FILE_MANIFEST]
    checksum = output / "SHA256SUMS.txt"
    with checksum.open("w", encoding="ascii") as stream:
        for name in checks:
            with (output / name).open("rb") as member:
                stream.write(f"{file_digest(member, 'sha256').hexdigest()}  {name}\n")
    return result


def build(bundle: Path, apkg: Path, output: Path) -> dict:
    from anki.collection import Collection

    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    config = json.loads((STUDY / "n3-units.json").read_text(encoding="utf-8"))
    with TemporaryDirectory(dir=output.parent) as temporary:
        scratch = Path(temporary)
        staging = scratch / "delivery"
        staging.mkdir()
        summary, rows, accepted = study_inputs(bundle, apkg, staging, config)
        assignments = read_assignments(STUDY / "n3-unit-assignments.tsv", config["units"],
                                       {record["sense_id"] for record in accepted.values()})
        units, ordered = plan_units(config, rows, accepted, assignments)
        if (len(ordered) != summary["beta_notes"] or len({item["entry_id"] for item in ordered}) != summary["beta_entries"]
                or dict(Counter(item["priority"] or "unknown" for item in ordered)) != summary["beta_by_priority"]):
            raise ValueError("Study scope differs from the pinned coverage report")
        with closing(Collection(str(scratch / "build.anki2"))) as collection:
            load_package(collection, apkg)
            notes = assert_default_notes(collection, staging / UPDATE, len(accepted))
            export_decks(collection, staging, units, ordered, notes)
        for target, origin in {"IMPORT.md": "N3_STUDY_IMPORT.md", "NOTICE.md": "NOTICE.md"}.items():
            (staging / target).write_bytes((ROOT / origin).read_bytes())
        write_mapping(staging / "N3_STUDY_SENSE_UNITS.tsv", ordered)
        manifest = {
            "schema_version": 1, "checkpoint": config["checkpoint"], "reference": config["reference"],
            "deck": DECK, "full_package": EDITION + ".apkg", "update_tsv": UPDATE, "notes": len(ordered),
            "default_cards": len(ordered), "lexical_entries": summary["beta_entries"],
            "priority_counts": summary["beta_by_priority"], "study_units": units,
            "managed_tag_plan": MANAGED_TAGS,
            "staging_coverage": reconcile_checkpoint(staging, summary, list(accepted.values())),
        }
        qa = verify_study_decks(staging, scratch, apkg, manifest, ordered)
        write_json(staging / UNIT_MANIFEST, manifest)
        write_json(staging / "N3_STUDY_BACKEND_QA.json", qa)
        result = write_delivery(staging)
        staging.rename(output)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--beta-zip", type=Path, required=True)
    parser.add_argument("--beta-apkg", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.beta_zip, args.beta_apkg, args.output), indent=2))


if __name__ == "__main__":
    main()
