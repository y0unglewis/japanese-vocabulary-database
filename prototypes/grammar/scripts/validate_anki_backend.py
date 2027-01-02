"""Live Anki 26.11 backend verification for Ocean & Ember JLPT Grammar v0.2.0 (cumulative N5).

Verifies:
- Clean full/cumulative N5 import, rendering, Check Database, Check Media, 0 empty cards
- Repeated import (0 new, 0 conflicting)
- v0.1.0 pilot (L01-L05) -> cumulative N5 upgrade preserving scheduling and revlog
- QA-preview-to-canonical-deck migration for promoted N5 fixtures (oe-grm-072, oe-grm-091)
- Separate QA fixture import
- Zero unintended changes to 1,386 N5+N4 vocabulary notes
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from build_grammar import export_apkg, export_tsv, load_entries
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
    n5_all, _ = load_entries("n5")
    qa, _ = load_entries("qa-fixture")
    n5_count = len(n5_all)
    qa_count = len(qa)
    lessons_present = sorted({int(e["minna_lesson"]) for e in n5_all})
    results: list[bool] = []

    def check(label: str, ok: bool, detail: str = "") -> None:
        results.append(bool(ok))
        tag = "PASS" if ok else "FAIL"
        suffix = f" | {detail}" if detail else ""
        print(f"{tag} | {label}{suffix}")

    def import_pkg(col: Collection, apkg_path: Path, update_notes=None):
        opts = ImportAnkiPackageOptions(
            merge_notetypes=False,
            update_notes=update_notes
            if update_notes is not None
            else ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
            update_notetypes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_IF_NEWER,
        )
        return col.import_anki_package(
            ImportAnkiPackageRequest(package_path=str(apkg_path), options=opts)
        )

    def answer_one_card(col: Collection) -> tuple[int, tuple[int, int, int]]:
        first_cid = sorted(col.find_cards(""))[0]
        first_card = col.get_card(first_cid)
        col.decks.select(first_card.did)
        queued = col.sched.get_queued_cards()
        qcard = col.get_card(queued.cards[0].card.id)
        qcard.start_timer()
        answer = col.sched.build_answer(card=qcard, states=queued.cards[0].states, rating=3)
        col.sched.answer_card(answer)
        after = col.get_card(qcard.id)
        return qcard.id, (after.ivl, after.reps, after.due)

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        orig_mod = int(CONFIG["build_mod"])

        # Build v0.1.0-mod pilot package for upgrade testing
        pilot_apkg = td_path / "pilot_v010.apkg"
        CONFIG["build_mod"] = 1798850000
        try:
            export_apkg(pilot, inv_lookup, pilot_apkg)
        finally:
            CONFIG["build_mod"] = orig_mod

        n5_apkg = td_path / "n5_full.apkg"
        export_apkg(n5_all, inv_lookup, n5_apkg)
        qa_apkg = td_path / "qa_fixture.apkg"
        export_apkg(qa, inv_lookup, qa_apkg, use_qa_deck=True)

        # --- Test 1: Clean cumulative N5 import + rendering + DB/Media ---
        print(f"\n--- Clean N5 import ({n5_count} notes, {len(lessons_present)} lessons) ---")
        c1 = Collection(str(td_path / "clean_n5.anki2"))
        try:
            import_pkg(c1, n5_apkg)
            nids = c1.find_notes("")
            cids = c1.find_cards("")
            check(f"{n5_count} notes and {n5_count} cards imported", len(nids) == n5_count and len(cids) == n5_count, f"notes={len(nids)}, cards={len(cids)}")
            notes = [c1.get_note(nid) for nid in nids]
            cards = [c1.get_card(cid) for cid in cids]
            check("All cards are ord 0 (recognition only)", {c.ord for c in cards} == {0})
            check(f"Exact {n5_count} GUIDs match N5 JSON", {n.guid for n in notes} == {e["guid"] for e in n5_all})
            m = c1.models.by_name(CONFIG["note_type_name"])
            check("Note type name & ID match config", m is not None and int(m["id"]) == int(CONFIG["note_type_id"]), f"id={m['id'] if m else None}")
            dnames = {d.name for d in c1.decks.all_names_and_ids()}
            expected_decks = {f"日本語::JLPT N5::文法 Grammar::Lesson {i:02d}" for i in lessons_present}
            check(f"All {len(lessons_present)} lesson decks present", expected_decks.issubset(dnames))

            leak_ok = empty_ok = unrendered_ok = True
            by_guid = {e["guid"]: e for e in n5_all}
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
            check(f"Anki renders all {n5_count} fronts with zero leakage", leak_ok)
            check(f"Anki renders all {n5_count} backs with no empty audio section", empty_ok)
            check("No unrendered placeholders or errors in Anki rendering", unrendered_ok)
            db_ok, db_problems = c1.fix_integrity()
            check("Anki Check Database (fix_integrity) OK", db_ok, str(db_problems))
            check("No empty cards", len(c1.get_empty_cards().notes) == 0)
            media_chk = c1.media.check()
            check("Anki Check Media OK (0 missing, 0 unused)", len(media_chk.missing) == 0 and len(media_chk.unused) == 0)

            # --- Test 2: Repeated import ---
            print("\n--- Repeated import ---")
            imp2 = import_pkg(c1, n5_apkg)
            check(
                "Repeated import: 0 new, 0 conflicting, exact count retained",
                len(c1.find_notes("")) == n5_count and len(c1.find_cards("")) == n5_count and len(imp2.log.new) == 0 and len(imp2.log.conflicting) == 0,
                f"new={len(imp2.log.new)}, updated={len(imp2.log.updated)}, dup={len(imp2.log.duplicate)}, conflicting={len(imp2.log.conflicting)}",
            )
        finally:
            c1.close()

        # --- Test 2b: Real TSV import (ensures leading-'#' GUIDs like oe-grm-079 are preserved) ---
        if any(e["guid"].startswith("#") for e in n5_all):
            from anki.import_export_pb2 import ImportCsvRequest
            n5_tsv = td_path / "n5_full.tsv"
            export_tsv(n5_all, inv_lookup, n5_tsv)
            ctsv = Collection(str(td_path / "tsv_check.anki2"))
            try:
                # Seed note type without notes via minimal schema import
                seed_apkg = td_path / "seed1.apkg"
                export_apkg(n5_all[:1], inv_lookup, seed_apkg)
                import_pkg(ctsv, seed_apkg)
                md = ctsv.get_csv_metadata(str(n5_tsv), None)
                rtsv = ctsv.import_csv(ImportCsvRequest(path=str(n5_tsv), metadata=md))
                tsv_guids = {ctsv.get_note(nid).guid for nid in ctsv.find_notes("")}
                hash_guids = [e["guid"] for e in n5_all if e["guid"].startswith("#")]
                check(
                    f"TSV import preserves all {n5_count} notes including leading-'#' GUIDs",
                    len(tsv_guids) == n5_count and all(g in tsv_guids for g in hash_guids),
                    f"notes={len(tsv_guids)}, hash_guids={hash_guids}, new={len(rtsv.log.new)}",
                )
            finally:
                ctsv.close()

        # --- Test 3: Pilot (v0.1.0) -> cumulative N5 upgrade preserving scheduling & revlog ---
        print("\n--- Pilot v0.1.0 -> cumulative N5 upgrade ---")
        c2 = Collection(str(td_path / "pilot_upgrade.anki2"))
        try:
            import_pkg(c2, pilot_apkg)
            check("Baseline v0.1.0 pilot imported (27 notes/cards)", len(c2.find_notes("")) == 27 and len(c2.find_cards("")) == 27)
            studied_cid, before_state = answer_one_card(c2)
            rev_before = c2.db.scalar("SELECT count(*) FROM revlog")

            imp_upd = import_pkg(c2, n5_apkg)
            after_card = c2.get_card(studied_cid)
            after_state = (after_card.ivl, after_card.reps, after_card.due)
            rev_after = c2.db.scalar("SELECT count(*) FROM revlog")
            expected_new = n5_count - 27
            check(
                f"Pilot-to-N5 upgrade yields {n5_count} notes/cards with {expected_new} new and 0 duplicates",
                len(c2.find_notes("")) == n5_count and len(c2.find_cards("")) == n5_count and len(imp_upd.log.new) == expected_new,
                f"new={len(imp_upd.log.new)}, updated={len(imp_upd.log.updated)}, dup={len(imp_upd.log.duplicate)}",
            )
            check("Pilot card scheduling state preserved", before_state == after_state, f"before={before_state}, after={after_state}")
            check("Pilot revlog preserved", rev_before == rev_after == 1, f"revlog={rev_after}")
        finally:
            c2.close()

        # --- Test 4: QA-preview-to-canonical-deck migration for promoted N5 fixtures ---
        promoted = [e for e in n5_all if e["grammar_id"] in ("oe-grm-072", "oe-grm-091")]
        if promoted:
            print(f"\n--- QA preview -> canonical N5 migration ({[e['grammar_id'] for e in promoted]}) ---")
            c3 = Collection(str(td_path / "qa_migrate.anki2"))
            try:
                old_qa_apkg = td_path / "old_qa_preview.apkg"
                old_promoted = copy.deepcopy(promoted)
                for e in old_promoted:
                    e["editorial_status"] = "qa_fixture_pending_human_qa"
                CONFIG["build_mod"] = 1798850000
                try:
                    export_apkg(old_promoted, inv_lookup, old_qa_apkg, use_qa_deck=True)
                finally:
                    CONFIG["build_mod"] = orig_mod
                import_pkg(c3, old_qa_apkg)
                studied_cid, before_state = answer_one_card(c3)
                rev_before = c3.db.scalar("SELECT count(*) FROM revlog")
                qa_guids = {e["guid"] for e in promoted}

                imp_mig = import_pkg(
                    c3,
                    n5_apkg,
                    update_notes=ImportAnkiPackageUpdateCondition.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS,
                )
                after_card = c3.get_card(studied_cid)
                after_state = (after_card.ivl, after_card.reps, after_card.due)
                rev_after = c3.db.scalar("SELECT count(*) FROM revlog")
                check(
                    "QA promotion creates 0 duplicate notes",
                    len(c3.find_notes("")) == n5_count and len(c3.find_cards("")) == n5_count,
                    f"notes={len(c3.find_notes(''))}, cards={len(c3.find_cards(''))}, new={len(imp_mig.log.new)}, updated={len(imp_mig.log.updated)}",
                )
                promoted_ok = True
                for e in promoted:
                    matches = [c3.get_note(nid) for nid in c3.find_notes("") if c3.get_note(nid).guid == e["guid"]]
                    if len(matches) != 1:
                        promoted_ok = False
                check("All promoted QA GUIDs exist exactly once", promoted_ok, sorted(qa_guids))
                check("Promoted QA card scheduling state preserved", before_state == after_state, f"before={before_state}, after={after_state}")
                check("Promoted QA revlog preserved", rev_before == rev_after == 1, f"revlog={rev_after}")
            finally:
                c3.close()

        # --- Test 5: Separate remaining QA fixture import ---
        print(f"\n--- Separate remaining QA fixture import ({qa_count} notes) ---")
        c4 = Collection(str(td_path / "qa_only.anki2"))
        try:
            import_pkg(c4, qa_apkg)
            qname, _ = qa_fixture_deck()
            dnames = {d.name for d in c4.decks.all_names_and_ids()}
            check(f"QA fixture imports {qa_count} notes/cards into preview deck", len(c4.find_notes("")) == qa_count and len(c4.find_cards("")) == qa_count and qname in dnames)
        finally:
            c4.close()

        # --- Test 6: Vocabulary isolation ---
        print("\n--- Vocabulary isolation ---")
        if N5_VOCAB_APKG.exists() and N4_VOCAB_APKG.exists():
            c5 = Collection(str(td_path / "vocab_isolation.anki2"))
            try:
                import_pkg(c5, N5_VOCAB_APKG)
                import_pkg(c5, N4_VOCAB_APKG)
                vocab_notes = {
                    c5.get_note(nid).guid: (nid, list(c5.get_note(nid).fields), c5.get_note(nid).mid)
                    for nid in c5.find_notes("")
                }
                check("Imported N5+N4 vocabulary baseline (1386 notes/cards)", len(vocab_notes) == 1386 and len(c5.find_cards("")) == 1386)
                import_pkg(c5, n5_apkg)
                import_pkg(c5, qa_apkg)
                expected_total = 1386 + n5_count + qa_count
                check(
                    f"Combined total is {expected_total} notes/cards (1386 vocab + {n5_count} N5 + {qa_count} QA)",
                    len(c5.find_notes("")) == expected_total and len(c5.find_cards("")) == expected_total,
                    f"notes={len(c5.find_notes(''))}, cards={len(c5.find_cards(''))}",
                )
                unchanged = True
                for guid, (old_nid, old_fields, old_mid) in vocab_notes.items():
                    n = c5.get_note(old_nid)
                    if n.guid != guid or list(n.fields) != old_fields or n.mid != old_mid:
                        unchanged = False
                        break
                check("All 1386 vocabulary notes, fields, GUIDs, and model IDs completely unchanged", unchanged)
                model_ids = {int(m["id"]) for m in c5.models.all()}
                check("Distinct note type IDs coexist (2000494194 and 2047100001)", {2000494194, int(CONFIG["note_type_id"])}.issubset(model_ids))
            finally:
                c5.close()
        else:
            check("Local N5/N4 vocabulary APKGs available for isolation test", False)

    passed = sum(results)
    total = len(results)
    print(f"\nSUMMARY: {passed}/{total} passed (Anki {buildinfo.version})")
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
