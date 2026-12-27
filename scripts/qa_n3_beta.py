"""Verify fresh imports and supported upgrades in disposable Anki profiles."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_anki import assert_default_notes, collect_notes, configure_model, export_apkg, import_tsv, read_tsv
from scripts.n3_beta_tags import PRIORITIES, read_plan, reconcile_tags
from scripts.n3_prototype import FIELDS, NOTE_TYPE, PROTOTYPE_SIZE
from scripts.qa_n3_anki import mark_review, schedule
from scripts.support_inputs import verify_file
from scripts.vocabulary_rows import normalize_text


LOCAL_FIELDS = ("KanaOptIn", "LegacyKanaKeep", "ListeningOptIn")
BETA1_NOTES = 257
BETA2_NOTES = 1215


def load_package(collection, path: Path) -> None:
    from anki.import_export_pb2 import ImportAnkiPackageRequest

    collection.import_anki_package(ImportAnkiPackageRequest(package_path=str(path.resolve())))
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Invalid APKG archive: {path.name}")
    if collection.db.list("pragma integrity_check") != ["ok"]:
        raise ValueError(f"Invalid collection after loading {path.name}")


def content(collection, notes: dict) -> dict:
    model = collection.models.by_name(NOTE_TYPE)
    fields = tuple(field["name"] for field in model["flds"])
    if fields != FIELDS:
        raise ValueError("Unexpected note field order")
    return {
        "model": (fields, model["css"], [(template["name"], template["qfmt"], template["afmt"])
                                        for template in model["tmpls"]]),
        "notes": {guid: tuple(note[name] for name in fields) for guid, note in notes.items()},
    }


def check_optional_cards(collection, notes: dict, groups: dict) -> dict:
    for note in notes.values():
        rendered_back = note.cards()[0].render_output()
        tags = [(getattr(tag, "field_text", None), getattr(tag, "lang", None)) for tag in rendered_back.answer_av_tags]
        expected = [(note["Reading"], "ja_JP"), (note["ExampleJA"], "ja_JP")]
        if tags != expected:
            raise ValueError("Kanji card back is missing reading or sentence TTS")
    ambiguous = {item["guid"] for items in groups.values() for group in items for item in group["notes"]}
    rendered = {}
    for guid in sorted(ambiguous):
        note = notes[guid]
        note["KanaOptIn"] = "yes" if note["KanaEligible"] else ""
        note["ListeningOptIn"] = "yes"
        collection.update_note(note)
        cards = {card.ord: card for card in collection.get_note(note.id).cards()}
        if set(cards) != ({0, 1, 2} if note["KanaEligible"] else {0, 2}):
            raise ValueError("Optional note types changed order")
        audio = cards[2].render_output()
        if (note["Reading"] in audio.question_text or note["Expression"] in audio.question_text
                or not any(getattr(tag, "field_text", None) == note["Reading"] and tag.lang == "ja_JP"
                           for tag in audio.question_av_tags)
                or note["ContextCue"] not in audio.question_text):
            raise ValueError("Listening prompt leaked text or lacks its audio or distinguishing cue")
        rendered[guid] = {ordinal: card.question() for ordinal, card in cards.items()}
    for mode, items in groups.items():
        for group in items:
            faces = []
            for member in group["notes"]:
                guid = member["guid"]
                note = notes[guid]
                ordinal = {"kanji": 0, "kana": 1, "listening": 2}.get(mode)
                if ordinal is None:
                    ordinal = 0 if normalize_text(note["Expression"]) == group["front"] else 1
                face = rendered[guid][ordinal]
                if note["ContextCue"] not in face:
                    raise ValueError(f"Missing a contextual cue on the {mode} front")
                faces.append(face)
            if len(set(faces)) != len(faces):
                raise ValueError(f"Backend rendered an indistinguishable {mode} front")
    redundant = [note for note in notes.values() if note["Expression"] == note["Reading"]]
    for note in redundant:
        note["KanaOptIn"] = "yes"
        collection.update_note(note)
        if any(card.ord == 1 for card in collection.get_note(note.id).cards()):
            raise ValueError("Generated a redundant Kana card")
    return {"front_groups_rendered": {mode: len(items) for mode, items in groups.items()},
            "redundant_kana_blocked": len(redundant), "reading_and_sentence_tts_tags_checked": len(notes)}


def local_note_state(notes: dict) -> dict:
    return {guid: (note.id, tuple(note[name] for name in LOCAL_FIELDS), frozenset(note.tags),
                   sorted((card.ord, card.id) for card in note.cards())) for guid, note in notes.items()}


def check_schedule(collection, reviewed: dict, history: list) -> None:
    if (collection.db.all("select * from revlog order by id") != history
            or {card_id: schedule(collection.get_card(card_id)) for card_id in reviewed} != reviewed):
        raise ValueError("The update changed review records, card order, due dates or FSRS memory")


def check_managed_tags(collection, plan: dict, new_guids: set) -> dict:
    notes = collect_notes(collection)
    conflict_guid = next(guid for guid in sorted(new_guids) if plan[guid].tags & PRIORITIES)
    conflict = notes[conflict_guid]
    conflict.add_tag("Personal::Keep_Me")
    conflict.add_tag("Priority::Personal")
    collection.update_note(conflict)
    notes = collect_notes(collection)
    before = local_note_state(notes)
    schedule_before = {card.id: schedule(card) for note in notes.values() for card in note.cards()}
    history = collection.db.all("select * from revlog order by id")
    preview = reconcile_tags(collection, plan)
    if local_note_state(collect_notes(collection)) != before:
        raise ValueError("Previewing the tag plan touched the collection")
    applied = reconcile_tags(collection, plan, apply=True)
    if (preview != {**applied, "applied": False} or applied["matched_guids"] != len(plan)
            or applied["missing_guids"] or applied["mismatched_guids"]
            or applied["priority_conflicts"] != [conflict_guid] or not applied["notes_with_additions"]):
        raise ValueError("Unexpected tag preview or reconciliation result")
    for guid, (note_id, fields, tags, cards) in local_note_state(collect_notes(collection)).items():
        old_id, old_fields, old_tags, old_cards = before[guid]
        new_tags = plan[guid].tags - PRIORITIES if guid == conflict_guid else plan[guid].tags
        if (note_id, fields, tags, cards) != (old_id, old_fields, old_tags | new_tags, old_cards):
            raise ValueError(f"Tag reconciliation changed local state or attached invalid tags: {guid}")
    if reconcile_tags(collection, plan, apply=True)["notes_with_additions"]:
        raise ValueError("Tag reconciliation is not idempotent")
    check_schedule(collection, schedule_before, history)
    return {"notes_checked": len(plan), "notes_tagged": applied["notes_with_additions"],
            "priority_conflicts_preserved": len(applied["priority_conflicts"]),
            "dry_run_and_second_apply_verified": True}


def check_update(collection, previous: Path, tsv: Path, fresh: dict, old_count: int, plan: dict) -> dict:
    load_package(collection, previous)
    original = collect_notes(collection)
    if len(original) != old_count or any([card.ord for card in note.cards()] != [0] for note in original.values()):
        raise ValueError(f"The fixture for {previous.name} must start with {old_count} default notes")
    baseline = content(collection, original)
    if (baseline["model"] != fresh["model"]
            or any(fresh["notes"].get(guid) != fields for guid, fields in baseline["notes"].items())):
        raise ValueError(f"Approved notes or templates changed relative to {previous.name}")
    reviewed = {}
    optional = {"わざわざ", "あいにく", "ついでに", "下ろす", "降ろす"}
    for threshold, fixtures in ((PROTOTYPE_SIZE, {"台", "監督"}), (BETA1_NOTES, {"茶", "受け入れる"}),
                                (BETA2_NOTES, {"北側", "南側"})):
        if old_count > threshold:
            optional |= fixtures
    if not optional <= {note["Expression"] for note in original.values()}:
        raise ValueError(f"Missing optional-card fixtures in {previous.name}")
    position = 0
    for note in original.values():
        if note["Expression"] in optional:
            note["KanaOptIn"] = "yes"
            if note["Expression"] == note["Reading"]:
                note["LegacyKanaKeep"] = "yes"
            else:
                note["ListeningOptIn"] = "yes"
            note.add_tag("Personal::Fixture")
            collection.update_note(note)
        current = collection.get_note(note.id)
        for card in current.cards():
            position += 1
            reviewed[card.id] = mark_review(collection, card, position)
    history = collection.db.all("select * from revlog order by id")
    local = local_note_state(collect_notes(collection))
    import_tsv(collection, tsv)
    result = collect_notes(collection)
    if set(result) != set(fresh["notes"]):
        raise ValueError(f"Updating from {previous.name} did not preserve or add every expected GUID")
    merged = local_note_state(result)
    if (any(merged[guid] != state for guid, state in local.items())
            or any(note[name] != value for guid, note in result.items()
                   for name, value in zip(FIELDS, fresh["notes"][guid]) if name not in LOCAL_FIELDS)):
        raise ValueError("The beta update changed local note fields, tags, card layout or approved content")
    check_schedule(collection, reviewed, history)
    new = set(result) - set(original)
    if any([card.ord for card in result[guid].cards()] != [0] or result[guid].tags for guid in new):
        raise ValueError("A new note in the untagged update has extra cards or tags")
    new_schedule = {card.id: schedule(card) for guid in new for card in result[guid].cards()}
    after_update = content(collection, result)
    import_tsv(collection, tsv)
    reimported = collect_notes(collection)
    if local_note_state(reimported) != merged or content(collection, reimported) != after_update:
        raise ValueError("A repeated import changed local state or added duplicates")
    check_schedule(collection, reviewed | new_schedule, history)
    tag_check = check_managed_tags(collection, plan, new)
    return {"prior_guids_preserved": len(original), "new_default_cards_on_update": len(new),
            "card_ids_due_and_fsrs_preserved": len(reviewed), "review_logs_preserved": len(history),
            "optional_and_legacy_preferences_preserved": sum(bool(fields[0]) for _, fields, _, _ in local.values()),
            "same_tsv_reimport_verified": True, "managed_tags": tag_check}


def run(tsv: Path, apkg: Path, tagged_tsv: Path, prototype: Path, beta1: Path, beta2: Path, previous_beta: Path,
        summary: dict, groups: dict) -> dict:
    from anki.collection import Collection

    pin = load_json(ROOT / "sources/phase4-n3.json")
    verify_file(prototype, pin["prototype_apkg"])
    verify_file(beta1, pin["earlier_beta1_apkg"])
    verify_file(beta2, pin["earlier_beta2_apkg"])
    verify_file(previous_beta, pin["previous_beta"]["apkg"])
    expected = summary["beta_notes"]
    plan = read_plan(tagged_tsv)
    with TemporaryDirectory() as directory:
        folder = Path(directory)
        fresh_tsv = Collection(str(folder / "fresh-tsv.anki2"))
        try:
            configure_model(fresh_tsv)
            import_tsv(fresh_tsv, tsv)
            notes = assert_default_notes(fresh_tsv, tsv, expected)
            baseline_content = content(fresh_tsv, notes)
            result = check_optional_cards(fresh_tsv, notes, groups)
        finally:
            fresh_tsv.close()
        fresh_apkg = Collection(str(folder / "fresh-apkg.anki2"))
        try:
            load_package(fresh_apkg, apkg)
            notes = assert_default_notes(fresh_apkg, tsv, expected)
            if content(fresh_apkg, notes) != baseline_content:
                raise ValueError("Fresh-profile APKG and TSV differ in card content or note type")
            _, tagged = read_tsv(tagged_tsv)
            if any(set(notes[row[0]].tags) != set(row[-1].split()) for row in tagged):
                raise ValueError("APKG does not preserve the tags used for new installations")
        finally:
            fresh_apkg.close()
        upgrades = {}
        for label, path, count in (("v0.1.1", prototype, PROTOTYPE_SIZE),
                                   ("v0.2.0-beta.1", beta1, BETA1_NOTES), ("v0.2.0-beta.2", beta2, BETA2_NOTES),
                                   (f"v{pin['previous_beta']['version']}", previous_beta,
                                    summary["predecessor_notes_preserved"])):
            update = Collection(str(folder / f"update-{label}.anki2"))
            try:
                upgrades[label] = check_update(update, path, tsv, baseline_content, count, plan)
            finally:
                update.close()
    return {**result, "fresh_apkg_notes": expected, "fresh_tsv_notes": expected,
            "default_cards_per_fresh_import": expected, "apkg_tsv_semantic_equivalence": True,
            "tsv_sha256": {path.name: sha256(path.read_bytes()).hexdigest() for path in (tsv, tagged_tsv)},
            "sqlite_integrity": "passed", "upgrades": upgrades, "desktop_tts_playback": "pending_phase6"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path)
    parser.add_argument("apkg", type=Path)
    parser.add_argument("--tagged-tsv", required=True, type=Path)
    parser.add_argument("--prototype-apkg", required=True, type=Path)
    parser.add_argument("--beta1-apkg", required=True, type=Path)
    parser.add_argument("--beta2-apkg", required=True, type=Path)
    parser.add_argument("--previous-apkg", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--create-apkg", action="store_true")
    args = parser.parse_args()
    summary = load_json(args.summary)
    groups = load_json(args.summary.parent / "reports/front-collisions.json")["beta"]["surface_groups_requiring_cues"]
    if args.create_apkg:
        export_apkg(args.tagged_tsv, args.apkg, summary["beta_notes"])
    print(json.dumps(run(args.tsv, args.apkg, args.tagged_tsv, args.prototype_apkg, args.beta1_apkg, args.beta2_apkg,
                         args.previous_apkg, summary, groups),
                     indent=2))


if __name__ == "__main__":
    main()
