# Ocean & Ember — JLPT N5 Grammar (v0.2.0)

An isolated, independently authored **JLPT N5 grammar** collection mapped to **Minna no Nihongo** Lessons 01–25 (N5 study grouping) within the 227-entry L01–L50 inventory. These are curriculum groupings, **not** an official exhaustive JLPT grammar list.

- **Isolation:** Completely separate from vocabulary decks (`prototypes/n5-english/`, `prototypes/n3/`), vocabulary note types, GUIDs, deck IDs, and PR #9 (`prototypes/n4-english/`).
- **Authorship:** All explanations, formation rules, mistakes, contrast notes, and JP/EN/VI examples are 100% original (0 overlap with local `master_grammar.json`).
- **Status (v0.2.0 — owner acceptance gate):**
  - 50-lesson canonical inventory: **227 entries** (118 in N5 L01–L25; 109 in N4 L26–L50; 2 provisional meta-review candidates deferred to v0.3.0).
  - **All 118 N5 notes / 118 recognition cards implemented** across Lessons 01–25 (`pilot_l01_l05.json` + `n5_l06_l10.json` + `n5_l11_l15.json` + `n5_l16_l20.json` + `n5_l21_l25.json`).
  - Promoted N5 QA fixtures (`oe-grm-072`, `oe-grm-091`) live inside canonical Lessons 15 & 19 with preserved GUIDs.
  - Remaining N4 QA fixture (4 notes): `data/qa_fixture.json` (`oe-grm-124`, `oe-grm-160`, `oe-grm-171`, `oe-grm-183`).
  - Audio generation deferred to v0.5.0. Human/native linguistic QA and real-device acceptance remain pending.

## Layout

| Path | Purpose |
|---|---|
| `config.json` | Fixed note type ID (`2047100001`), deck hierarchy IDs, version metadata |
| `schema/grammar-entry.schema.json` | Canonical UTF-8 JSON Schema (draft 2020-12) |
| `data/inventory.json` | 227-entry normalized 50-lesson inventory with deterministic GUIDs |
| `data/coverage_matrix.tsv` | Lesson-by-lesson audit matrix across L01–L50 |
| `data/source_registry.json` | Local reference inventory, SHA-256 hashes, missing inputs |
| `data/review_queue.tsv` | Open meta-review, contrast, human QA, and device QA items |
| `data/pilot_l01_l05.json` | 27 original Minna L01–L05 pilot entries |
| `data/qa_fixture.json` | 6 original representative later N5/N4 QA fixture entries |
| `templates/` | Ocean & Ember grammar front/back HTML, offline CSS, `notetype.json` |
| `scripts/` | `ids.py`, `render_fields.py`, `validate_grammar.py`, `validate_anki_backend.py`, `build_grammar.py`, `build_previews.py`, `build_checkpoint.py` |
| `LINGUISTIC_REVIEW_v0.1.0.md` | Item-by-item AI linguistic QA log (22 remediations) and provisional mapping review |
| `test_results_v0.1.0_*.txt` | Actual recorded outputs for unittest (`55/55`) and Anki 26.11 backend (`22/22`) |

## Commands

```sh
# Validate inventory, coverage matrix, templates, IDs, and datasets
python prototypes/grammar/scripts/validate_grammar.py

# Build pilot TSV and APKG (write outputs outside git!)
python prototypes/grammar/scripts/build_grammar.py --scope pilot --tsv /tmp/pilot.tsv --apkg /tmp/pilot.apkg

# Build an individual lesson package (L01-L05)
python prototypes/grammar/scripts/build_grammar.py --scope lesson --lesson 1 --apkg /tmp/l01.apkg

# Build the local resumable checkpoint outside git
python prototypes/grammar/scripts/build_checkpoint.py

# Run repository grammar tests
python -m unittest discover -s tests -p 'test_grammar_foundation.py' -v
```

See [IMPORT.md](IMPORT.md), [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md), [ROADMAP.md](ROADMAP.md), [PROGRESS.json](PROGRESS.json), and [HANDOFF.md](HANDOFF.md).
