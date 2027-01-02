"""Validation, rendering, APKG integrity, and import-compatibility tests for Ocean & Ember Grammar v0.1.0."""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import sqlite3
import sys
import tempfile
import unicodedata
import unittest
import zipfile
from pathlib import Path

GRAMMAR_ROOT = Path(__file__).resolve().parents[1] / "prototypes" / "grammar"
SCRIPTS_DIR = GRAMMAR_ROOT / "scripts"
DATA_DIR = GRAMMAR_ROOT / "data"
TPL_DIR = GRAMMAR_ROOT / "templates"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import export_apkg, export_tsv
from ids import (
    CONFIG,
    all_grammar_reserved_ids,
    assert_no_vocab_collisions,
    deck_id_for_lesson,
    make_card_id,
    make_guid,
    make_note_id,
)
from render_fields import FIELD_NAMES, entry_to_fields, render_template
from validate_grammar import validate_coverage_matrix, validate_entries, validate_inventory


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read_apkg(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise AssertionError(f"Corrupt ZIP entry: {bad}")
        with tempfile.TemporaryDirectory() as td:
            zf.extract("collection.anki21", td)
            conn = sqlite3.connect(str(Path(td) / "collection.anki21"))
            integ = conn.execute("PRAGMA integrity_check").fetchone()[0]
            notes = conn.execute(
                "SELECT id, guid, mid, mod, usn, tags, flds, sfld, csum, flags, data FROM notes ORDER BY id"
            ).fetchall()
            cards = conn.execute(
                "SELECT id, nid, did, ord, mod, usn, type, queue, due, ivl, factor, reps, lapses, left, odue, odid, flags, data FROM cards ORDER BY id"
            ).fetchall()
            revlog_count = conn.execute("SELECT count(*) FROM revlog").fetchone()[0]
            col = conn.execute("SELECT conf, models, decks FROM col").fetchone()
            conn.close()
    return {
        "integrity": integ,
        "notes": notes,
        "cards": cards,
        "revlog_count": revlog_count,
        "models": json.loads(col[1]),
        "decks": json.loads(col[2]),
    }


class GrammarFoundationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
        cls.inv_lookup = {e["grammar_id"]: e for e in cls.inv["entries"]}
        cls.pilot = json.loads((DATA_DIR / "pilot_l01_l05.json").read_text(encoding="utf-8"))["entries"]
        cls.qa = json.loads((DATA_DIR / "qa_fixture.json").read_text(encoding="utf-8"))["entries"]
        cls.front_tpl = (TPL_DIR / "front.html").read_text(encoding="utf-8")
        cls.back_tpl = (TPL_DIR / "back.html").read_text(encoding="utf-8")

    def test_inventory_and_coverage_matrix(self) -> None:
        self.assertEqual(validate_inventory(self.inv), [])
        self.assertEqual(validate_coverage_matrix(self.inv, DATA_DIR / "coverage_matrix.tsv"), [])
        self.assertEqual(self.inv["counts"]["n5_l01_l25"], 118)
        self.assertEqual(self.inv["counts"]["n4_l26_l50"], 109)
        self.assertEqual(self.inv["counts"]["pilot_ready"], 27)
        self.assertEqual(self.inv["counts"]["qa_fixture"], 6)

    def test_pilot_and_qa_fixture_schema_and_pedagogy(self) -> None:
        self.assertEqual(len(self.pilot), 27)
        self.assertEqual(len(self.qa), 6)
        self.assertEqual(validate_entries(self.pilot, self.inv_lookup, "pilot"), [])
        self.assertEqual(validate_entries(self.qa, self.inv_lookup, "qa_fixture"), [])
        # Ensure later QA fixture stays separate from L01-L05 pilot
        pilot_ids = {e["grammar_id"] for e in self.pilot}
        qa_ids = {e["grammar_id"] for e in self.qa}
        self.assertFalse(pilot_ids & qa_ids)
        for req_qa in ("oe-grm-072", "oe-grm-091", "oe-grm-124", "oe-grm-160", "oe-grm-171", "oe-grm-183"):
            self.assertIn(req_qa, qa_ids)

    def test_stable_ids_and_duplicate_detection(self) -> None:
        first = self.pilot[0]
        modified = copy.deepcopy(first)
        modified["meaning_en"] = "Changed English display text"
        modified["meaning_vi"] = "Nghĩa tiếng Việt đã thay đổi"
        self.assertEqual(make_guid(first["grammar_id"]), make_guid(modified["grammar_id"]))
        self.assertEqual(make_note_id(first["grammar_id"]), make_note_id(modified["grammar_id"]))
        self.assertEqual(make_card_id(first["grammar_id"], 0), make_card_id(modified["grammar_id"], 0))

        # Duplicate detection must flag repeated entries
        dup_list = [first, copy.deepcopy(first)]
        errs = validate_entries(dup_list, self.inv_lookup, "dup_test")
        self.assertTrue(any("duplicate" in e.lower() for e in errs))

    def test_unicode_nfc_and_no_vocab_id_collisions(self) -> None:
        assert_no_vocab_collisions()
        grammar_ids = all_grammar_reserved_ids()
        vocab_ids = set(CONFIG["reserved_vocabulary_ids"])
        self.assertFalse(grammar_ids & vocab_ids)
        for entry in self.pilot + self.qa:
            self.assertEqual(entry["pattern_ja"], unicodedata.normalize("NFC", entry["pattern_ja"]))
            for ex in entry["examples"]:
                self.assertEqual(ex["ja"], unicodedata.normalize("NFC", ex["ja"]))
                self.assertTrue(ex["en"].strip())
                self.assertTrue(ex["vi"].strip())

    def test_front_no_leakage_and_back_no_empty_sections(self) -> None:
        for entry in self.pilot + self.qa:
            fields = entry_to_fields(entry, self.inv_lookup)
            front = render_template(self.front_tpl, fields)
            back = render_template(self.back_tpl, fields)
            self.assertIn(entry["pattern_ja"], front)
            self.assertNotIn(entry["meaning_en"], front)
            self.assertNotIn(entry["meaning_vi"], front)
            self.assertNotIn(entry["explanation_en"], front)
            self.assertNotIn(entry["examples"][0]["ja"], front)
            self.assertNotIn("block-audio", back)
            self.assertIn("block-examples", back)
            self.assertIn("block-formation", back)

        # Verify audio section renders only when valid audio exists
        with_audio = copy.deepcopy(self.pilot[0])
        with_audio["examples"][0]["audio"] = "oeg_test_001.mp3"
        fields_audio = entry_to_fields(with_audio, self.inv_lookup)
        back_audio = render_template(self.back_tpl, fields_audio)
        self.assertIn("block-audio", back_audio)
        self.assertIn('<audio controls preload="none" src="oeg_test_001.mp3"></audio>', back_audio)

    def test_offline_css_no_external_resources(self) -> None:
        css = (TPL_DIR / "style.css").read_text(encoding="utf-8")
        self.assertNotIn("http://", css)
        self.assertNotIn("https://", css)
        self.assertNotIn("@import", css)
        self.assertNotIn("<script", self.front_tpl.lower())
        self.assertNotIn("<script", self.back_tpl.lower())

    def test_apkg_integrity_and_deterministic_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p1 = Path(td) / "pilot1.apkg"
            p2 = Path(td) / "pilot2.apkg"
            tsv = Path(td) / "pilot.tsv"
            export_apkg(self.pilot, self.inv_lookup, p1)
            export_apkg(self.pilot, self.inv_lookup, p2)
            export_tsv(self.pilot, self.inv_lookup, tsv)

            # Two consecutive builds on the same host must be byte-identical
            self.assertEqual(_sha256_file(p1), _sha256_file(p2))

            info = _read_apkg(p1)
            self.assertEqual(info["integrity"], "ok")
            self.assertEqual(len(info["notes"]), 27)
            self.assertEqual(len(info["cards"]), 27)
            self.assertEqual({c[3] for c in info["cards"]}, {0})
            self.assertEqual(info["revlog_count"], 0)
            self.assertIn(str(CONFIG["note_type_id"]), info["models"])
            self.assertEqual(len(info["models"][str(CONFIG["note_type_id"])]["tmpls"]), 1)

            # Verify TSV header & row count
            lines = tsv.read_text(encoding="utf-8").splitlines()
            data_lines = [ln for ln in lines if not ln.startswith("#")]
            self.assertEqual(len(data_lines), 27)
            sample_cols = next(csv.reader([data_lines[0]], delimiter="\t"))
            self.assertEqual(len(sample_cols), len(FIELD_NAMES) + 4)

    def test_individual_lessons_and_full_import_compat_simulation(self) -> None:
        """Simulate importing L01-L05 individually, adding review state, then updating from full pilot APKG."""
        expected_counts = {1: 6, 2: 5, 3: 5, 4: 6, 5: 5}
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            merged_db = td_path / "merged.anki2"
            conn = sqlite3.connect(str(merged_db))
            conn.executescript(
                """
                CREATE TABLE notes (id integer primary key, guid text unique not null, flds text not null, mod integer not null);
                CREATE TABLE cards (id integer primary key, nid integer not null, did integer not null, ivl integer not null, reps integer not null);
                CREATE TABLE revlog (id integer primary key, cid integer not null, ease integer not null);
                """
            )
            # Import individual lessons 1..5
            for lesson, expected in expected_counts.items():
                l_entries = [e for e in self.pilot if e["minna_lesson"] == lesson]
                self.assertEqual(len(l_entries), expected)
                apkg = td_path / f"l{lesson:02d}.apkg"
                export_apkg(l_entries, self.inv_lookup, apkg)
                info = _read_apkg(apkg)
                self.assertEqual(info["integrity"], "ok")
                self.assertEqual(len(info["notes"]), expected)
                self.assertEqual(len(info["cards"]), expected)
                self.assertEqual({c[2] for c in info["cards"]}, {deck_id_for_lesson(lesson)})
                for n in info["notes"]:
                    conn.execute("INSERT INTO notes VALUES (?,?,?,?)", (n[0], n[1], n[6], n[3]))
                for c in info["cards"]:
                    conn.execute("INSERT INTO cards VALUES (?,?,?,?,?)", (c[0], c[1], c[2], 0, 0))

            # Simulate review history on the first card
            first_cid = conn.execute("SELECT id FROM cards ORDER BY id LIMIT 1").fetchone()[0]
            conn.execute("UPDATE cards SET ivl=14, reps=4 WHERE id=?", (first_cid,))
            conn.execute("INSERT INTO revlog VALUES (1001, ?, 3)", (first_cid,))
            conn.commit()

            # Build full pilot APKG and apply GUID-keyed update (matching Anki update semantics)
            full_apkg = td_path / "full_pilot.apkg"
            export_apkg(self.pilot, self.inv_lookup, full_apkg)
            full_info = _read_apkg(full_apkg)
            for n in full_info["notes"]:
                existing = conn.execute("SELECT id FROM notes WHERE guid=?", (n[1],)).fetchone()
                self.assertIsNotNone(existing, f"Expected existing GUID {n[1]} with no duplicate insert")
                conn.execute("UPDATE notes SET flds=?, mod=? WHERE guid=?", (n[6], n[3] + 1, n[1]))
            conn.commit()

            # Verify zero duplicates & review history preserved
            self.assertEqual(conn.execute("SELECT count(*) FROM notes").fetchone()[0], 27)
            self.assertEqual(conn.execute("SELECT count(*) FROM cards").fetchone()[0], 27)
            ivl, reps = conn.execute("SELECT ivl, reps FROM cards WHERE id=?", (first_cid,)).fetchone()
            self.assertEqual((ivl, reps), (14, 4))
            self.assertEqual(conn.execute("SELECT count(*) FROM revlog").fetchone()[0], 1)
            conn.close()

    def test_qa_fixture_apkg_separate_deck(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            qa_apkg = Path(td) / "qa.apkg"
            export_apkg(self.qa, self.inv_lookup, qa_apkg, use_qa_deck=True)
            info = _read_apkg(qa_apkg)
            self.assertEqual(info["integrity"], "ok")
            self.assertEqual(len(info["notes"]), 6)
            self.assertEqual(len(info["cards"]), 6)
            qa_did = str(CONFIG["deck_hierarchy"]["qa_fixture"]["id"])
            self.assertIn(qa_did, info["decks"])
            self.assertEqual({c[2] for c in info["cards"]}, {int(qa_did)})

    def test_offline_html_previews(self) -> None:
        from build_previews import PREVIEW_GROUPS, build_previews

        with tempfile.TemporaryDirectory() as td:
            paths = build_previews(Path(td))
            for key in ("index", "desktop", "mobile"):
                html_text = paths[key].read_text(encoding="utf-8")
                self.assertNotIn("http://", html_text)
                self.assertNotIn("https://", html_text)
                self.assertNotIn("<script", html_text.lower())
                self.assertNotIn("{{", html_text)
            desktop = paths["desktop"].read_text(encoding="utf-8")
            mobile = paths["mobile"].read_text(encoding="utf-8")
            for group_name, gids in PREVIEW_GROUPS:
                self.assertIn(group_name, desktop)
                self.assertIn(group_name, mobile)
                for gid in gids:
                    self.assertIn(gid, desktop)
                    self.assertIn(gid, mobile)
            self.assertIn("width: 900px;", desktop)
            self.assertIn("width: 390px;", mobile)
