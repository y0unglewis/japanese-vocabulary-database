"""Exercise the prototype and migration in disposable Anki backend collections."""

import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from scripts.n3_anki import (TEMPLATE_DIR, arrange_fields, assert_default_notes, collect_notes, configure_model,
                             import_tsv, read_tsv)
from scripts.n3_prototype import FIELDS, NOTE_TYPE, TSV_FIELDS


def schedule(card) -> dict:
    state = card.memory_state.SerializeToString() if card.memory_state is not None else None
    return {**{field: getattr(card, field) for field in ("id", "ord", "queue", "type", "due", "ivl", "factor", "reps", "lapses")},
            "memory_state": state}


def mark_review(collection, card, position: int) -> dict:
    from anki.cards_pb2 import FsrsMemoryState

    card.queue, card.type, card.due = 2, 2, 123 + position
    card.ivl, card.factor, card.reps, card.lapses = 21, 2400, 4, 1
    card.memory_state = FsrsMemoryState(stability=14 + position, difficulty=5)
    collection.update_card(card)
    collection.db.execute("insert into revlog values (?, ?, 0, 3, 21, 14, 2400, 500, 1)",
                          1600000000000 + position, card.id)
    return schedule(collection.get_card(card.id))


def check_new_options(collection, tsv: Path) -> dict:
    configure_model(collection)
    import_tsv(collection, tsv)
    notes = assert_default_notes(collection, tsv)
    kana_only = [note for note in notes.values() if note["Expression"] == note["Reading"]]
    homophones = {note["Expression"]: note for note in notes.values() if note["Reading"] == "おろす"}
    if {note["Expression"] for note in kana_only} != {"わざわざ", "あいにく", "ついでに"} or set(homophones) != {"下ろす", "降ろす"}:
        raise ValueError("Prototype omitted required front-collision cases")
    for note in [*kana_only, *homophones.values()]:
        note["KanaOptIn"] = "yes"
        collection.update_note(note)
    for note in kana_only:
        if [card.ord for card in collection.get_note(note.id).cards()] != [0]:
            raise ValueError("A kana-only note generated a redundant Kana card")
    for note in homophones.values():
        note = collection.get_note(note.id)
        note["ListeningOptIn"] = "yes"
        collection.update_note(note)
    kana_questions = set()
    listening_questions = set()
    for note in homophones.values():
        main, kana, listening = sorted(collection.get_note(note.id).cards(), key=lambda item: item.ord)
        kana_question = kana.question()
        audio_front = listening.render_output()
        japanese_tts = any(getattr(tag, "field_text", None) == note["Reading"] and tag.lang == "ja_JP"
                           for tag in audio_front.question_av_tags)
        if (main.ord != 0 or kana.ord != 1 or listening.ord != 2
                or "おろす" not in kana_question or note["ContextCue"] not in kana_question
                or note["ContextCue"] not in audio_front.question_text or not japanese_tts
                or any(text in audio_front.question_text for text in (note["Reading"], note["Expression"]))):
            raise ValueError("Optional Kana or audio-only Japanese prompt is invalid")
        kana_questions.add(kana_question)
        listening_questions.add(audio_front.question_text)
    if len(kana_questions) != 2 or len(listening_questions) != 2:
        raise ValueError("Optional fronts for おろす are indistinguishable")
    return {"fresh_tsv_notes": len(notes), "fresh_tsv_default_cards": len(notes), "kana_only_blocked": len(kana_only),
            "distinct_kana_homophone_fronts": len(kana_questions), "distinct_listening_tts_fronts": len(listening_questions)}


def check_update(collection, tsv: Path, scratch: Path, previous: Path | None) -> dict:
    if previous is None:
        configure_model(collection)
        import_tsv(collection, tsv)
    else:
        baseline_tsv = scratch / "prototype-v0.1.0.tsv"
        with ZipFile(previous) as archive:
            baseline_tsv.write_bytes(archive.read("prototype/Ocean_Ember_N3_Prototype.tsv"))
            configure_model(collection, legacy_reader=lambda filename: archive.read(f"{TEMPLATE_DIR}/{filename}").decode())
        import_tsv(collection, baseline_tsv)
    original_notes = assert_default_notes(collection, tsv)
    marked = [note for note in original_notes.values() if note["Expression"] in {"わざわざ", "あいにく", "ついでに", "下ろす"}]
    keep = []
    immutable = {}
    position = 0
    for note in marked:
        note["KanaOptIn"] = "yes"
        collection.update_note(note)
        cards = collection.get_note(note.id).cards()
        if previous and note["Expression"] == note["Reading"] and any(card.ord == 1 for card in cards):
            keep.append(note.id)
        for card in cards:
            position += 1
            immutable[card.id] = mark_review(collection, card, position)
    before = collection.db.all("select * from revlog order by id")

    if previous:
        manager = collection.models
        model = manager.by_name(NOTE_TYPE)
        arrange_fields(manager, model, FIELDS)
        manager.update_dict(model)
        for note_id in keep:
            note = collection.get_note(note_id)
            note["LegacyKanaKeep"] = "yes"
            collection.update_note(note)
        # Install content first, as in the desktop upgrade guide, then replace the templates in place.
        import_tsv(collection, tsv)
        configure_model(collection)
        if len(keep) != 3:
            raise ValueError("The legacy fixture did not create all three potential redundant cards")

    headers, rows = read_tsv(tsv)
    updated = next(row for row in rows if row[1] == "下ろす")
    index = 1 + TSV_FIELDS.index("English")
    updated[index] = "QA gloss update on the existing GUID"
    update_path = scratch / "same-guids.tsv"
    with update_path.open("w", encoding="utf-8", newline="") as stream:
        stream.writelines(headers)
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(rows)
    import_tsv(collection, update_path)
    final = collect_notes(collection)
    if ({guid: note.id for guid, note in final.items()} != {guid: note.id for guid, note in original_notes.items()}
            or final[updated[0]]["English"] != updated[index]
            or not final[updated[0]]["KanaEligible"] or not final[updated[0]]["ContextCue"]
            or any(final[note.guid]["KanaOptIn"] != "yes" for note in marked)):
        raise ValueError("GUID update changed note identity, a local preference or the field mapping")
    for note_id in keep:
        note = collection.get_note(note_id)
        kana = next(card for card in note.cards() if card.ord == 1)
        if note["LegacyKanaKeep"] != "yes" or note["Reading"] not in kana.question():
            raise ValueError("A grandfathered Kana card no longer renders a valid front")
    if ({card_id: schedule(collection.get_card(card_id)) for card_id in immutable} != immutable
            or collection.db.all("select * from revlog order by id") != before):
        raise ValueError("Anki card schedule, FSRS memory or review history changed")
    return {"same_guid_update": "passed", "review_states_preserved": len(immutable),
            "fsrs_and_revlog_preserved": True, "kana_preferences_preserved": len(marked),
            "legacy_kana_cards_retained": len(keep)}


def check(tsv: Path, apkg: Path | None = None, previous: Path | None = None) -> dict:
    from anki.collection import Collection
    from anki.import_export_pb2 import ImportAnkiPackageRequest

    with TemporaryDirectory() as temporary:
        scratch = Path(temporary)
        fresh = Collection(str(scratch / "new-tsv.anki2"))
        try:
            result = check_new_options(fresh, tsv)
        finally:
            fresh.close()
        update = Collection(str(scratch / "update.anki2"))
        try:
            result.update(check_update(update, tsv, scratch, previous))
        finally:
            update.close()
        if apkg:
            fresh_apkg = Collection(str(scratch / "new-apkg.anki2"))
            try:
                fresh_apkg.import_anki_package(ImportAnkiPackageRequest(package_path=str(apkg.resolve())))
                notes = assert_default_notes(fresh_apkg, tsv)
                model = fresh_apkg.models.by_name(NOTE_TYPE)
                if [field["name"] for field in model["flds"]] != list(FIELDS) or len(model["tmpls"]) != 3:
                    raise ValueError("APKG did not import the expected fields and card types")
                result.update(apkg_notes=len(notes), apkg_default_cards=len(notes))
            finally:
                fresh_apkg.close()
    return {**result, "desktop_rendering_and_tts_playback": "not_tested"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path)
    parser.add_argument("--apkg", type=Path)
    parser.add_argument("--previous-handoff", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.tsv, args.apkg, args.previous_handoff), indent=2))


if __name__ == "__main__":
    main()
