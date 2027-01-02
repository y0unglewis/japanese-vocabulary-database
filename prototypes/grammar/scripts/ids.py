"""Deterministic identifiers for Ocean & Ember JLPT Grammar.

All IDs derive solely from the immutable grammar_id (e.g. 'oe-grm-001'),
never from row order, translations, or mutable display text.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

_BASE91_CHARS = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~"
)


def _base91_from_int(value: int, length: int = 10) -> str:
    out: list[str] = []
    for _ in range(length):
        value, rem = divmod(value, len(_BASE91_CHARS))
        out.append(_BASE91_CHARS[rem])
    return "".join(out)


def make_guid(grammar_id: str) -> str:
    digest = hashlib.sha256(f"ocean-ember-grammar:guid:{grammar_id}".encode("utf-8")).digest()
    return _base91_from_int(int.from_bytes(digest[:8], "big"), 10)


def make_note_id(grammar_id: str) -> int:
    digest = hashlib.sha256(f"ocean-ember-grammar:nid:{grammar_id}".encode("utf-8")).digest()
    offset = int.from_bytes(digest[:4], "big") % 100_000_000
    return int(CONFIG["id_ranges"]["note_id_base"]) + offset


def make_card_id(grammar_id: str, card_ord: int = 0) -> int:
    digest = hashlib.sha256(f"ocean-ember-grammar:cid:{grammar_id}:{card_ord}".encode("utf-8")).digest()
    offset = int.from_bytes(digest[:4], "big") % 100_000_000
    return int(CONFIG["id_ranges"]["card_id_base"]) + offset


def deck_name_for_lesson(lesson: int) -> str:
    if 1 <= lesson <= 25:
        return f"日本語::JLPT N5::文法 Grammar::Lesson {lesson:02d}"
    if 26 <= lesson <= 50:
        return f"日本語::JLPT N4::文法 Grammar::Lesson {lesson:02d}"
    raise ValueError(f"Lesson out of range 1..50: {lesson}")


def deck_id_for_lesson(lesson: int) -> int:
    if 1 <= lesson <= 25:
        return int(CONFIG["deck_hierarchy"]["n5_lesson_id_base"]) + lesson
    if 26 <= lesson <= 50:
        return int(CONFIG["deck_hierarchy"]["n4_lesson_id_base"]) + lesson
    raise ValueError(f"Lesson out of range 1..50: {lesson}")


def qa_fixture_deck() -> tuple[str, int]:
    info = CONFIG["deck_hierarchy"]["qa_fixture"]
    return info["name"], int(info["id"])


def all_grammar_reserved_ids() -> set[int]:
    dh = CONFIG["deck_hierarchy"]
    ids = {
        int(CONFIG["note_type_id"]),
        int(dh["root"]["id"]),
        int(dh["n5_root"]["id"]),
        int(dh["n5_grammar"]["id"]),
        int(dh["n4_root"]["id"]),
        int(dh["n4_grammar"]["id"]),
        int(dh["qa_fixture"]["id"]),
    }
    for lesson in range(1, 51):
        ids.add(deck_id_for_lesson(lesson))
    return ids


def assert_no_vocab_collisions(candidate_ids: Iterable[int] | None = None) -> None:
    vocab_ids = {int(v) for v in CONFIG["reserved_vocabulary_ids"]}
    check_ids = set(candidate_ids) if candidate_ids is not None else all_grammar_reserved_ids()
    overlap = vocab_ids & check_ids
    if overlap:
        raise ValueError(f"ID collision with vocabulary artifacts: {sorted(overlap)}")


def anki_field_checksum(first_field: str) -> int:
    """Anki's 32-bit unsigned integer checksum over the sort field."""
    digest = hashlib.sha1(first_field.encode("utf-8")).hexdigest()
    return int(digest[:8], 16)
