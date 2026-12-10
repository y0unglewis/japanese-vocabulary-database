# Phase 4 N3 private beta v0.2.0-beta.3

This checkpoint completes the bilingual queue from Beta.2 at `cccfc8aa61d253466dfdf0fdaa8c6f50074c66f8`. The cumulative deck contains 2,015 lexical entries and 2,035 senses, with one note and one default Kanji card per sense. It adds 820 notes and preserves the fields, templates, GUIDs and canonical enriched rows of all 1,215 previously admitted notes. The registry still contains 3,982 entries and 4,679 senses, with zero identity additions, moves, merges or retirements.

## Bilingual decisions

| Batch | Queue | Examined | Admitted | Held |
| --- | --- | ---: | ---: | ---: |
| 11 | P4 | 113 | 113 | 0 |
| 12 | P4 | 113 | 113 | 0 |
| 13 | P4 | 112 | 110 | 2 |
| 14 | Unranked | 116 | 115 | 1 |
| 15 | Unranked | 116 | 115 | 1 |
| 16 | Unranked | 115 | 114 | 1 |
| 17 | Unranked | 115 | 115 | 0 |
| **Total** | | **800** | **795** | **5** |

The queue was processed in the pinned P4 and then unranked order. Each eligible sense has a separate AI semantic review, a review digest, source and dictionary locators and an original Japanese example with both translations. The deck has 2,035 distinct Japanese examples and zero imported source examples. A normalized exact-text check found no overlap with the 15,619 licensed Phase 2 example pairs. The established Anki sorting policy yields 989 P3, 575 P4 and 471 unranked notes. Official word-level exam and sample counts remain unknown.

## Held decisions

| Queue | Screened | Admitted | Remaining |
| --- | ---: | ---: | ---: |
| Editorial | 16 | 4 | 12 |
| Provisional source claim | 466 | 21 | 445 |
| Lexical identity | 1,127 | 0 | 1,127 |
| N3 level | 1,060 | 0 | 1,060 |
| **Total** | **2,669** | **25** | **2,644** |

- Batch-18 reopened 学（がく）, 計（けい）, がっかり and さっぱり. The approved noun constructions distinguish academic learning and written plans. The two adverbs use the supported と constructions. The twelve remaining editorial cases have individual reasons and outstanding evidence in `editorial-assessments.tsv`. These include the source valency gaps for 愛し合う and 関する and the conflicting valency for the relocation sense of 越す.
- Batch-19 reviewed 23 fragment equivalences on 21 unique provisional claims. Examples include the capitalization and punctuation of あっ, the administrative qualifier for 県 and the compound spelling of birthplace for 生まれ. Each adjudication binds the exact source-row digest to an existing JMdict sense and keeps the original claim intact. The remaining 445 cases include 444 unresolved alignments and one recorded conflict. For example, 秒 still needs clarification of the source's wording “second (60th min)”.
- The lexical-identity replay applied spelling, reading and sense restrictions to all 1,127 source-only senses. It found 766 with competing dictionary senses, 46 without a compatible dictionary form, 97 single candidates linked to an existing canonical identity and 218 single candidates requiring independent alignment. The replay preserves the stable IDs and all original candidate pointers. A form match alone leaves semantic alignment open.
- Of the 1,060 recovery-only senses, 592 have exact-form evidence in licensed lists at other levels and 468 have no exact match in the licensed lists. Both groups remain held for N3. The 443 recovery pairs still reconcile into 433 with lexical evidence, seven with individually verified references at other levels and three held pairs. The four reading annotations and all level disagreements remain visible. The active order stays N3 → N4 → N5 → N2, with N1 deferred for comparison.

The ZIP includes the audit for each held sense, including pinned candidate pointers, licensed level row IDs, original and final dispositions and applicable review records. The replay scanned 219,482 dictionary entries, reconciled all 4,326 licensed N3 rows and retained 661 eligible senses with cross-level candidates. The audit supplies evidence for later adjudication. Fine-grained semantic review remains open for the 2,644 held senses.

## Verification

| Check | Result |
| --- | --- |
| Python unit and fixture tests | 57 passed |
| Pinned ZIP checksums, schema and source reconciliation | Passed on Phase 2, Phase 3 and Beta.2 inputs |
| Resume and clean replay with separate Python hash seeds | Identical output directories and deterministic ZIP |
| Approved Beta.2 TSV and canonical note rows | All 1,215 byte-for-byte preserved |
| Cumulative Anki fresh import | 2,035 APKG notes and 2,035 TSV notes, with equivalent note fields, templates and default card counts |
| Repeated TSV upgrade, Anki 25.9.2 backend | 50, 257 and 1,215 prior GUIDs preserved from v0.1.1, Beta.1 and Beta.2 respectively, including 1,234 card schedules and review histories from Beta.2 |
| Integrity and local profile preferences | SQLite passed. FSRS, opt-in fields, personal tags and conflicting priority tags preserved |
| Front and template checks | 15 Kanji, 65 Kana, 71 Listening and three mixed visual groups checked with distinct cues. Redundant opt-in Kana blocked on 194 notes. TTS template tags checked on all notes |

The cumulative Beta.3 ZIP, fresh APKG, update TSV, internal file manifest and companion checksums are private handoff artifacts. Use the TSV for an existing profile and the APKG for a new profile. Backend tests validate the TTS fields and templates. Desktop playback and human linguistic QA remain Phase 6 gates.

Continue from batch-20 with `next_stage` set to `held_evidence_review` and no next bilingual sense. Use the editorial and provisional evidence in the checkpoint, and keep identity-linkage and level changes tied to specific verified claims. Draft PR #4 remains open for owner review. [Reproduction and resume](../../N3_BETA_REPRODUCING.md) · [Import and update](../../N3_BETA_IMPORT.md) · [Backend QA](phase-4-n3-beta3-backend-qa.json)
