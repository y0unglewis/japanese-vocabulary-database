# Phase 4 N3 private beta v0.2.0-beta.4

Beta.4 resumes Draft PR #4 from `e5343eaa97d34ec9c4f1d19fe19651cc0fcc52a6`. It adds 289 notes to the 2,035 accepted Beta.3 notes. The deck contains **2,299 lexical entries, 2,324 senses, 2,324 notes and 2,324 default Kanji cards**. The Beta.3 TSV and canonical enriched rows match byte for byte. The registry preserves all 3,982 original entries and 4,679 original sense IDs and GUIDs.

## Current decisions

| Beta.3 queue | Baseline | New N3 notes | Associated with an existing sense | Supported at another level | Still held |
| --- | ---: | ---: | ---: | ---: | ---: |
| Editorial | 12 | 10 | 0 | 0 | 2 |
| Partial source claims | 445 | 189 | 0 | 0 | 256 |
| Lexical identity, one candidate | 218 | 63 | 0 | 0 | 155 |
| Lexical identity, existing target | 97 | 0 | 87 | 0 | 10 |
| Lexical identity, competing candidates | 766 | 27 | 0 | 0 | 739 |
| Lexical identity, missing form | 46 | 0 | 5 | 0 | 41 |
| N3 level | 1,060 | 0 | 0 | 143 | 917 |
| **Total** | **2,644** | **289** | **92** | **143** | **2,120** |

All 2,644 baseline cases have a current decision and evidence or a reopen condition in `reports/held-adjudication.jsonl`. The individual AI review covered 511 cases across batches 20–29. A further 143 have a complete qualified match to one licensed sense at another level. The remaining 1,990 cases received evidence comparisons and still need individual judgment or further evidence. These comparisons were not counted as individual linguistic review.

Of the 92 associations, 67 point to an already exported target and 25 to a canonical target that is still unexported. Five are documented kana variants and 87 share the exact form and sense. Each association preserves the source and target IDs, GUIDs, source-row digest and all reviewed fragments. No identity was allocated, retired, reassigned or moved. The 143 supported candidates remain outside the N3 deck and are recorded separately for future N4, N5 and N2 review. They form part of the 1,060 held records at the N3 admission gate.

## Evidence used

- Batch-20 reopened ten editorial notes. Japanese references established the stated pronunciation of 言う and the calendar-day use of 今日【こんにち】 in formal announcements. The exact use of 素【もと】 for origin and a suitable physical-lowering example of 下す【くだす】 still need evidence. [Agency for Cultural Affairs](https://www.bunka.go.jp/kokugo_nihongo/sisaku/joho/joho/series/14/pdf/kokugo_series_014.pdf#page=68) · [Digital Daijisen](https://kotobank.jp/word/%E4%BB%8A%E6%97%A5-477559) · [Kanjipedia](https://www.kanjipedia.jp/sakuin/doukunigi/items/0006758300)
- Separate grammar records establish intransitive readings for 思える, 関する, 愛し合う and the relocation sense of 越す. The inherited transitive mark for that 越す sense is retained in the audit and corrected only in the learner-facing overlay. An independently described and rights-verified useful predicate supports 使える with its ichidan group and no asserted binary transitivity. [思える](https://kotobank.jp/word/%E6%80%9D%E3%81%88%E3%82%8B-454774) · [関する](https://kotobank.jp/word/%E9%96%A2%E3%81%99%E3%82%8B-470366) · [愛し合う](https://en.wiktionary.org/w/index.php?title=%E6%84%9B%E3%81%97%E5%90%88%E3%81%86&oldid=90043990) · [越す](https://kotobank.jp/word/%E8%B6%8A%E3%81%99-501659) · [使える](https://kotobank.jp/word/%E4%BD%BF%E3%81%88%E3%82%8B-570818)
- Provisional-claim admissions require an explicit explanation for every unassigned fragment in the selected source row. For a source-only lexical binding, the result must match the pinned spelling, reading, POS and dictionary locator and supply an equivalence for each original fragment. Ambiguous competing senses and other source claims remain traceable. The existing-note association path keeps variants such as たび and 度 together without introducing another card. [Reference for たび](https://bunpro.jp/ja/grammar_points/301)
- For recovery-only cases, the new comparison uses every source gloss with its qualifications, POS and any original dictionary locator. It checks each compatible JMdict sense. A whole-row match must single out the same pointer before it qualifies for a cross-level handoff. Among 1,060 senses, 468 have no exact licensed level row, 449 have no same-sense match despite an exact form, and 143 have verified support at another level. No level candidate was promoted to N3. The three comparator-only recovery cases and all four reading annotations have individual reasons and reopen conditions in the handoff.

The 4,326 admitted N3 vocabulary rows reconcile. The deck retains 1,186 P3, 666 P4 and 472 unranked notes, with pinned Japanese wordfreq scope unchanged. Official exam and sample values remain unknown. The 2,324 original examples are distinct and no normalized exact match was found in the licensed Phase 2 examples. All linguistic review in this checkpoint is AI review.

## Verification and next checkpoint

- The 61 unit and fixture tests passed. Both builds using pinned data passed schema, registry, source and checksum verification. The output directories and packaged ZIPs matched byte for byte.
- Fresh APKG and TSV imports produced equivalent fields, templates and default cards in Anki 25.9.2. The four upgrade tests used the pinned v0.1.1, Beta.1, Beta.2 and Beta.3 APKGs. Repeat import kept approved fields, GUIDs, card IDs, opt-in settings, schedules, FSRS, review histories and private tags. The SQLite database and APKG archive passed integrity checks. [Backend QA](phase-4-n3-beta4-backend-qa.json)
- **Keep Phase 4 N3 open for the remaining reviews.** Resume batch-30 using the exact cursor in `reports/checkpoint.json`. A further 194 provisional cases, 140 single-candidate cases and 739 competing-candidate cases still need individual review. The 917 recovery-only cases without a same-sense level match require qualifying evidence. The remaining individually held cases have specific reopen conditions. Phase 6 owns human linguistic QA and actual Desktop Japanese TTS playback.

[Draft PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4) · [Reproduction and resume](../../N3_BETA_REPRODUCING.md) · [Import and update](../../N3_BETA_IMPORT.md)
