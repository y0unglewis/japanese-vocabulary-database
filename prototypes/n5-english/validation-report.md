# Validation report: N5 v0.5.0 (vocabulary audio)

## Result
38/38 Anki tests passed (anki 26.11, Python 3.12, Linux). Static fallback (build_n5_sqlite.py + validate_sqlite.py): 20/20.
718 notes, 718 cards, 718 MP3s embedded. Only expression_audio changed from v0.4.0; the voice credit was added to the deck description.

## Audio
VOICEVOX core 0.17.2 / 0.vvm 0.17.1, 四国めたん ノーマル. Credit when sharing: VOICEVOX:四国めたん
All files decode. 0.48-1.99 s, 8.7 min, 3.1 MB, speech RMS -23.4 to -19.9 dBFS, max peak 0.780.

## Loudness fix
One file failed the -24 dBFS floor: note 87 絵 (え), -25.2 dBFS. Its raw synthesis is very faint (-35 dBFS), and the gated
one-pass leveling set the gain from the loudest slice only. Only this note was re-synthesized, with 4 leveling passes
(RELEVEL in gen_audio.py); it has a new filename. The other 717 manifest entries are unchanged. The threshold was not changed.

## Upgrading
Back up first. From v0.4.0, a default import delivers the audio and kept cards and review history identical in the test.
From the original download or an older copy: File > Import, tick Merge note types; Update notes: Always; Update note types: Always.
"Always" overwrites local edits to updated notes and did not keep a local tag in the import test.

## Not tested
No human listening check (pronunciation and pitch accent are unverified by ear; the phoneme check compares engine morae only).
Anki Desktop import dialog, AnkiDroid, AnkiMobile, playback on a device, visual layout, your own collection.

## Still open from v0.4.0 (not revisited)
3 Sino-Vietnamese review items, see review_queue.tsv (notes 306, 348, 613).

## Anki test output
```
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1 and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS note type ID, fields, template and CSS identical to v0.1
PASS tags unchanged; expression/reading/meaning equal TSV and differ from v0.1 only as logged in corrections.tsv
PASS enrichment fields equal TSV
PASS 718/718 expression_audio references match the manifest; example_audio empty
PASS 718 distinct filenames, each derived from its note's content and settings
PASS package media is exactly the 718 manifest files, byte-identical
INFO audio: duration 0.48-1.99 s, total 8.7 min, speech RMS -23.4 to -19.9 dBFS, max peak 0.780, 3.1 MB
PASS all MP3s decode; 0.2-6 s, speech RMS -24 to -18 dBFS, no clipping
PASS engine morae recorded in the manifest equal every verified reading (not a listening test)
PASS only expression_audio differs from the previous release (other fields and tags identical)
PASS clean import: all media present, none missing or unused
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
PASS each card back plays exactly its one file (no TTS fallback, no second clip); front is silent
PASS Check Database OK
PASS no empty cards
PASS re-import adds nothing
PASS upgrade from studied v0.1 (defaults): cards and review log identical
PASS upgrade from v0.1 (defaults): all enrichment and media arrive
PASS locally edited note is skipped by 'If newer', tag kept
PASS 'Always' fills the edited note
INFO local tag kept after 'Always': False
PASS upgrade from studied original (merge + Always): cards and review log identical, media arrive
PASS upgrade from original (merge + Always): 718 notes, GUIDs kept, all readings arrive
PASS original -> v0.1 -> this release (merge + Always): all readings arrive, cards and review log identical
INFO same path with default options: readings present on 0 notes
PASS clean v0.1 with the same recommended settings: all readings arrive, cards and review log identical
PASS studied previous release (defaults): audio arrives, cards and review log identical
PASS original -> previous -> new (recommended settings): enrichment arrives, cards and review log identical
INFO original -> previous -> new (defaults): sentences present on 718 of 718 notes
38/38 passed
```
