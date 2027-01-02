# Import Guide: Ocean & Ember JLPT N5 Grammar (v0.2.0)

## Safety first
- Back up and sync your Anki collection before importing.
- Keep **Merge note types unticked**. Grammar uses its own independent note type `Ocean & Ember JLPT Grammar` (ID `2047100001`), separate from vocabulary (`2000494194`).

## Artifacts (outside git)
Inside `Ocean_Ember_Grammar_N5_v0.2.0_Acceptance_Pack.zip`:
- `ocean-ember-grammar-n5-v0.2.0.apkg` (118 notes / 118 recognition cards, Lessons 01–25)
- `lessons/ocean-ember-grammar-l01-v0.2.0.apkg` .. `l25-v0.2.0.apkg` (25 individual lesson decks)
- `ocean-ember-grammar-qa-fixture-v0.2.0.apkg` (4 remaining N4 preview notes in `日本語::QA Fixture::Grammar Preview`)
- Matching UTF-8 TSV & JSON exports.

## Upgrading from v0.1.0 pilot or individual lessons
1. Import `ocean-ember-grammar-n5-v0.2.0.apkg` using default settings (v0.2.0 `build_mod` is strictly newer than v0.1.0).
2. Existing 27 pilot notes update in place with **zero duplicates** and preserved scheduling/review history; the 91 new entries are added cleanly.
3. **Promoted QA fixtures (`oe-grm-072`, `oe-grm-091`):** if you previously imported the v0.1.0 QA fixture APKG, importing v0.2.0 updates those two notes by GUID with **zero duplicates** and preserves scheduling/revlog (use *Update notes: Always* only if you edited them locally after v0.1.0).
