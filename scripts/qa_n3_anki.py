"""Exercise TSV import and same-GUID updates in a disposable Anki backend collection."""

import argparse
import csv
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.collect_bebop import ROOT
from scripts.n3_prototype import DECK, FIELDS, NOTE_TYPE, PROTOTYPE_SIZE, TSV_FIELDS


def create_model(collection) -> None:
    directory = ROOT / "templates/anki/ocean-and-ember"
    manager = collection.models
    model = manager.new(NOTE_TYPE)
    model["css"] = (directory / "style.css").read_text(encoding="utf-8")
    for field in FIELDS:
        manager.add_field(model, manager.new_field(field))
    for name, front in (("Kanji Recognition", "kanji-front.html"), ("Kana Recognition", "kana-front.html")):
        template = manager.new_template(name)
        template["qfmt"] = (directory / front).read_text(encoding="utf-8")
        template["afmt"] = (directory / "back.html").read_text(encoding="utf-8")
        manager.add_template(model, template)
    manager.add(model)
    collection.decks.id(DECK)


def import_file(collection, path: Path):
    from anki.import_export_pb2 import ImportCsvRequest

    metadata = collection.get_csv_metadata(str(path), None)
    if metadata.guid_column != 1 or metadata.notetype_column or not metadata.global_notetype.id:
        raise ValueError("Anki backend failed to detect the GUID or note-type header")
    return collection.import_csv(ImportCsvRequest(path=str(path), metadata=metadata))


def schedule(card) -> dict:
    state = card.memory_state.SerializeToString() if card.memory_state is not None else None
    return {"memory_state": state, **{name: getattr(card, name)
                                     for name in ("id", "queue", "type", "due", "ivl", "factor", "reps", "lapses")}}


def check(path: Path) -> dict:
    from anki.cards_pb2 import FsrsMemoryState
    from anki.collection import Collection

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    headers = [line for line in lines if line.startswith("#")]
    notes = list(csv.reader(io.StringIO("".join(line for line in lines if not line.startswith("#"))), delimiter="\t"))
    updated = next(row for row in notes if row[1] != row[2])
    guid = updated[0]
    english_index = 1 + TSV_FIELDS.index("English")
    original_english = updated[english_index]
    with TemporaryDirectory() as temporary:
        directory = Path(temporary)
        collection = Collection(str(directory / "isolated.anki2"))
        try:
            create_model(collection)
            import_file(collection, path.resolve())
            imported = {collection.get_note(note_id).guid: collection.get_note(note_id)
                        for note_id in collection.find_notes("")}
            if set(imported) != {row[0] for row in notes} or len(imported) != PROTOTYPE_SIZE:
                raise ValueError("Anki backend import did not create all 50 expected GUIDs")
            if sum(len(note.cards()) for note in imported.values()) != PROTOTYPE_SIZE:
                raise ValueError("Kana opt-in generated cards in the default import")
            note = imported[guid]
            card, = note.cards()
            card.queue, card.type, card.due = 2, 2, 123
            card.ivl, card.factor, card.reps, card.lapses = 21, 2400, 4, 1
            card.memory_state = FsrsMemoryState(stability=14, difficulty=5)
            collection.update_card(card)
            expected_schedule = schedule(collection.get_card(card.id))
            if not expected_schedule["memory_state"]:
                raise ValueError("The test collection did not store the fixture FSRS memory state")

            changed_value = "QA update to the same English gloss field"
            updated[english_index] = changed_value
            update_path = directory / "same-guids.tsv"
            with update_path.open("w", encoding="utf-8", newline="") as stream:
                stream.writelines(headers)
                csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(notes)
            import_file(collection, update_path)
            reread = collection.get_note(note.id)
            if reread.guid != guid or reread["English"] != changed_value or len(collection.find_notes("")) != PROTOTYPE_SIZE:
                raise ValueError("Same-GUID TSV did not update the existing Anki note")
            if schedule(collection.get_card(card.id)) != expected_schedule:
                raise ValueError("The same-GUID update changed the existing review schedule")
            reread["KanaOptIn"] = "yes"
            collection.update_note(reread)
            ordinals = sorted(item.ord for item in collection.get_note(note.id).cards())
            if ordinals != [0, 1] or schedule(collection.get_card(card.id)) != expected_schedule:
                raise ValueError("Enabling Kana recognition changed the existing card or failed to create the optional card")
            after_opt_in = {item.ord: schedule(item) for item in collection.get_note(note.id).cards()}
            import_file(collection, path.resolve())
            reread = collection.get_note(note.id)
            if (reread["KanaOptIn"] != "yes"
                    or {item.ord: schedule(item) for item in reread.cards()} != after_opt_in
                    or reread["English"] != original_english):
                raise ValueError("The same-GUID update failed to preserve the learner's Kana preference and cards")
            return {"notes_imported": len(imported), "default_cards": PROTOTYPE_SIZE, "same_guid_update": "passed",
                    "review_schedule_preserved": True, "fsrs_memory_state_preserved": True,
                    "kana_opt_in_passed": True, "kana_opt_in_preserved_on_update": True,
                    "desktop_tts_playback": "not_tested"}
        finally:
            collection.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.tsv), indent=2))


if __name__ == "__main__":
    main()
