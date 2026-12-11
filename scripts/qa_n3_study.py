"""Verify study editions and upgrades using only disposable Anki collections."""

from collections import defaultdict
from contextlib import closing
from importlib.metadata import version
import json
from pathlib import Path

from scripts.n3_anki import assert_default_notes, collect_notes, import_tsv, read_tsv
from scripts.n3_beta_tags import read_plan
from scripts.n3_prototype import DECK as LEGACY_DECK, NOTE_TYPE
from scripts.qa_n3_anki import mark_review, schedule
from scripts.qa_n3_beta import (LOCAL_FIELDS, check_managed_tags, check_optional_cards, check_schedule, content,
                                load_package, local_note_state)


def verify_fresh(collection, expected: dict, model: tuple, model_id: int, tags: dict, root_deck: str) -> None:
    notes = collect_notes(collection)
    actual = content(collection, notes)
    if (set(notes) != set(expected) or actual["model"] != model
            or collection.models.by_name(NOTE_TYPE)["id"] != model_id):
        raise ValueError("Fresh import changed the scope or model of the study deck")
    grouped = defaultdict(list)
    for guid, note in notes.items():
        fields, deck, position = expected[guid]
        cards = note.cards()
        if len(cards) != 1 or actual["notes"][guid] != fields or set(note.tags) != tags[guid]:
            raise ValueError(f"Study import changed approved content, tags or default card count for {guid}")
        card = cards[0]
        if (card.ord, card.type, card.queue, card.reps, card.lapses, card.flags) != (0, 0, 0, 0, 0, 0):
            raise ValueError(f"Study export contains personal scheduling or a nondefault card for {guid}")
        if card.memory_state is not None or collection.decks.name(card.did) != deck:
            raise ValueError(f"Expected an unscheduled card in {deck} for {guid}")
        grouped[deck].append((card.due, position))

    for deck, ordering in grouped.items():
        due, positions = zip(*sorted(ordering))
        if len(due) != len(set(due)) or list(positions) != sorted(positions):
            raise ValueError(f"New cards are out of order for {deck}")
    expected_decks = sorted(grouped, key=lambda deck: min(position for _, position in grouped[deck]))
    actual_decks = [deck.name for deck in collection.decks.all_names_and_ids()
                    if deck.name.startswith(root_deck + "::")]
    if expected_decks != actual_decks:
        raise ValueError("The new-card unit sequence differs from the manifest")
    deck_id = collection.decks.id_for_name(root_deck)
    config = collection.decks.config_dict_for_deck_id(deck_id)
    if config["newGatherPriority"] != 0 or config["newSortOrder"] != 0:
        raise ValueError("Fresh profile must gather new cards by deck in the included order")
    if collection.db.scalar("select count(*) from revlog") or list(Path(collection.media.dir()).iterdir()):
        raise ValueError("Fresh study packages contain review history or media")


def reviewed_fixture(collection) -> None:
    """Create local tags and genuine review-state fields only in the disposable profile."""
    notes = collect_notes(collection)
    note = next(note for note in notes.values() if note["KanaEligible"])
    note["KanaOptIn"] = "yes"
    note["ListeningOptIn"] = "yes"
    note.add_tag("Personal::Fixture")
    note.add_tag("Priority::Personal")
    collection.update_note(note)
    cards = [card for note in notes.values() for card in collection.get_note(note.id).cards()]
    for position, card in enumerate(cards, 1):
        mark_review(collection, card, position)


def snapshot(collection) -> tuple[dict, dict, list]:
    notes = collect_notes(collection)
    cards = {card.id: (schedule(card), card.did, card.odid, card.odue)
             for note in notes.values() for card in note.cards()}
    return local_note_state(notes), cards, collection.db.all("select * from revlog order by id")


def assert_preserved(collection, before: tuple[dict, dict, list], expected: dict) -> dict:
    local, cards, history = before
    notes = collect_notes(collection)
    if set(notes) != set(expected) or any(local_note_state({guid: notes[guid]})[guid] != state
                                          for guid, state in local.items()):
        raise ValueError("Import changed an existing GUID, note ID, preference, tag or card ID")
    after = content(collection, notes)["notes"]
    for guid, (fields, _, _) in expected.items():
        if after[guid][:-len(LOCAL_FIELDS)] != fields[:-len(LOCAL_FIELDS)]:
            raise ValueError(f"Approved fields changed during import for {guid}")
    reviewed = {}
    for card_id, (data, deck, original_deck, original_due) in cards.items():
        card = collection.get_card(card_id)
        if (card.did, card.odid, card.odue) != (deck, original_deck, original_due):
            raise ValueError(f"Import relocated existing card {card_id}")
        reviewed[card_id] = data
    check_schedule(collection, reviewed, history)
    for guid in set(notes) - set(local):
        fields, deck, _ = expected[guid]
        cards_to_add = notes[guid].cards()
        if (after[guid] != fields or len(cards_to_add) != 1 or cards_to_add[0].queue != 0
                or collection.decks.name(cards_to_add[0].did) != deck):
            raise ValueError(f"A newly added card is out of scope or in the wrong unit for {guid}")
    return {"existing_guids_preserved": len(local), "existing_cards_preserved": len(cards),
            "review_logs_preserved": len(history), "new_default_cards": len(notes) - len(local)}


def import_keep_existing(collection, path: Path) -> None:
    from anki.import_export_pb2 import (
        IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_NEVER, ImportAnkiPackageOptions, ImportAnkiPackageRequest,
    )

    collection.import_anki_package(ImportAnkiPackageRequest(
        package_path=str(path.resolve()),
        options=ImportAnkiPackageOptions(
            update_notes=IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_NEVER,
            update_notetypes=IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_NEVER,
        ),
    ))
    if collection.db.list("pragma integrity_check") != ["ok"]:
        raise ValueError(f"Invalid study collection after {path.name}")


def verify_study_decks(output: Path, scratch: Path, beta_apkg: Path, manifest: dict, ordered: list[dict]) -> dict:
    from anki.collection import Collection

    units = manifest["study_units"]
    root_deck = manifest["deck"]
    full = output / manifest["full_package"]
    update = output / manifest["update_tsv"]
    tagged = output / manifest["managed_tag_plan"]
    _, rows = read_tsv(tagged)
    tags = {row[0]: set(row[-1].split()) for row in rows}

    def collection(name: str):
        return closing(Collection(str(scratch / f"qa-{name}.anki2")))

    with collection("beta") as legacy:
        load_package(legacy, beta_apkg)
        original = assert_default_notes(legacy, update, len(ordered))
        baseline = content(legacy, original)
        model_id = legacy.models.by_name(NOTE_TYPE)["id"]
        by_unit = defaultdict(dict)
        decks = {unit["id"]: unit["deck"] for unit in units}
        full_expected = {}
        for position, item in enumerate(ordered, 1):
            guid = item["guid"]
            unit_id = item["unit_id"]
            full_expected[guid] = by_unit[unit_id][guid] = (baseline["notes"][guid], decks[unit_id], position)
        legacy_expected = {guid: (fields, LEGACY_DECK, position)
                           for guid, (fields, _, position) in full_expected.items()}
        reviewed_fixture(legacy)
        legacy_state = snapshot(legacy)
        import_tsv(legacy, update)
        legacy_update = assert_preserved(legacy, legacy_state, legacy_expected)
        import_tsv(legacy, update)
        legacy_repeat = assert_preserved(legacy, legacy_state, legacy_expected)
        import_keep_existing(legacy, full)
        legacy_overlap = assert_preserved(legacy, legacy_state, legacy_expected)

    for unit in units:
        with collection(unit["id"]) as partial:
            load_package(partial, output / unit["file"])
            verify_fresh(partial, by_unit[unit["id"]], baseline["model"], model_id, tags, root_deck)

    samples = [units[0], units[len(units) // 2], units[-1]]
    with collection("partial-full") as partial:
        for unit in reversed(samples):
            import_keep_existing(partial, output / unit["file"])
        expected = {guid: data for unit in samples for guid, data in by_unit[unit["id"]].items()}
        verify_fresh(partial, expected, baseline["model"], model_id, tags, root_deck)
        reviewed_fixture(partial)
        local = snapshot(partial)
        import_keep_existing(partial, full)
        partial_full = assert_preserved(partial, local, full_expected)

    with collection("full") as fresh:
        load_package(fresh, full)
        verify_fresh(fresh, full_expected, baseline["model"], model_id, tags, root_deck)
        reviewed_fixture(fresh)
        local = snapshot(fresh)
        for unit in samples:
            import_keep_existing(fresh, output / unit["file"])
        full_partial = assert_preserved(fresh, local, full_expected)
        import_keep_existing(fresh, full)
        repeat = assert_preserved(fresh, local, full_expected)
        import_tsv(fresh, update)
        organized_update = assert_preserved(fresh, local, full_expected)

    with collection("tsv") as fresh:
        from scripts.n3_anki import configure_model

        configure_model(fresh)
        import_tsv(fresh, update)
        tsv_notes = assert_default_notes(fresh, update, len(ordered))
        if content(fresh, tsv_notes) != baseline or any(note.tags for note in tsv_notes.values()):
            raise ValueError("Tagless update data changed")
        managed = read_plan(tagged)
        tag_check = check_managed_tags(fresh, managed, set(managed))
        fronts = json.loads((output / "checkpoint/beta4-front-collisions.json").read_text(encoding="utf-8"))
        groups = fronts["beta"]["surface_groups_requiring_cues"]
        optional = check_optional_cards(fresh, collect_notes(fresh), groups)

    return {"backend_version": version("anki"), "fresh_full_notes": len(ordered),
            "fresh_unit_packages": {unit["id"]: unit["notes"] for unit in units},
            "full_and_partial_content_model_tags_order": "passed",
            "partial_to_full": partial_full, "full_to_partial": full_partial, "repeat_full": repeat,
            "tagless_update_beta4": legacy_update, "tagless_update_beta4_repeat": legacy_repeat,
            "tagless_update_study_layout": organized_update, "beta4_apkg_overlap_kept_legacy_deck": legacy_overlap,
            "optional_cards_and_tts_markup": optional, "managed_tags": tag_check,
            "human_linguistic_qa": "pending_phase6", "desktop_tts_playback": "pending_phase6"}
