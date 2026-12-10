# Phase 4 N3 private beta v0.2.0-beta.2

This partial checkpoint contains **1,215 notes and 1,215 default Kanji cards across 1,201 lexical entries**. It extends the accepted Beta.1 checkpoint at `c1adea14c3eb1651849b99850376080bb74705b0` on Draft PR #4. The batch ledgers record **964 sense decisions**, of which 958 passed the admission gates and six were held for further editorial review. [Draft PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4)

## Batch decisions

| Batch | Priority | Reviewed | Admitted | Held | Admitted with source level disagreement |
|---|---|---:|---:|---:|---:|
| 03 | P3 | 113 | 113 | 0 | 33 |
| 04 | P3 | 112 | 111 | 1 | 32 |
| 05 | P3 | 113 | 112 | 1 | 32 |
| 06 | P3 | 112 | 111 | 1 | 41 |
| 07 | P3 | 115 | 115 | 0 | 43 |
| 08 | P3 | 179 | 178 | 1 | 58 |
| 09 | P4 | 110 | 109 | 1 | 38 |
| 10 | P4 | 110 | 109 | 1 | 35 |
| **Continuation total** | | **964** | **958** | **6** | **312** |

The continuation covers all 744 P3 candidates from the 1,764-sense Beta.1 queue and the first 220 P4 candidates in pinned corpus order. New cards use exact licensed N3 proof rows with attached JMdict senses. A separate AI pass checked the authored EN and VI definitions, grammar, Japanese examples and translations. Each new admitted sense has a review note and digest. All 1,215 exported examples are original AI-authored sentences. The evidence report retains the source row and both sentence IDs for the 4,863 rights-verified source pairs, which link back to the Japanese and English attribution in the Phase 2 staging input. [Review ledgers](../../enrichment/n3)

| Newly held | Reason for deferral |
|---|---|
| 候補【こうほ】 | The abstract candidacy sense needs a dedicated example distinct from the admitted contender sense. |
| 計【けい】 | The plan sense needs a verified natural standalone or literary context. The measuring suffix has its own admitted note. |
| 思える【おもえる】 | Pinned evidence specifies ichidan but gives no valency. |
| ボーイ【ボーイ】 | Learner-facing use of the standalone word for a boy needs a natural example and register check. |
| がっかり【がっかり】 | Review how the mimetic predicate with する should be presented when source valency is absent. |
| 撃つ【うつ】 | The attached literary attack or defeat sense needs usage and sense disambiguation for this spelling. |

## Reconciliation

| Sense disposition | Beta.1 | Beta.2 |
|---|---:|---:|
| Eligible beta | 257 | 1,215 |
| Queued for bilingual review | 1,764 | 800 |
| Held for lexical identity | 1,127 | 1,127 |
| Held for partial source claims | 466 | 466 |
| Held after editorial review | 5 | 11 |
| Held pending independent N3 evidence | 1,060 | 1,060 |
| **Total canonical senses** | **4,679** | **4,679** |

The Phase 3 registry matches byte for byte and covers all 3,982 canonical entries and 4,679 senses and GUIDs. The original 257 Beta.1 note rows, including the 50 v0.1.1 prototype notes, also match byte for byte in the cumulative TSV. The 4,326 licensed N3 source rows and 3,143 original expression–reading pairs remain traceable. Source-row dispositions are 1,185 beta proof rows, 1,254 additional matched claims, 1,857 pending gloss adjudications, and 30 prototype-specific observations. All 1,502 source level disagreements are retained. The cross-level front report links 468 beta senses to review candidates across later active levels and comparison references, with N1 comparison-only.

The three held recovery cases were traced against the pinned comparison rows. `open-anki-jlpt:N3:1240` has two compatible JMdict entries, `1244720` and `1570710`. `open-anki-jlpt:N3:2080` has three kana-based candidates, `1008490`, `2842571` and `2872968`. `open-anki-jlpt:N3:1414` points to related kana evidence at `1007230:1`, but still needs a pairing of the original spelling and reading. All three lack an admitted N3 proof row. Of the four annotated readings, しまった, よろしく and はあ are represented in N3. すみません has licensed N5 references and remains held for N3. The other 440 recovery pairs, remaining lexical cases and provisional fragments keep their existing evidence and queues. [Beta.1 baseline](phase-4-n3-enrichment.md)

The cumulative export has 966 P3, 238 P4 and 11 unranked notes. Those priorities use a pinned wordfreq surface-token ranking for introduction of new cards. Administered-exam and official sample counts remain unknown. Cross-level flags and corpus rank carry no official JLPT attestation. The active progression is N3 → N4 → N5 → N2.

## Verification and resume point

- **54 unit and fixture tests passed.** Full-input runs verified ZIP CRCs, SHA-256 pins and member manifests, original and enriched schemas, gloss accounting, example provenance, the registry and append-only batches. Replay with two Python hash seeds produced identical build trees and ZIP bytes.
- The cumulative front audit found 12 Kanji, 36 Kana and 38 Listening groups requiring cues, with zero indistinguishable exported fronts. The backend suppressed 116 fresh Kanji/Kana duplicates. All 1,215 default card backs rendered the Japanese reading and example TTS tags. Actual Desktop audio playback and full human linguistic review remain Phase 6 gates.
- Disposable Anki 25.9.2 profiles imported the APKG and TSV with the same fields and templates and 1,215 default cards. The v0.1.1 update preserved 50 GUIDs and 57 reviewed card states. The Beta.1 update preserved 257 GUIDs and 272 reviewed card states. Both paths preserved due dates, FSRS values, review logs, optional and legacy card preferences, plus personal tags on repeat import.
- The tagless TSV leaves new notes' tags blank. The optional preview-first tool adds only approved JLPT, Review and Priority tags on matching notes. Tests confirmed preview safety, personal and conflicting priority tag preservation, and idempotent application. [Backend QA](phase-4-n3-beta2-backend-qa.json) · [Import and backup](../../N3_BETA_IMPORT.md)

**Next batch is batch-11**, beginning with 北側【きたがわ】 (`jvd-s-ade187bac7c3561d91a3a42c55daeeea`, P4, corpus rank 11,547). The 800 queued senses consist of 338 P4 and 462 unranked. The beta checkpoint includes every held sense and its inherited or individual gate. [Reproduction and resume](../../N3_BETA_REPRODUCING.md)
