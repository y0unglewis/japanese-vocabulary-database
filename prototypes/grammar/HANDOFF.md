# Handoff: Ocean & Ember Grammar v0.1.0

**Stop point:** v0.1.0 owner acceptance gate. Do **not** merge into `develop` or `main` without owner approval.

## Completed in v0.1.0
- Isolated branch `feat/grammar-foundation-v0.1.0` branched from `origin/develop` (`3db9ccb`). No vocabulary files or PR #9 touched.
- Canonical 50-lesson inventory (`data/inventory.json`, 227 entries: 118 N5 L01–L25, 109 N4 L26–L50) + `data/coverage_matrix.tsv` + `data/source_registry.json` + `data/review_queue.tsv`.
- JSON Schema (`schema/grammar-entry.schema.json`), Ocean & Ember grammar templates/CSS/notetype (`templates/`), deterministic IDs (`scripts/ids.py`), validator (`scripts/validate_grammar.py`), stdlib TSV/APKG builder (`scripts/build_grammar.py`), and checkpoint builder (`scripts/build_checkpoint.py`).
- **Pilot complete (27 notes / 27 cards):** Minna Lessons 1–5 (`data/pilot_l01_l05.json`, 100% original content, 0 example overlaps with `master_grammar.json`).
- **Separate QA fixture (6 notes / 6 cards):** `data/qa_fixture.json` (`〜てもいいですか`, `〜たことがある`, `N が + 可能形`, `Vば`, `人 に + 受身形`, `〜ので`).
- Regression test suite: `tests/test_grammar_foundation.py` (10 tests). Full suite: **55/55 passed** (`test_results_v0.1.0_unittest.txt`).
- **Acceptance pack ready (2027-01-02):**
  - AI linguistic QA completed across all 27 pilot entries + 6 QA fixtures: 22 initial remediations + 7 final editorial refinements separating register/context/politeness from genuine grammar errors (see `LINGUISTIC_REVIEW_v0.1.0.md`), 100% ID/GUID invariance preserved.
  - Real **Anki 26.11** backend verification: **22/22 passed** (`test_results_v0.1.0_anki_backend.txt`), covering clean import, rendering, DB/media checks, repeated import, L01–L05 → full-deck upgrade with preserved scheduling & revlog, separate QA fixture deck, and coexistence/isolation with 1,386 N5+N4 vocabulary notes.
  - Offline Desktop (900px) & Mobile (390px) HTML previews regenerated for 11 representative cards across all 7 categories (`scripts/build_previews.py`).
  - Acceptance pack ZIP written to `C:\Users\LEWIS\Downloads\Ocean_Ember_Grammar_v0.1.0_Acceptance_Pack.zip`.
- Local resumable checkpoint generated outside git at `C:\Users\LEWIS\.gemini\antigravity\scratch\grammar-checkpoints\v0.1.0\`.

## Exact next resume point (v0.2.0)
1. Confirm owner acceptance of v0.1.0 pilot rendering and editorial style.
2. Start **v0.2.0 Batch 1**: author Minna Lessons 6–10 (`oe-grm-028`..`oe-grm-054`, 27 notes), keeping exact GUIDs from `data/inventory.json`.
3. Continue in ~5-lesson batches through L25 (L11–L15, L16–L20, L21–L25), committing and pushing after each validated batch.
4. Resolve open items in `data/review_queue.tsv` (especially meta-comparison entries `oe-grm-165` and `oe-grm-227` and cross-lesson contrast links).
5. Run live Anki backend import/update tests and real-device Desktop/AnkiDroid checks when available.

## Unresolved items
- 3 requested local references were not found on disk: `JLPT_Learning_Collection_Master_Prompt*.md`, `JLPT_Mode_B_Starter_01.zip`, `NGBB20PH81P20THBA20L8A%20JP.apkg`.
- Human/native linguistic QA and real-device Desktop/AnkiDroid acceptance remain pending.
- Two provisional meta-review mappings (`oe-grm-165`, `oe-grm-227`) remain deferred to v0.3.0 (L35/L50 authoring).
