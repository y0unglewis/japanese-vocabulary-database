"""Build an import-ready prototype through the pinned Anki backend."""

import argparse
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.collect_bebop import ROOT
from scripts.n3_prototype import DECK, FIELDS, LEGACY_FIELDS, NOTE_TYPE, PROTOTYPE_SIZE


TEMPLATE_DIR = "templates/anki/ocean-and-ember"
CARD_TYPES = (("Kanji Recognition", "kanji-front.html"), ("Kana Recognition", "kana-front.html"),
              ("Listening Recognition", "listening-front.html"))


def templates_from_repo(name: str) -> str:
    return (ROOT / TEMPLATE_DIR / name).read_text(encoding="utf-8")


def arrange_fields(manager, model, fields) -> None:
    for name in fields:
        if not any(field["name"] == name for field in model["flds"]):
            manager.add_field(model, manager.new_field(name))
    for position, name in enumerate(fields):
        if model["flds"][position]["name"] != name:
            field = next(field for field in model["flds"] if field["name"] == name)
            manager.reposition_field(model, field, position)


def configure_model(collection, *, legacy_reader=None) -> None:
    manager = collection.models
    existing = manager.by_name(NOTE_TYPE)
    model = existing or manager.new(NOTE_TYPE)
    read = legacy_reader or templates_from_repo
    arrange_fields(manager, model, LEGACY_FIELDS if legacy_reader else FIELDS)
    model["css"] = read("style.css")
    for ordinal, (name, front) in enumerate(CARD_TYPES[:2] if legacy_reader else CARD_TYPES):
        if ordinal >= len(model["tmpls"]):
            manager.add_template(model, manager.new_template(name))
        template = model["tmpls"][ordinal]
        if template["name"] != name:
            raise ValueError("Existing card template ordinals differ from the prototype")
        template["qfmt"] = read(front)
        template["afmt"] = read("back.html")
    if existing:
        manager.update_dict(model)
    else:
        manager.add(model)
    collection.decks.id(DECK)


def import_tsv(collection, path: Path):
    from anki.import_export_pb2 import ImportCsvRequest

    metadata = collection.get_csv_metadata(str(path.resolve()), None)
    if metadata.guid_column != 1 or metadata.notetype_column or not metadata.global_notetype.id:
        raise ValueError("Anki backend failed to detect the GUID or note-type header")
    return collection.import_csv(ImportCsvRequest(path=str(path.resolve()), metadata=metadata))


def read_tsv(path: Path) -> tuple[list[str], list[list[str]]]:
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    headers = [line for line in lines if line.startswith("#")]
    body = "".join(line for line in lines if not line.startswith("#"))
    return headers, list(csv.reader(io.StringIO(body), delimiter="\t"))


def collect_notes(collection) -> dict:
    notes = [collection.get_note(note_id) for note_id in collection.find_notes("")]
    result = {note.guid: note for note in notes}
    if len(notes) != len(result):
        raise ValueError("Anki collection contains duplicate note GUIDs")
    return result


def assert_default_notes(collection, tsv: Path, expected_count: int = PROTOTYPE_SIZE) -> dict:
    _, rows = read_tsv(tsv)
    notes = collect_notes(collection)
    if (len(notes) != expected_count or len(rows) != expected_count or set(notes) != {row[0] for row in rows}
            or any([card.ord for card in note.cards()] != [0] for note in notes.values())):
        raise ValueError(f"Expected {expected_count} unique GUIDs and one Kanji card per note")
    return notes


def export_apkg(tsv: Path, output: Path, expected_count: int = PROTOTYPE_SIZE) -> None:
    from anki.collection import Collection
    from anki.import_export_pb2 import ExportAnkiPackageOptions, ExportLimit

    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory() as directory:
        collection = Collection(str(Path(directory) / "prototype.anki2"))
        try:
            configure_model(collection)
            import_tsv(collection, tsv)
            assert_default_notes(collection, tsv, expected_count)
            exported = collection.export_anki_package(
                out_path=str(output.resolve()), options=ExportAnkiPackageOptions(),
                limit=ExportLimit(deck_id=collection.decks.id(DECK)),
            )
            if exported != expected_count:
                raise ValueError(f"Anki exported {exported} cards instead of {expected_count}")
        finally:
            collection.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tsv", type=Path)
    parser.add_argument("apkg", type=Path)
    args = parser.parse_args()
    export_apkg(args.tsv, args.apkg)


if __name__ == "__main__":
    main()
