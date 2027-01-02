# Ocean & Ember JLPT Grammar — Project Context (Permanent)

## Design decisions
- **Purpose:** Foundational N5/N4 grammar review before advancing to N3, emphasizing comprehension and sentence construction over translation memorization.
- **Note type:** `Ocean & Ember JLPT Grammar` (ID `2047100001`), strictly separate from vocabulary note type `2000494194`.
- **Single card per note in v0.1.0:** Template `Grammar Recognition` (`ord 0`). Future card slots (`cloze_prompt_ja`, `production_prompt_en`, `production_prompt_vi`) exist in the schema without generating extra cards yet.
- **Card front:** Pure Japanese `pattern_ja` + optional neutral Japanese `front_label_ja`. Zero EN/VI meanings, formulas, examples, or source hints.
- **Card back:** 8 conditional sections (pattern/chips, EN/VI meanings, formation rules, usage explanation, restrictions & common mistakes, original examples with EN/VI, related/contrasts, manual audio when populated). Empty sections never render.
- **Visual identity:** Ocean & Ember palette (`#071a2a`, `#0f2a3e`, `#ff9a62`, `#fff6ed`, `#ffb788`, `#ffd0b2`, `#bbcfda`, `#f1f7fb`). Offline system fonts only; zero external JS, fonts, or network requests.

## Deck hierarchy
- `日本語::JLPT N5::文法 Grammar::Lesson 01` .. `Lesson 25` (IDs `2047201001`..`2047201025`)
- `日本語::JLPT N4::文法 Grammar::Lesson 26` .. `Lesson 50` (IDs `2047202026`..`2047202050`)
- `日本語::QA Fixture::Grammar Preview` (ID `2047209001`) — separate preview deck for later-level QA fixture entries.

## Identifier rules
- Immutable `grammar_id`: `oe-grm-001`..`oe-grm-227`.
- Deterministic Anki `guid`: 10-char base91 from `SHA-256("ocean-ember-grammar:guid:" + grammar_id)`.
- Deterministic `note_id`: `2047300000000 + offset(SHA-256)`.
- Deterministic `card_id`: `2047400000000 + offset(SHA-256)`.
- Never derive IDs from row order, translations, or mutable display text.
- Never reuse vocabulary IDs (`2000494194`, `2097673790`, etc.).

## Licensing & repository policy
- Public repository stores only original content, tooling, templates, tests, and metadata.
- Generated `.apkg` packages, private checkpoints, and local references (`master_grammar.json`, Minna TSVs) stay strictly outside git.
