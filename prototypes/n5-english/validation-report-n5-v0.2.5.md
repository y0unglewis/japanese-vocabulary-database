# Validation report: N5 v0.2.5

## Coverage
718 notes, 718 cards. Example pairs: 450 done, 268 pending. Other data unchanged. Audio: none.

## Test output (static SQLite checks only, Linux; the anki library was unavailable)
```
PASS ZIP and SQLite integrity OK
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1, previous release and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS cards, review log, note types, decks and config tables identical to previous release
PASS note type name, fields, templates and CSS identical to v0.1
PASS non-database ZIP members identical to previous release
PASS original three fields, tags, sort field and checksum unchanged
PASS enrichment fields equal TSV
PASS audio fields empty
PASS nothing completed in the previous release changed
PASS changed notes have a newer modification time, others are untouched
PASS example coverage equals processed GUIDs (450 done, 268 pending)
PASS Japanese and English always present together
PASS one well-formed underline in each sentence
PASS underlined Japanese starts like the expression or reading
PASS no duplicate Japanese sentences
PASS sentences match examples_lock.json
PASS one uppercase reading per Kanji; kana-only words blank
19/19 passed
INFO NOT RUN (needs the anki library): import/upgrade tests, card rendering, Check Database
```

## Upgrading
Use Merge note types, Update notes: Always, Update note types: Always. A deck that started from the original download
does not receive all new enrichment with default settings. "Always" overwrites local edits to updated notes and lost a
local tag in an earlier release's import test.

## Limitations
- NOT RUN for this release: Anki import and upgrade tests, card rendering, Check Database. The package was written
  directly into the SQLite database by build_n5_sqlite.py. Run validate.py on a machine with anki==26.11.
- Sentences and translations were written by an AI (Claude); no native or human proofreading.
- N5 level and naturalness are judgement calls; no automated check covers them.
- The underline check confirms markup and first character only, not sense or inflection.
- Not tested: Anki Desktop import dialog, AnkiDroid, AnkiMobile, visual layout of the example block, your own collection.
- Source definition problems are listed in source_issues.tsv.
