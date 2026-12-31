# Validation report: N5 v0.2.2

## Coverage
718 notes, 718 cards. Example sentences: 100 done, 618 pending. Sino-Vietnamese unchanged from v0.2.1. Audio: none.

## Test output (Anki 26.11 Python library, Linux)
```
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1 and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS note type ID, fields, template and CSS identical to v0.1
PASS original three fields and tags unchanged
PASS enrichment fields equal TSV
PASS audio fields empty
PASS nothing completed in the previous release changed
PASS example coverage equals processed GUIDs (100 done, 618 pending)
PASS Japanese and English always present together
PASS one well-formed underline in each sentence
PASS underlined Japanese starts like the expression or reading
PASS sentences match examples_lock.json
PASS overwrite guards: re-applying a batch and building from an altered sentence both fail
PASS one uppercase reading per Kanji; kana-only words blank
PASS template references name existing fields
PASS 718 cards render; reading and sentences on back only, only when filled
PASS Check Database OK
PASS no empty cards
PASS re-import adds nothing
PASS upgrade from studied v0.1 (defaults): cards and review log identical
PASS upgrade from v0.1 (defaults): all enrichment arrives
PASS locally edited note is skipped by 'If newer', tag kept
PASS 'Always' fills the edited note
INFO local tag kept after 'Always': False
PASS upgrade from studied original (merge + Always): cards and review log identical
PASS upgrade from original (merge + Always): 718 notes, GUIDs kept, all readings arrive
PASS original -> v0.1 -> this release (merge + Always): all readings arrive, cards and review log identical
INFO same path with default options: readings present on 0 notes
PASS clean v0.1 with the same recommended settings: all readings arrive, cards and review log identical
PASS studied previous release (defaults): enrichment arrives, cards and review log identical
PASS original -> previous -> new (recommended settings): enrichment arrives, cards and review log identical
INFO original -> previous -> new (defaults): sentences present on 0 of 100 notes
30/30 passed
```
Source comparison: TSV rows 718 718 columns changed vs v0.2.1: ['example_en', 'example_ja'] rows changed: 100

## Upgrading
Use Merge note types, Update notes: Always, Update note types: Always. From the original deck, default settings do not
deliver the enrichment. "Always" overwrites local edits to updated notes and lost a local tag in the test.

## Limitations
- Sentences and translations were written by an AI (Claude) and re-read by it; no native or human proofreading.
- "Predominantly N5 grammar" and natural wording are judgement calls; no automated check covers them.
- The underline check confirms markup and first character only, not the sense or inflection.
- Not tested: Anki Desktop import dialog, AnkiDroid, AnkiMobile, visual layout of the example block, your own collection.
- Source meaning issues (left unchanged): あちら, 居る; see HANDOFF.md.
