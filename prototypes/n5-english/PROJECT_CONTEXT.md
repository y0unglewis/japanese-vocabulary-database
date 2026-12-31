# Ocean & Ember JLPT N5: project context (permanent)

## Requirements
- The learner studies Japanese through English.
- Front: Japanese expression. Back: reading, Sino-Vietnamese readings, English definitions, Japanese example sentence, English translation.
- Underline the target vocabulary in both example sentences (`<u>…</u>`; CSS already styles `.example u`).
- Eventually embed Japanese audio.
- No Vietnamese definitions or Vietnamese sentence translations.
- Preserve vocabulary, learning progress, GUIDs, recognition card IDs, note type ID, field order and template identity.
- Do not rename fields. No interface redesign. No N4 until asked.

## Fixed identifiers
- Note type "Ocean & Ember JLPT", ID 2000494194; template "JLPT JP to EN"; deck "Open Anki JLPT N5 Deck".
- Fields: expression, reading, meaning, sino_vietnamese, example_ja, example_en, expression_audio, example_audio.

## Architecture
previous release APKG (in `base/`) + `vocabulary.tsv` -> `build_n5.py` -> new release APKG. `vocabulary.tsv` (keyed by GUID) is the single store of enrichment.
`choices.py` + `ref/` -> `enrich.py` -> `kanji_hanviet.tsv` and the Sino-Vietnamese columns of `vocabulary.tsv` (other enrichment columns are kept).
`apply_examples.py` adds sentence batches (`examples/`); `lock.py` + `examples_lock.json` stop completed sentences being changed.
`validate.py` holds the release tests. `build_n5_v0_1.py` is the historical script that made v0.1.

## Sino-Vietnamese convention
One uppercase syllable per Kanji, in order; 々 repeats; `;` separates alternative spellings; kana and ～ are ignored; kana-only words stay empty.
Held words stay empty on the card; the candidate is kept in `hv_candidate`.

## Sources
| File in ref/ | Source, pinned commit | Licence | SHA-256 |
|---|---|---|---|
| hanviet.csv | github.com/ph0ngp/hanviet-pinyin-wordlist @ b9923df92c8b55f013001390e37cddd35e986dc1 | MIT, (c) 2024 Phong Phan | dd90d59db1265a47317477c9f741baeff7cb4dfed58d9a0c2be5f69b9ed14d66 |
| thieuchuu.tab (only the reading column is used) | github.com/catusf/tudien @ a7dd918ecc67de8c2d15034f885d919b9295eba4, dict/TudienThienChuu.tab | CC0 per OpenCidian's source record | 6266861966039b984126d0fb2852c918727b7e4930888c7ed2a31e66e0f68f28 |
| JPShinjitaiCharacters.txt | github.com/BYVoid/OpenCC @ 27a96158104b379bcc8e4e1587b5dc392dd9b4a5 | Apache-2.0 | 12cec7250b873ef52b36d8f92218d4f92c0aaf5d8cd7c58fe42d9785bdcdc43a |

The two reading sources are not independent: the MIT list cites Thiều Chửu among its own sources.
`ref/thieuchuu.tab` contains Vietnamese definitions. It is build input only and never enters the deck.
Vocabulary: Open Anki JLPT Decks by Jamie Sinclair (MIT), from Jonathan Waller's JLPT lists.
Design: https://github.com/y0unglewis/japanese-vocabulary-database/tree/develop/templates/anki/ocean-and-ember

## Building without the anki library
`release.sh` falls back to `build_n5_sqlite.py` (edits note fields in the legacy database) and `validate_sqlite.py`
(static checks only; no import, upgrade or rendering tests). v0.2.4 to v0.3.0 were built this way.
v0.3.0 was built from v0.2.3; v0.2.4 to v0.2.7 in `base/` are interim builds that it replaces.

## v0.4.0
Definitions, readings, one expression pair (曲がる, 終わる), sentences and Sino-Vietnamese values were corrected. Every difference from
v0.3.0 (`base/vocabulary-v0.3.0.tsv`) is in `corrections.tsv`; `checkpoint.py` enforces this. Build: `bash release.sh OUT.apkg`.
`apply_examples.py` and `examples/` are historical (the validator's overwrite-guard test still uses batch 1); `enrich.py` is retired.
Suru nouns keep "(する)" in the reading field, as before.

## v0.6.0
Example-sentence audio: `gen_sentences.py` -> `audio_sentences/` + `sentence_manifest.tsv`; readings in `sentence_readings.tsv`, fixes in
`sentence_overrides.tsv`. example_audio is an `<audio controls>` element (manual play), never `[sound:]`. Build: `bash release.sh OUT.apkg`.
