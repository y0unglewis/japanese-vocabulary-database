"""Optionally add published project tags without replacing a learner's existing tags."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path

from scripts.n3_anki import read_tsv
from scripts.n3_prototype import NOTE_TYPE, TSV_FIELDS


PRIORITIES = frozenset({"Priority::P3", "Priority::P4"})
ADDITIVE = PRIORITIES | {"JLPT::N3", "Review::AIReviewed"}


@dataclass(frozen=True)
class TagSpec:
    expression: str
    reading: str
    tags: frozenset[str]


def read_plan(tagged_export: Path) -> dict[str, TagSpec]:
    headers, rows = read_tsv(tagged_export)
    if ("#notetype:" + NOTE_TYPE + "\n" not in headers
            or "#columns:" + "\t".join(("GUID", *TSV_FIELDS, "Tags")) + "\n" not in headers):
        raise ValueError("Expected the verified tagged beta TSV with the Ocean & Ember note type")
    plan = {}
    for row in rows:
        if len(row) != len(TSV_FIELDS) + 2 or not row[0] or row[0] in plan:
            raise ValueError("Tagged TSV contains an incorrect or repeating note identity")
        tags = frozenset(row[-1].split()) & ADDITIVE
        if {"JLPT::N3", "Review::AIReviewed"} - tags or len(tags & PRIORITIES) > 1:
            raise ValueError(f"Inconsistent managed tags for {row[0]}")
        plan[row[0]] = TagSpec(row[1], row[2], tags)
    return plan


def additions(spec: TagSpec, existing: list[str]) -> tuple[set[str], bool]:
    old = {tag.casefold() for tag in existing}
    existing_priority = {tag for tag in old if tag.startswith("priority::")}
    expected_priority = {tag.casefold() for tag in spec.tags & PRIORITIES}
    conflict = bool(existing_priority - expected_priority)
    allowed = spec.tags - PRIORITIES if conflict else spec.tags
    return {tag for tag in allowed if tag.casefold() not in old}, conflict


def reconcile_tags(collection, plan: dict[str, TagSpec], *, apply: bool = False) -> dict:
    changes, found, priority_conflicts, mismatches = [], set(), [], []
    model = collection.models.by_name(NOTE_TYPE)
    if model:
        for identifier in collection.find_notes(f'note:"{NOTE_TYPE}"'):
            note = collection.get_note(identifier)
            spec = plan.get(note.guid)
            if not spec:
                continue
            if note.guid in found:
                raise ValueError("Collection has duplicate GUIDs for the managed model")
            found.add(note.guid)
            if (note["Expression"], note["Reading"]) != (spec.expression, spec.reading):
                mismatches.append(note.guid)
                continue
            pending, conflict = additions(spec, note.tags)
            if conflict:
                priority_conflicts.append(note.guid)
            if pending:
                for tag in sorted(pending):
                    note.add_tag(tag)
                changes.append(note)
    if apply and changes:
        collection.update_notes(changes)
    return {"matched_guids": len(found), "notes_with_additions": len(changes),
            "missing_guids": len(plan) - len(found), "mismatched_guids": sorted(mismatches),
            "priority_conflicts": sorted(priority_conflicts), "applied": apply}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("tagged_export", type=Path, help="anki/Ocean_Ember_N3_Beta_Fresh.tsv from the verified ZIP")
    parser.add_argument("--apply", action="store_true", help="add the planned tags to the supplied closed, backed-up profile")
    args = parser.parse_args()
    if args.collection.suffix != ".anki2" or not args.collection.is_file():
        parser.error("choose an existing, backed-up Anki collection while Anki Desktop is closed")
    plan = read_plan(args.tagged_export)

    from anki.collection import Collection
    collection = Collection(str(args.collection.resolve()))
    try:
        result = reconcile_tags(collection, plan, apply=args.apply)
    finally:
        collection.close()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
