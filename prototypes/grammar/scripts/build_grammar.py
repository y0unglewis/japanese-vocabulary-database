"""Deterministic stdlib TSV and APKG builder for Ocean & Ember JLPT Grammar.

Every export uses the same immutable note GUID, note ID, card ID, model ID,
and primary lesson deck ID so importing individual lessons followed by a full
deck updates notes in place without creating duplicates.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ids import (
    CONFIG,
    anki_field_checksum,
    assert_no_vocab_collisions,
    deck_id_for_lesson,
    deck_name_for_lesson,
    make_card_id,
    make_note_id,
    qa_fixture_deck,
)
from render_fields import FIELD_NAMES, entry_to_fields, entry_to_tags

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"
TPL_DIR = ROOT / "templates"


def _make_deck_obj(did: int, name: str, desc: str, mod: int) -> dict[str, Any]:
    return {
        "id": did,
        "name": name,
        "desc": desc,
        "mod": mod,
        "usn": -1,
        "lrnToday": [0, 0],
        "revToday": [0, 0],
        "newToday": [0, 0],
        "timeToday": [0, 0],
        "collapsed": False,
        "browserCollapsed": False,
        "conf": 1,
        "extendNew": 0,
        "extendRev": 0,
        "dyn": 0,
    }


def _make_default_dconf() -> dict[str, Any]:
    return {
        "1": {
            "id": 1,
            "mod": 0,
            "name": "Default",
            "usn": 0,
            "maxTaken": 60,
            "autoplay": False,
            "timer": 0,
            "replayq": True,
            "new": {"bury": False, "delays": [1, 10], "initialFactor": 2500, "ints": [1, 4, 0], "order": 1, "perDay": 20},
            "rev": {"bury": False, "ease4": 1.3, "ivlFct": 1, "maxIvl": 36500, "perDay": 200, "hardFactor": 1.2},
            "lapse": {"delays": [10], "leechAction": 1, "leechFails": 8, "minInt": 1, "mult": 0},
            "dyn": False,
        }
    }


def _make_default_conf(model_id: int) -> dict[str, Any]:
    return {
        "activeDecks": [1],
        "curDeck": 1,
        "newSpread": 0,
        "collapseTime": 1200,
        "timeLim": 0,
        "estTimes": True,
        "dueCounts": True,
        "curModel": str(model_id),
        "nextPos": 1,
        "sortType": "noteFld",
        "sortBackwards": False,
        "addToCur": True,
        "dayLearnFirst": False,
        "newBury": False,
    }


def _create_tables(cur: sqlite3.Cursor) -> None:
    cur.executescript(
        """
        CREATE TABLE col (
            id integer primary key, crt integer not null, mod integer not null,
            scm integer not null, ver integer not null, dty integer not null,
            usn integer not null, ls integer not null, conf text not null,
            models text not null, decks text not null, dconf text not null,
            tags text not null
        );
        CREATE TABLE notes (
            id integer primary key, guid text not null, mid integer not null,
            mod integer not null, usn integer not null, tags text not null,
            flds text not null, sfld integer not null, csum integer not null,
            flags integer not null, data text not null
        );
        CREATE TABLE cards (
            id integer primary key, nid integer not null, did integer not null,
            ord integer not null, mod integer not null, usn integer not null,
            type integer not null, queue integer not null, due integer not null,
            ivl integer not null, factor integer not null, reps integer not null,
            lapses integer not null, left integer not null, odue integer not null,
            odid integer not null, flags integer not null, data text not null
        );
        CREATE TABLE revlog (
            id integer primary key, cid integer not null, usn integer not null,
            ease integer not null, ivl integer not null, lastIvl integer not null,
            factor integer not null, time integer not null, type integer not null
        );
        CREATE TABLE graves (
            usn integer not null, oid integer not null, type integer not null
        );
        CREATE INDEX ix_notes_usn ON notes (usn);
        CREATE INDEX ix_notes_csum ON notes (csum);
        CREATE INDEX ix_cards_usn ON cards (usn);
        CREATE INDEX ix_cards_nid ON cards (nid);
        CREATE INDEX ix_cards_sched ON cards (did, queue, due);
        CREATE INDEX ix_revlog_usn ON revlog (usn);
        CREATE INDEX ix_revlog_cid ON revlog (cid);
        """
    )


def _load_model() -> dict[str, Any]:
    nt = json.loads((TPL_DIR / "notetype.json").read_text(encoding="utf-8"))
    nt["tmpls"][0]["qfmt"] = (TPL_DIR / "front.html").read_text(encoding="utf-8")
    nt["tmpls"][0]["afmt"] = (TPL_DIR / "back.html").read_text(encoding="utf-8")
    nt["css"] = (TPL_DIR / "style.css").read_text(encoding="utf-8")
    return nt


def _deck_assignment(entry: dict[str, Any], use_qa_deck: bool) -> tuple[str, int]:
    if use_qa_deck:
        return qa_fixture_deck()
    lesson = int(entry["minna_lesson"])
    return deck_name_for_lesson(lesson), deck_id_for_lesson(lesson)


def export_tsv(
    entries: list[dict[str, Any]],
    inv_lookup: dict[str, dict[str, Any]],
    out_path: Path,
    use_qa_deck: bool = False,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        f.write("#separator:tab\n")
        f.write("#html:true\n")
        f.write("#guid column:1\n")
        f.write("#notetype column:2\n")
        f.write("#deck column:3\n")
        f.write(f"#tags column:{len(FIELD_NAMES) + 4}\n")
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        for entry in entries:
            deck_name, _ = _deck_assignment(entry, use_qa_deck)
            fields = entry_to_fields(entry, inv_lookup)
            tags = " ".join(entry_to_tags(entry, inv_lookup.get(entry["grammar_id"])))
            guid = entry["guid"]
            # Anki's TSV importer treats unquoted lines starting with '#' as comments.
            if guid.startswith("#"):
                f.write(f'"{guid}"\t')
                w.writerow([CONFIG["note_type_name"], deck_name, *[fields[name] for name in FIELD_NAMES], tags])
            else:
                row = [guid, CONFIG["note_type_name"], deck_name]
                row.extend(fields[name] for name in FIELD_NAMES)
                row.append(tags)
                w.writerow(row)


def export_apkg(
    entries: list[dict[str, Any]],
    inv_lookup: dict[str, dict[str, Any]],
    out_path: Path,
    use_qa_deck: bool = False,
) -> None:
    assert_no_vocab_collisions()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    mod = int(CONFIG["build_mod"])
    crt = mod - 86400
    model = _load_model()
    mid = int(model["id"])
    zip_dt = tuple(CONFIG["zip_date_time"])

    desc = (
        f"Ocean & Ember JLPT Grammar v{CONFIG['version']}. "
        "Independently authored personal-study recognition deck. "
        "Not an official JLPT syllabus."
    )

    decks: dict[str, dict[str, Any]] = {
        "1": _make_deck_obj(1, "Default", "", 0),
    }
    dh = CONFIG["deck_hierarchy"]
    for key in ("root", "n5_root", "n5_grammar", "n4_root", "n4_grammar"):
        d_info = dh[key]
        if any(
            (not use_qa_deck and ((key.startswith("n5") and e["minna_lesson"] <= 25) or (key.startswith("n4") and e["minna_lesson"] >= 26) or key == "root"))
            for e in entries
        ):
            decks[str(d_info["id"])] = _make_deck_obj(int(d_info["id"]), d_info["name"], desc, mod)

    if use_qa_deck:
        qname, qid = qa_fixture_deck()
        decks[str(dh["root"]["id"])] = _make_deck_obj(int(dh["root"]["id"]), dh["root"]["name"], desc, mod)
        decks[str(qid)] = _make_deck_obj(qid, qname, "Representative later N5/N4 QA fixture (not yet accepted pilot).", mod)

    with tempfile.TemporaryDirectory() as td:
        db_path = Path(td) / "collection.anki21"
        conn = sqlite3.connect(str(db_path))
        cur = conn.cursor()
        _create_tables(cur)

        sorted_entries = sorted(entries, key=lambda e: (int(e["minna_lesson"]), e["grammar_id"]))
        for due_pos, entry in enumerate(sorted_entries, start=1):
            gid = entry["grammar_id"]
            nid = make_note_id(gid)
            cid = make_card_id(gid, 0)
            dname, did = _deck_assignment(entry, use_qa_deck)
            if str(did) not in decks:
                decks[str(did)] = _make_deck_obj(did, dname, desc, mod)

            fields = entry_to_fields(entry, inv_lookup)
            flds_str = "\x1f".join(fields[name] for name in FIELD_NAMES)
            sfld = fields["pattern_ja"]
            tags_list = entry_to_tags(entry, inv_lookup.get(gid))
            tags_str = f" {' '.join(tags_list)} " if tags_list else ""
            csum = anki_field_checksum(sfld)

            cur.execute(
                "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (nid, entry["guid"], mid, mod, -1, tags_str, flds_str, sfld, csum, 0, ""),
            )
            cur.execute(
                "INSERT INTO cards VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (cid, nid, did, 0, mod, -1, 0, 0, due_pos, 0, 0, 0, 0, 0, 0, 0, 0, ""),
            )

        cur.execute(
            "INSERT INTO col VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                1,
                crt,
                mod * 1000,
                mod * 1000,
                11,
                0,
                -1,
                0,
                json.dumps(_make_default_conf(mid), ensure_ascii=False, sort_keys=True),
                json.dumps({str(mid): model}, ensure_ascii=False, sort_keys=True),
                json.dumps(decks, ensure_ascii=False, sort_keys=True),
                json.dumps(_make_default_dconf(), ensure_ascii=False, sort_keys=True),
                "{}",
            ),
        )
        conn.commit()
        integrity = cur.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            conn.close()
            raise RuntimeError(f"SQLite integrity check failed: {integrity}")
        conn.close()

        db_bytes = db_path.read_bytes()

    with zipfile.ZipFile(out_path, "w") as zout:
        def put(name: str, data: bytes, method: int = zipfile.ZIP_STORED) -> None:
            zi = zipfile.ZipInfo(name, date_time=zip_dt)
            zi.compress_type = method
            zi.external_attr = 0o644 << 16
            zout.writestr(zi, data)

        put("meta", b"\x08\x02")
        put("collection.anki21", db_bytes, zipfile.ZIP_DEFLATED)
        put("collection.anki2", db_bytes, zipfile.ZIP_DEFLATED)
        put("media", b"{}")


N5_BATCH_FILES = (
    "pilot_l01_l05.json",
    "n5_l06_l10.json",
    "n5_l11_l15.json",
    "n5_l16_l20.json",
    "n5_l21_l25.json",
)


def load_n5_entries() -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for fname in N5_BATCH_FILES:
        path = DATA_DIR / fname
        if not path.exists():
            continue
        for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            gid = entry["grammar_id"]
            if gid in seen:
                raise ValueError(f"Duplicate N5 grammar_id across batch files: {gid}")
            seen.add(gid)
            result.append(entry)
    return result


def load_entries(scope: str, lesson: int | None = None) -> tuple[list[dict[str, Any]], bool]:
    pilot_path = DATA_DIR / "pilot_l01_l05.json"
    qa_path = DATA_DIR / "qa_fixture.json"
    pilot = json.loads(pilot_path.read_text(encoding="utf-8"))["entries"] if pilot_path.exists() else []
    n5_all = load_n5_entries()
    qa = json.loads(qa_path.read_text(encoding="utf-8"))["entries"] if qa_path.exists() else []

    if scope == "pilot":
        return pilot, False
    if scope == "qa-fixture":
        return qa, True
    if scope == "lesson":
        if lesson is None:
            raise ValueError("--lesson required when --scope lesson")
        return [e for e in n5_all if e["minna_lesson"] == lesson], False
    if scope == "n5":
        return [e for e in n5_all if e["minna_lesson"] <= 25], False
    if scope == "n4":
        return [e for e in n5_all if e["minna_lesson"] >= 26], False
    if scope == "combined":
        n5_ids = {e["grammar_id"] for e in n5_all}
        overlap = n5_ids & {e["grammar_id"] for e in qa}
        if overlap:
            raise ValueError(f"Unpromoted overlap between N5 and qa_fixture: {sorted(overlap)}")
        return n5_all + qa, False
    raise ValueError(f"Unknown scope: {scope}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Ocean & Ember JLPT Grammar TSV/APKG artifacts.")
    parser.add_argument("--scope", choices=["pilot", "qa-fixture", "lesson", "n5", "n4", "combined"], default="pilot")
    parser.add_argument("--lesson", type=int)
    parser.add_argument("--tsv", type=Path)
    parser.add_argument("--apkg", type=Path)
    args = parser.parse_args()

    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}
    entries, use_qa = load_entries(args.scope, args.lesson)
    if not entries:
        print(f"No implemented entries found for scope={args.scope} lesson={args.lesson}", file=sys.stderr)
        return 1
    if args.tsv:
        export_tsv(entries, inv_lookup, args.tsv, use_qa_deck=use_qa)
        print(f"Wrote TSV: {args.tsv} ({len(entries)} notes)")
    if args.apkg:
        export_apkg(entries, inv_lookup, args.apkg, use_qa_deck=use_qa)
        print(f"Wrote APKG: {args.apkg} ({len(entries)} notes, {len(entries)} cards)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
