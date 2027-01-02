# Ocean & Ember — JLPT N5/N4 Grammar Foundation (v0.1.0)

An isolated, independently authored foundation for **JLPT N5 & N4 grammar** mapped to **Minna no Nihongo** Lessons 1–25 (N5 study grouping) and 26–50 (N4 study grouping). These are curriculum groupings, **not** an official exhaustive JLPT grammar list.

- **Isolation:** Completely separate from vocabulary decks (`prototypes/n5-english/`, `prototypes/n3/`), vocabulary note types, GUIDs, deck IDs, and PR #9 (`prototypes/n4-english/`).
- **Authorship:** All explanations, formation rules, mistakes, contrast notes, and JP/EN/VI examples committed here are 100% original. Private local references (`master_grammar.json`, Minna TSVs) are recorded in [data/source_registry.json](data/source_registry.json) for structural auditing only and are never copied or redistributed.
- **Status (v0.1.0 — owner acceptance gate):**
  - 50-lesson canonical inventory: **227 entries** (118 in N5 L01–L25; 109 in N4 L26–L50; 2 provisional meta-review candidates).
  - Study pilot complete (pending human QA): **27 notes / 27 recognition cards** covering Minna Lessons 1–5 (`data/pilot_l01_l05.json`).
  - Separate QA fixture (pending human QA): **6 representative later N5/N4 notes** (`data/qa_fixture.json`: `〜てもいいですか`, `〜たことがある`, `N が + 可能形`, `Vば`, `人 に + 受身形`, `〜ので`).
  - Audio generation deferred to v0.5.0; manual `<audio controls>` slot is wired and stays hidden when empty.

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
