"""Use disposable Anki collections to verify imports, rendering and v0.1.1 updates."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build_n3 import load_json
from scripts.collect_bebop import ROOT
from scripts.n3_anki import assert_default_notes, collect_notes, configure_model, export_apkg, import_tsv, read_tsv
from scripts.n3_prototype import FIELDS, NOTE_TYPE
from scripts.qa_n3_anki import mark_review, schedule
from scripts.support_inputs import verify_file
from scripts.vocabulary_rows import normalize_text


LOCAL_FIELDS = ("KanaOptIn", "LegacyKanaKeep", "ListeningOptIn")


def load_package(collection, path: Path) -> None:
    from anki.import_export_pb2 import ImportAnkiPackageRequest

    collection.import_anki_package(ImportAnkiPackageRequest(package_path=str(path.resolve())))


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


def check_update(collection, previous: Path, tsv: Path, fresh: dict, expected: int) -> dict:
    load_package(collection, previous)
    original = collect_notes(collection)
    if len(original) != 50 or any([card.ord for card in note.cards()] != [0] for note in original.values()):
        raise ValueError("The update fixture must start with the 50 default v0.1.1 notes")
    prototype_model = content(collection, original)
    if prototype_model["model"] != fresh["model"]:
        raise ValueError("The approved Ocean & Ember model differs")
    reviewed, local = {}, {}
    position = 0
    for note in original.values():
        if note["Expression"] in {"わざわざ", "あいにく", "ついでに", "下ろす", "降ろす"}:
            note["KanaOptIn"] = "yes"
            if note["Expression"] == note["Reading"]:
                note["LegacyKanaKeep"] = "yes"
            else:
                note["ListeningOptIn"] = "yes"
            note.add_tag("Personal::Fixture")
            collection.update_note(note)
        current = collection.get_note(note.id)
        local[note.guid] = (note.id, tuple(current[name] for name in LOCAL_FIELDS), sorted(current.tags),
                            sorted(card.id for card in current.cards()))
        for card in current.cards():
            position += 1
            reviewed[card.id] = mark_review(collection, card, position)
    history = collection.db.all("select * from revlog order by id")
    import_tsv(collection, tsv)
    result = collect_notes(collection)
    if len(result) != expected or set(result) != set(fresh["notes"]):
        raise ValueError("Updating from v0.1.1 failed to add all new notes securely")
    for guid, (note_id, fields, tags, card_ids) in local.items():
        note = result[guid]
        changes = [
            label for label, changed in (
                ("note ID", note.id != note_id),
                ("local fields", fields != tuple(note[name] for name in LOCAL_FIELDS)),
                ("local tags", not set(tags) <= set(note.tags)),
                ("card IDs", sorted(card.id for card in note.cards()) != card_ids),
                ("content", any(note[name] != value for name, value in zip(FIELDS, fresh["notes"][guid])
                                if name not in LOCAL_FIELDS)),
            ) if changed
        ]
        if changes:
            raise ValueError(f"The beta update changed {', '.join(changes)} for {note['Expression']} ({guid})")
    if (collection.db.all("select * from revlog order by id") != history
            or {card_id: schedule(collection.get_card(card_id)) for card_id in reviewed} != reviewed):
        raise ValueError("The beta update changed review records, due dates or FSRS memory")
    new_notes = [note for guid, note in result.items() if guid not in original]
    if any([card.ord for card in note.cards()] != [0] for note in new_notes):
        raise ValueError("New notes should have one unscheduled default card")
    return {"prototype_guids_preserved": len(original), "new_default_cards_on_update": len(new_notes),
            "card_ids_due_and_fsrs_preserved": len(reviewed), "review_logs_preserved": len(history),
            "optional_and_legacy_preferences_preserved": 5}


def run(tsv: Path, apkg: Path, tagged_tsv: Path, previous: Path, expected: int, groups: dict) -> dict:
    from anki.collection import Collection

    pin = load_json(ROOT / "sources/phase4-n3.json")
    verify_file(previous, pin["prototype_apkg"])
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
        update = Collection(str(folder / "update.anki2"))
        try:
            result.update(check_update(update, previous, tsv, baseline_content, expected))
        finally:
            update.close()
    return {**result, "fresh_apkg_notes": expected, "fresh_tsv_notes": expected,
            "default_cards_per_fresh_import": expected, "apkg_tsv_semantic_equivalence": True,
            "desktop_tts_playback": "pending_phase6"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path)
    parser.add_argument("apkg", type=Path)
    parser.add_argument("--tagged-tsv", required=True, type=Path)
    parser.add_argument("--prototype-apkg", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--create-apkg", action="store_true")
    args = parser.parse_args()
    expected = load_json(args.summary)["beta_notes"]
    groups = load_json(args.summary.parent / "reports/front-collisions.json")["beta"]["surface_groups_requiring_cues"]
    if args.create_apkg:
        export_apkg(args.tagged_tsv, args.apkg, expected)
    print(json.dumps(run(args.tsv, args.apkg, args.tagged_tsv, args.prototype_apkg, expected, groups), indent=2))


if __name__ == "__main__":
    main()
