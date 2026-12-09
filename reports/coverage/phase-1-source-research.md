# Phase 1 — candidate source research (2026-12-08)

Status: preliminary evidence, not ingestion or legal approval. Phase 0 PR #1 merged into develop at b63f8f6791ac451d071b05507c48f3d05bb79e11; PR CI and develop push CI succeeded (runs 47972314778 and 47972508085).

## Findings
- OpenJLPT and Open Anki JLPT share Waller/Tanos ancestry. The existing manifest records local snapshot counts and hashes; re-run the archive audit before building. Do not add source totals together or count these as independent level judgments.
- Bebop JLPT Word List v1.0 (2026-09-26): https://bebopjapanese.com/jlpt-word-list . The publisher declares CC BY-SA 4.0, with 13,881 N5–N1 entries (incremental counts N5 969, N4 1,033, N3 2,657, N2 3,971, N1 5,251), plus 8,086 N1+ entries outside our scope. Candidate collection and level adjudication use JMdict, Tanos, corpus evidence and official sample occurrence counts, with AI judges. Tanos is still an input and fallback; no qualified human editor has reviewed every word. Useful for discovering gaps, not a definitive level authority. No complete machine-readable snapshot obtained or independently counted yet.
- EDRDG JMdict: https://www.edrdg.org/dokuwiki/doku.php?do=&id=wiki_index.php_jmdict-edict_dictionary_project ; license https://www.edrdg.org/edrdg/licence.html . Candidate dictionary authority for reading, sense, POS and variants; not a modern JLPT level list.
- Tatoeba: https://tatoeba.org/en/downloads ; https://tatoeba.org/en/terms_of_use . Text defaults to CC BY 2.0 FR, with other per-sentence licenses; audio licensing differs. Preserve sentence ID, author, license and translation alignment. Prefer eligible bulk downloads, not scraping.
- NINJAL BCCWJ vocabulary frequency: https://clrd.ninjal.ac.jp/bccwj/en/freq-list.html . Candidate independent frequency evidence; check terms per file before ingesting. Frequency does not establish a JLPT level.
- Official JLPT FAQ: https://www.jlpt.jp/sp/e/faq/ ; sample questions: https://www.jlpt.jp/e/samples/forlearners.html . No fixed current published vocabulary syllabus. Reference sample occurrences only when permitted; do not redistribute questions.
- Minna, Mimikara, Soumatome, Hajimete Tango: reference-only until edition, data availability and reuse permission are verified. No textbook-derived dataset admitted in this batch.

## Next acceptance gates
1. Obtain exact permitted snapshots, pin source version/commit and SHA-256; distinguish license of code from data.
2. Record original row identity and source family; reconcile counts, invalid rows, candidate overlaps and level disagreements.
3. Report incremental and cumulative coverage per level against each eligible snapshot; separate exact expression/reading matches, sense/variant matches and unresolved cases.
4. Keep N1+ and non-vocabulary material out of the release; do not use raw counts as proof of completeness.
5. Prioritize N3, N4, N5, then N2; defer N1 enrichment and export; defer bilingual enrichment until normalized entries exist.

No new rows downloaded, admitted, translated, exported, or reviewed linguistically in this batch. No changes to main.

## Deferred N1 reference (owner supplied cover)
ASK, 松岡龍美, 日本語能力試験 徹底トレーニング N1 文字・語彙, ISBN 9784872178142: https://ask-books.com/book-details/?slug=9784872178142 . Retailer description https://www.honyaclub.com/shop/g/g16680988/ identifies an underlying database of approximately 18,000 words, not 18,000 verified entries printed in the book. Reference only; no dataset or reuse permission acquired.
