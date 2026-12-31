# Validation report: N5 v0.6.0 (example-sentence audio)

## Result
46/46 Anki tests passed (anki 26.11, Python 3.12, Linux). Static fallback: 21/21.
718 notes and cards. 1,436 MP3s embedded (718 vocabulary, byte-identical to v0.5.0; 718 sentences).
Only example_audio changed from v0.5.0; note type, template and CSS are unchanged; the deck credit now covers sentence audio.

## Playback design
Vocabulary audio stays `[sound:]` and autoplays once. example_audio holds `<audio controls preload="none" src="...">`, a manual
player under the sentence. It is deliberately not `[sound:]`, which Anki would autoplay. Tested with the Anki library: it is not
in the play queue, Check Media sees the files as used, and re-export keeps them. NOT tested in the Anki Desktop or AnkiDroid apps.

## Audio
VOICEVOX core 0.17.2 / 0.vvm 0.17.1, 四国めたん ノーマル, speed 0.95. Credit when sharing: VOICEVOX:四国めたん
Sentences: 1.18-4.78 s, 24.1 min, 8.7 MB, speech RMS -20.8 to -20.3 dBFS, max peak 0.833, all decode.

## Pronunciation (automated and AI review only)
The AI reviewed the engine's kana reading of all 718 sentences, cross-checked against card readings and UniDic.
40 synthesis-only overrides (sentence_overrides.tsv) fix misreadings such as 降ります, 何です, 辛い, 角, 二十歳, 日本 (にほん).
Card text is unchanged. Pitch accent was not reviewed, and kana substitutions can change it.

## One check changed during this release
The new pace check (0.08-0.35 s per kana) first failed on note 243 (一、二、三、四、五。: 2.7 s of comma pauses in 4.8 s).
It now excludes pauses of 150 ms or more; limits unchanged. Audio was not changed. No earlier threshold was altered.

## Not tested
No human listening check. No playback or layout test in Anki Desktop, AnkiDroid or AnkiMobile.

## Upgrading
Back up first. From v0.5.0, a default import added the audio and kept cards and review history identical in the test.
From the original download or an older copy: tick Merge note types; Update notes: Always; Update note types: Always.
"Always" overwrites local edits to updated notes.

## Anki test output
```
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1 and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS note type ID, fields, template and CSS identical to v0.1
PASS tags unchanged; expression/reading/meaning equal TSV and differ from v0.1 only as logged in corrections.tsv
PASS enrichment fields equal TSV
PASS 718/718 expression_audio references match the manifest
PASS 718/718 example_audio manual-play references match the sentence manifest
PASS 718 distinct filenames, each derived from its note's content and settings
PASS 718 distinct sentence filenames derived from content and settings; no collision with vocabulary
PASS package media is exactly the 1,436 manifest files, byte-identical
PASS 718 vocabulary MP3s byte-identical to previous release
INFO audio: duration 0.48-1.99 s, total 8.7 min, speech RMS -23.4 to -19.9 dBFS, max peak 0.780, 3.1 MB
PASS all MP3s decode; 0.2-6 s, speech RMS -24 to -18 dBFS, no clipping
INFO sentence audio: duration 1.18-4.78 s, total 24.1 min, speech RMS -20.8 to -20.3 dBFS, max peak 0.833, 8.7 MB
PASS all sentence MP3s decode; 0.8-12 s, speech RMS -24 to -18 dBFS, no clipping
INFO sentence audio: 0.098-0.233 s per kana, pauses excluded
PASS sentence speaking time proportionate to its reading (0.08-0.35 s per kana, pauses excluded)
PASS sentence synthesis input and engine morae equal the reviewed readings (not a listening test)
PASS engine morae recorded in the manifest equal every verified reading (not a listening test)
PASS only example_audio differs from the previous release (other fields and tags identical)
PASS clean import: all media present, none missing or unused
PASS re-export from Anki keeps all 1,436 files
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
PASS each card back has exactly one manual sentence player (controls, no autoplay, not in Anki's play queue); front none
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
46/46 passed
```
