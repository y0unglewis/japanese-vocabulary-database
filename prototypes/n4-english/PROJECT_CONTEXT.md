# Ocean & Ember JLPT N4: project context (permanent)

## Requirements
- The learner studies Japanese through English, on AnkiDroid. N5 v0.6.0 is accepted for personal study.
- Recognition only. Front: Japanese expression, nothing else. Back: expression, kana reading, English meaning, Sino-Vietnamese when available,
  Japanese example with the target underlined, English translation with the target underlined, vocabulary audio, manual-play sentence audio.
- Empty enrichment fields stay hidden. Vietnamese appears only as Sino-Vietnamese readings.
- Keep the N5 v0.6.0 templates and CSS exactly. No redesign.
- Keep GUIDs, recognition card IDs, lexical fields and tags. Never modify the accepted N5 package or the owner's live collection.

## Fixed identifiers (config.json)
- Note type "Ocean & Ember JLPT", ID 2000494194, shared with N5 and with both original decks; template "JLPT JP to EN".
- Fields: expression, reading, meaning, sino_vietnamese, example_ja, example_en, expression_audio, example_audio.
- templates/notetype.json is copied from N5 v0.6.0 (field IDs and mtime included). Do not edit it: a difference can fork or overwrite N5.
- Deck "Open Anki JLPT N4 Deck", ID 2097673790. Audio prefixes oe4_ (vocabulary), oe4s_ (sentences).

## Architecture
base/ original APKG + templates/notetype.json + vocabulary.tsv -> build.py -> release APKG. vocabulary.tsv (keyed by GUID) is the single store
of enrichment. Unlike N5, each build starts from the original source, not the previous release.
Raise build_mod in config.json (and version, output_apkg) for every later release.

## Migration facts (tested with anki 26.11; see test_results.txt and INSTALL.md)
- Same schema as N5 v0.6.0, so a default import adds N4 to the same note type with no schema change.
- Original N4 cannot be upgraded with default settings (skipped as conflicting). Merge + Always works when N5 is absent.
- With separate original-N4 and N5 note types, Merge creates N5 reverse cards. Use Change Note Type instead.
- Merge also re-stamps the N5 note type's modification time (content unchanged).

## Conventions for later phases (from N5)
- Sino-Vietnamese: one uppercase syllable per Kanji, in order; 々 repeats; `;` separates alternative spellings; kana and ～ ignored; kana-only empty.
  Held words stay empty on the card; keep the candidate in hv_candidate.
- Examples: exactly one `<u>…</u>` in each sentence. Lock finished sentences (lock.py).
- example_audio is an `<audio controls>` element, never `[sound:]`, so it does not autoplay. Voice: VOICEVOX:四国めたん (credit required).
- Flag source problems; correct them only when asked, and log every change in a corrections file (build.py currently refuses lexical changes).

## Tools
| File | Status |
|---|---|
| build.py, validate.py, reports.py, fingerprint.py, render.py, checkpoint.py, release.sh | run for v0.1.0 (checkpoint and release re-checked from a fresh extract) |
| init_data.py | run once; never overwrites vocabulary.tsv |
| apply_examples.py, gen_audio.py, gen_sentences.py, setup_tts.py | adapted from N5 (counts, prefixes); compiled, NOT run for N4 |
| ref_n5/scripts/enrich.py, choices.py | N5 reference only, NOT adapted (retired in N5; would need N4 Kanji choices) |

ref_n5/kanji_hanviet.tsv holds N5's chosen readings for shared Kanji. ref_n5/ref/ holds the dictionary inputs and licences.
gen_audio.py needs a reading: the two notes with an empty reading will be reported as failed until the source issue is resolved.
validate.py describes the Foundation state (no media, empty enrichment); extend it when a phase adds content.

## v0.2.0: Sino-Vietnamese enrichment (authorized after v0.1.0 was accepted)
- Scope: fill sino_vietnamese and hv_* only. No change to lexical fields, IDs, tags, note type, templates, CSS or anything N5.
- Kana-only expressions stay blank. Unresolved readings are held blank and listed, never invented. A reading is not a Vietnamese translation.
- Keep Kanji order and 々; alternative spellings become groups joined by `; `. N5 readings are consistency references, not authority.
- Keep the five v0.1.0 source issues in the review queue, uncorrected. Stop after validation: no examples, corrections, audio or publication.
- Save every 25 notes; downloadable checkpoint at least every 100 notes.
- Workflow: `python enrich_n4.py show B` -> write choices_n4/batch_0B.py -> `python enrich_n4.py apply B00` -> `python checkpoint.py OUT.zip`.

## v0.2.0 result (complete)
Sino-Vietnamese done for all 668 notes (choices_n4/batch_01..07.py -> enrich_n4.py -> vocabulary.tsv, reading_decisions.tsv, kanji_hanviet.tsv).
build.py now gives unenriched notes base_mod (the v0.1.0 time) and enriched notes build_mod. milestone.py built the partial releases.
validate.py covers the v0.2.0 content and upgrades from v0.1.0; previous_release_apkg in config.json is that file.
apply_examples.py, gen_audio.py and gen_sentences.py are still NOT run for N4.

## v0.3.0: example sentences (complete)
All 668 notes have a locked pair. Built with build_sqlite.py / milestone_sqlite.py because anki was unavailable; see
validation-report-n4-v0.3.0.md for what was and was not tested. apply_examples.py was used for batches 05-27; revise.py logs later rewording.

## v0.4.0: linguistic QA (in progress)
- 100 notes per session in the order set by the owner; flagged notes were taken first. Fix verified errors only; log each in corrections.tsv with evidence.
- Lexical fields may now differ from the source, only as logged. build.py honours corrections.tsv (not yet run). build_sqlite.py refuses such changes.
- No APKG, Anki tests, renders or audio until all 668 are reviewed. validate.py must then be extended for examples and corrections.
- Run `python qa.py qa/batch_NN.py`. Do not rerun `enrich_n4.py apply` (it would reset PROGRESS.json's version).

## v0.4.0: complete
All 668 reviewed; queue resolved as far as sources allowed (resolve_queue.py, queue_resolutions.tsv). Built with build_v040_sqlite.py and checked with
validate_v040_sqlite.py and render_apkg_static.py. validate.py was updated but not run (no anki). This supersedes the "in progress" notes above.

## v0.5.0: vocabulary audio (complete)
gen_audio.py + audio_overrides.tsv -> audio/ + audio_manifest.tsv; build_v050.py (from v0.4.0); validate.py (Anki) and validate_audio.py.

## v0.6.0: sentence audio (complete)
668 clips in audio_sentences/ (sentence_manifest.tsv). Readings reviewed; 28 synthesis-only fixes in sentence_overrides.tsv. Card text is unchanged.
build_v060.py (from v0.5.0); validate_v060.py 15/15 and validate_v060_backend.py 91/91 (test_results_v0.6.0.txt).
Hard stop after v0.6.0: no GitHub publication, no N3, no N5 changes.
