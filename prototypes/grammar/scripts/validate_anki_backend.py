"""Live Anki Python backend verification for Ocean & Ember JLPT Grammar v0.1.0.

Requires the official `anki` Python package (run inside an isolated venv).
Tests in throwaway temporary collections only; never touches a user's live collection.
"""
from __future__ import annotations

import copy
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import export_apkg, load_entries
from ids import CONFIG, deck_id_for_lesson, qa_fixture_deck

ROOT = SCRIPTS_DIR.parent
DATA_DIR = ROOT / "data"

N5_VOCAB_APKG = Path(r"C:\Users\LEWIS\Downloads\ocean-and-ember-jlpt-n5-v0.6.0.apkg")
N4_VOCAB_APKG = Path(r"C:\Users\LEWIS\Downloads\N4_FINAL_ocean-and-ember-jlpt-n4-v0.6.0.apkg")


def main() -> int:
    try:
        from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest
        from anki.import_export_pb2 import ImportAnkiPackageUpdateCondition
        import anki.buildinfo as buildinfo
    except ImportError as exc:
        print(f"SKIP: official `anki` package is not installed ({exc}).")
        return 2

    print(f"Anki backend version: {buildinfo.version}")
    inv = json.loads((DATA_DIR / "inventory.json").read_text(encoding="utf-8"))
    inv_lookup = {e["grammar_id"]: e for e in inv["entries"]}
    pilot, _ = load_entries("pilot")
    qa, _ = load_entries("qa-fixture")
    results: list[bool] = []

    def check(label: str, ok: bool, detail: str = "") -> None:
        results.append(bool(ok))
        tag = "PASS" if ok else "FAIL"
        suffix = f" | {detail}" if detail else ""
        print(f"{tag} | {label}{suffix}")

    def import_pkg(col: Collection, apkg_path: Path, update_notes=None, merge_notetypes: bool = False):
        opts = ImportAnkiPackageOptions(
            merge_notetypes=merge_notetypes,
            update_notes=update_notes if update_notes is not None else ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
            update_notetypes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
        )
        return col.import_anki_package(
            ImportAnkiPackageRequest(package_path=str(apkg_path), options=opts)
        )

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)

        # Build fresh APKGs
        pilot_apkg = td_path / "pilot.apkg"
        qa_apkg = td_path / "qa.apkg"
        export_apkg(pilot, inv_lookup, pilot_apkg)
        export_apkg(qa, inv_lookup, qa_apkg, use_qa_deck=True)
        lesson_apkgs = {}
        for lesson in range(1, 6):
            l_entries = [e for e in pilot if e["minna_lesson"] == lesson]
            lp = td_path / f"l{lesson:02d}.apkg"
            export_apkg(l_entries, inv_lookup, lp)
            lesson_apkgs[lesson] = lp

        # --- Test 1: Clean pilot import + rendering + DB/Media checks ---
        print("\n--- Clean pilot import ---")
        c1 = Collection(str(td_path / "clean_pilot.anki2"))
        try:
            imp = import_pkg(c1, pilot_apkg)
            nids = c1.find_notes("")
            cids = c1.find_cards("")
            check("27 notes and 27 cards imported", len(nids) == 27 and len(cids) == 27, f"notes={len(nids)}, cards={len(cids)}")
            notes = [c1.get_note(nid) for nid in nids]
            cards = [c1.get_card(cid) for cid in cids]
            check("All cards are ord 0 (recognition only)", {c.ord for c in cards} == {0})
            check("Exact 27 GUIDs match pilot JSON", {n.guid for n in notes} == {e["guid"] for e in pilot})
            m = c1.models.by_name(CONFIG["note_type_name"])
            check(
                "Note type name & ID match config",
                m is not None and int(m["id"]) == int(CONFIG["note_type_id"]),
                f"id={m['id'] if m else None}",
            )
            # Check all 5 lesson decks exist
            dnames = {d.name for d in c1.decks.all_names_and_ids()}
            expected_decks = {f"日本語::JLPT N5::文法 Grammar::Lesson {i:02d}" for i in range(1, 6)}
            check("All 5 lesson decks present", expected_decks.issubset(dnames), f"found={sorted(expected_decks & dnames)}")

            # Render every card through Anki's actual renderer
            leak_ok = True
            empty_ok = True
            unrendered_ok = True
            by_guid = {e["guid"]: e for e in pilot}
            for n in notes:
                entry = by_guid[n.guid]
                card = n.cards()[0]
                q = card.question()
                a = card.answer()
                if entry["meaning_en"] in q or entry["meaning_vi"] in q or entry["examples"][0]["ja"] in q:
                    leak_ok = False
                if "block-audio" in a:
                    empty_ok = False
                if "{{" in q or "{{" in a or "Invalid" in q or "Invalid" in a:
                    unrendered_ok = False
            check("Anki renders all 27 fronts with zero leakage", leak_ok)
            check("Anki renders all 27 backs with no empty audio section", empty_ok)
            check("No unrendered placeholders or errors in Anki rendering", unrendered_ok)

            db_ok, db_problems = c1.fix_integrity()
            check("Anki Check Database (fix_integrity) OK", db_ok, str(db_problems))
            empty_cards = c1.get_empty_cards()
            check("No empty cards", len(empty_cards.notes) == 0)
            media_chk = c1.media.check()
            check("Anki Check Media OK (0 missing, 0 unused)", len(media_chk.missing) == 0 and len(media_chk.unused) == 0)

            # --- Test 2: Repeated import ---
            print("\n--- Repeated import ---")
            imp2 = import_pkg(c1, pilot_apkg)
            check(
                "Repeated import reports 0 new, 0 conflicting, 27 notes/cards",
                len(c1.find_notes("")) == 27 and len(c1.find_cards("")) == 27 and len(imp2.log.new) == 0 and len(imp2.log.conflicting) == 0,
                f"notes={len(c1.find_notes(''))}, cards={len(c1.find_cards(''))}, new={len(imp2.log.new)}, updated={len(imp2.log.updated)}, dup={len(imp2.log.duplicate)}, conflicting={len(imp2.log.conflicting)}",
            )
        finally:
            c1.close()

        # --- Test 3: Lesson-to-full-deck upgrade + review history preservation ---
        print("\n--- Lesson-to-full-deck upgrade with review history ---")
        c2 = Collection(str(td_path / "upgrade_test.anki2"))
        try:
            for lesson in range(1, 6):
                import_pkg(c2, lesson_apkgs[lesson])
            check("Importing L01-L05 individually yields 27 notes / 27 cards", len(c2.find_notes("")) == 27 and len(c2.find_cards("")) == 27)

            # Answer the first card via Anki's real scheduler (creates authentic revlog + scheduling state)
            study_cids = sorted(c2.find_cards(""))[:3]
            first_card = c2.get_card(study_cids[0])
            c2.decks.select(first_card.did)
            queued = c2.sched.get_queued_cards()
            qcard = c2.get_card(queued.cards[0].card.id)
            qcard.start_timer()
            answer = c2.sched.build_answer(card=qcard, states=queued.cards[0].states, rating=3)
            c2.sched.answer_card(answer)
            study_cids[0] = qcard.id
            for cid in study_cids[1:]:
                card = c2.get_card(cid)
                card.queue = 2
                card.type = 2
                card.ivl = 10
                card.reps = 3
                card.factor = 2500
                card.due = c2.sched.today + 10
                c2.update_card(card)
            # Insert an additional historical revlog entry via positional args
            rev_id = 1798850001000
            c2.db.execute(
                "INSERT INTO revlog VALUES (?,?,?,?,?,?,?,?,?)",
                rev_id, study_cids[1], -1, 3, 10, 4, 2500, 3500, 1,
            )
            before_states = {cid: (c2.get_card(cid).ivl, c2.get_card(cid).reps, c2.get_card(cid).due) for cid in study_cids}
            before_revlog = c2.db.scalar("SELECT count(*) FROM revlog")

            # Build an updated full pilot APKG (bumped mod & modified field)
            updated_pilot = copy.deepcopy(pilot)
            marker = " [upgrade-check]"
            updated_pilot[0]["meaning_en"] += marker
            orig_mod = CONFIG["build_mod"]
            CONFIG["build_mod"] = orig_mod + 120
            updated_apkg = td_path / "pilot_updated.apkg"
            try:
                export_apkg(updated_pilot, inv_lookup, updated_apkg)
            finally:
                CONFIG["build_mod"] = orig_mod

            imp_upd = import_pkg(
                c2,
                updated_apkg,
                update_notes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS,
            )
            check(
                "Full-deck upgrade adds 0 duplicate notes",
                len(c2.find_notes("")) == 27 and len(c2.find_cards("")) == 27 and len(imp_upd.log.new) == 0,
                f"new={len(imp_upd.log.new)}, updated={len(imp_upd.log.updated)}, dup={len(imp_upd.log.duplicate)}",
            )
            upd_note = next(n for n in (c2.get_note(i) for i in c2.find_notes("")) if n.guid == pilot[0]["guid"])
            check("Updated field content applied by GUID", marker in upd_note["meaning_en"])
            after_states = {cid: (c2.get_card(cid).ivl, c2.get_card(cid).reps, c2.get_card(cid).due) for cid in study_cids}
            after_revlog = c2.db.scalar("SELECT count(*) FROM revlog")
            check("Card scheduling states preserved across upgrade", before_states == after_states, f"before={before_states}, after={after_states}")
            check("Review log count preserved across upgrade", before_revlog == after_revlog == 2, f"revlog={after_revlog}")
        finally:
            c2.close()

        # --- Test 4: Separate QA fixture import ---
        print("\n--- Separate QA fixture import ---")
        c3 = Collection(str(td_path / "qa_only.anki2"))
        try:
            import_pkg(c3, qa_apkg)
            qname, _ = qa_fixture_deck()
            dnames = {d.name for d in c3.decks.all_names_and_ids()}
            check("QA fixture imports 6 notes / 6 cards into preview deck", len(c3.find_notes("")) == 6 and len(c3.find_cards("")) == 6 and qname in dnames)
        finally:
            c3.close()

        # --- Test 5: Vocabulary isolation (N5 v0.6.0 + N4 v0.6.0 + Grammar Pilot + QA) ---
        print("\n--- Vocabulary isolation ---")
        if N5_VOCAB_APKG.exists() and N4_VOCAB_APKG.exists():
            c4 = Collection(str(td_path / "vocab_isolation.anki2"))
            try:
                import_pkg(c4, N5_VOCAB_APKG)
                import_pkg(c4, N4_VOCAB_APKG)
                vocab_notes = {
                    c4.get_note(nid).guid: (nid, list(c4.get_note(nid).fields), c4.get_note(nid).mid)
                    for nid in c4.find_notes("")
                }
                vocab_card_count = len(c4.find_cards(""))
                check("Imported N5+N4 vocabulary baseline (1386 notes/cards)", len(vocab_notes) == 1386 and vocab_card_count == 1386, f"notes={len(vocab_notes)}, cards={vocab_card_count}")

                import_pkg(c4, pilot_apkg)
                import_pkg(c4, qa_apkg)

                total_notes = len(c4.find_notes(""))
                total_cards = len(c4.find_cards(""))
                check("Combined total is 1419 notes/cards (1386 vocab + 27 pilot + 6 QA)", total_notes == 1419 and total_cards == 1419, f"notes={total_notes}, cards={total_cards}")

                unchanged = True
                for guid, (old_nid, old_fields, old_mid) in vocab_notes.items():
                    try:
                        n = c4.get_note(old_nid)
                    except Exception:
                        unchanged = False
                        break
                    if n.guid != guid or list(n.fields) != old_fields or n.mid != old_mid:
                        unchanged = False
                        break
                check("All 1386 vocabulary notes, fields, GUIDs, and model IDs completely unchanged", unchanged)

                model_ids = {int(m["id"]) for m in c4.models.all()}
                check("Distinct note type IDs coexist (2000494194 and 2047100001)", {2000494194, int(CONFIG["note_type_id"])}.issubset(model_ids), f"models={sorted(model_ids)}")
            finally:
                c4.close()
        else:
            check("Local N5/N4 vocabulary APKGs available for isolation test", False, "missing APKG in Downloads")

    passed = sum(results)
    total = len(results)
    print(f"\nSUMMARY: {passed}/{total} passed (Anki {buildinfo.version})")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
