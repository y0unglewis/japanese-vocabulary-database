# Validation report: N5 v0.4.0

## Result
31/31 Anki tests passed (anki 26.11, Python 3.12, Linux). The static fallback (build_n5_sqlite.py + validate_sqlite.py) passed 19/19.
718 notes, 718 cards. 67 field changes on 46 notes. Audio: none.

## Recovery of the interrupted review (58 reported changes)
- Recovered: 39. For batches 13-17, 19-23 and 25-29 the replayed change count matches the logged count batch by batch
  (38 changes; batches with 0 changes count as reviewed on the log's word). One batch 8 edit (～がる) came from the final printout.
- Not recoverable: 19 (16 in batches 1-12, 1 in batch 18, 2 in batch 24). These were not reconstructed.
  Batches 1-12, 18 and 24 were reviewed again, giving 28 changes; they need not match the lost ones.

## Evidence
Recovered rows carry the reasons and evidence written in the log; their web links were not re-opened.
Re-review: readings were screened against an offline JMdict (jamdict-data) and disputed senses looked up there; Sino-Vietnamese
values against ref/. Sentences and translations were judged by the AI reviewer, not looked up.

## Open review (3)
- 自分 (note 306): 分 is PHÂN or PHẬN (both attested). TỰ PHÂN kept; needs a Vietnamese-literate reviewer.
- 石鹸 (note 348): 鹸: references conflict (KIỀM; 鹼 also DẢM or THIÊM). Left blank on the card.
- 本当 (note 613): 当: ĐƯƠNG (kept) or ĐÁNG as in thích đáng. No reference retrieved for the Japanese compound.

## Upgrading
Back up first. File > Import: tick Merge note types; Update notes: Always; Update note types: Always.
"Always" overwrites local edits to updated notes and did not keep a local tag in the import test. Cards and review history were identical after upgrade.
A deck taken from the original download and imported with default options receives no readings.

## Not tested
Anki Desktop import dialog, AnkiDroid, AnkiMobile, visual layout, your own collection. No native or human proofreading.

## Anki test output
```
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1 and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS note type ID, fields, template and CSS identical to v0.1
PASS tags unchanged; expression/reading/meaning equal TSV and differ from v0.1 only as logged in corrections.tsv
PASS enrichment fields equal TSV
PASS audio fields empty
PASS cards and note type as previous release; filled fields changed only as logged
PASS every logged correction is in the package
PASS example coverage equals processed GUIDs (718 done, 0 pending)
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
INFO original -> previous -> new (defaults): sentences present on 718 of 718 notes
31/31 passed
```
