# Import Guide: Ocean & Ember JLPT Grammar (v0.1.0)

## Safety first
- Back up and sync your Anki collection before importing.
- Use a disposable test profile for initial review.
- **Do not** merge note types with `Ocean & Ember JLPT` (vocabulary). Grammar uses its own independent note type `Ocean & Ember JLPT Grammar` (ID `2047100001`).

## Generated local artifacts (outside git)
In `C:\Users\LEWIS\.gemini\antigravity\scratch\grammar-checkpoints\v0.1.0\artifacts\`:
- `ocean-ember-grammar-n5-pilot-l01-l05-v0.1.0.apkg` (27 notes / 27 cards, Lessons 01–05)
- `lessons/ocean-ember-grammar-l01-v0.1.0.apkg` .. `l05-v0.1.0.apkg` (individual lesson decks: 6, 5, 5, 6, 5 notes)
- `ocean-ember-grammar-qa-fixture-v0.1.0.apkg` (6 preview notes in separate deck `日本語::QA Fixture::Grammar Preview`)
- Matching UTF-8 TSV exports for inspection or GUID-keyed updates.

## Importing individual lessons followed by a full deck
Every note keeps the exact same immutable `guid`, `note_id`, `card_id`, `model_id`, and primary lesson `deck_id` across individual and full exports.
1. Import any subset of `l01`–`l05` APKGs using default settings.
2. When later importing the full pilot APKG (or a future v0.2.0 N5 full APKG), keep **Merge note types unticked** and allow note updates by GUID.
3. Existing cards update in place with **zero duplicates** and preserved scheduling/review history.
