# Phase 4 N3 private beta · v0.2.0-beta.1

**Partial checkpoint.** The owner merged PR #3 into develop and accepted the v0.1.1 prototype's import and study experience on Anki Desktop. The first Phase 4 handoff covers two AI-reviewed enrichment batches and a traceable queue for the full N3 scope. Japanese TTS playback is pending Phase 6. No third party was contacted.

## Inputs reconciled

The Phase 3 ZIP, prototype TSV and prototype APKG matched their pinned hashes. The archive CRC and all 46 listed Phase 3 member checks passed. Real-data validation compared the Phase 2 staging, both schemas, the registry, both licensed example languages and the recovery and level conflict reports. The core counts were recomputed from the records.

| Baseline unit | Count |
|---|---:|
| Licensed N3 rows / licensed expression–reading pairs | 4,326 / 3,143 |
| Canonical entries / senses | 3,982 / 4,679 |
| Entries / senses with licensed N3 source evidence | 3,580 / 3,619 |
| Recovery-only senses pending N3 evidence | 1,060 |
| Source rows fully matched / provisional / source-only | 2,439 / 760 / 1,127 |
| Original fields / gloss fragments | 6,760 / 8,105 |
| Gloss fragments matched / conflicting / unassigned | 4,878 / 8 / 3,219 |
| Recovery cases with lexical evidence / licensed elsewhere / held | 433 / 7 / 3 |
| Reading annotations represented in N3 / pending N3 | 3 / 1 |
| Rights-verified example candidates / held by semantic screen | 2,113 / 2,750 |
| Senses with level conflicts | 1,502 |
| Licensed senses P3 / P4 / unranked | 1,390 / 914 / 1,315 |

The seven other-level recovery cases were checked against exact licensed Phase 2 references and expression–reading keys. Six have N2 evidence and one has N4 evidence. All remain out of the N3 beta on that evidence. The Level 4/5/2 metadata remains review-only for this N3 milestone. N1 is comparison-only.

## Semantic work

| Batch | Sense decisions | Eligible beta | Editorial holds | Admitted entries | Original examples | Eligible with level conflicts |
|---|---:|---:|---:|---:|---:|---:|
| Phase 3 approved, adopted verbatim | 50 | 50 | 0 | 49 | 50 | 15 |
| batch-01, P3 | 110 | 107 | 3 | 106 | 107 | 30 |
| batch-02, P3 | 102 | 100 | 2 | 99 | 100 | 24 |

Each new exportable sense has one exact licensed proof row, a pinned JMdict sense, Vietnamese and English phrasing, and one purpose-written example with two translations. A second AI linguistic pass checked the form, meaning, construction and translations and made targeted revisions. Each accepted row has its own evidence note and a digest tied to the exact authored content. The five holds cover variant pronunciation, lexical sense boundary, standalone usage or missing valency. The source glosses and all 4,863 separately verified example dispositions remain available for review. The beta uses original examples only.

## Export gates and remaining queue

The export contains **254 entries, 257 senses, 257 notes and 257 default Kanji cards**. It has 226 P3, 20 P4 and 11 unranked notes. Official sample and administered-exam observations remain null. Corpus values retain the wordfreq 3.1.1 exact-surface rank and are used for new-note ordering.

| Sense status | Count |
|---|---:|
| Eligible for this beta | 257 |
| Queued for bilingual enrichment | 1,764 |
| Held for lexical identity | 1,127 |
| Held with only partial gloss support | 466 |
| Held after individual editorial review | 5 |
| Held pending licensed N3 level evidence | 1,060 |

The held and queued rows are distinct sense dispositions. The 760 provisional **source rows** and 466 held **senses** have different denominators. Where a sense has a separate fully matched source, its unsupported source fragments remain queued. The prototype's already reviewed constructions remain scoped to their linked example and sense. All 1,502 level disagreements retain their source estimates. A projected note has one validated sense and does not certify the level of its other meanings.

Collision checks cover the full licensed N3 inventory and exported Kanji, Kana and Listening fronts. The beta uses cues on 2 same-writing groups and 6 same-reading groups. It suppresses 25 visually redundant fresh Kana cards. The comparison report links other-level candidate fronts to Phase 2 admitted N4/N5/N2 references and available Phase 2 exact-pair N1 comparison references. There are 101 beta notes with such candidate references. Their identity or level remains reviewable.

## Identity and verification

The Phase 3 registry is included byte for byte. All 3,982 entry IDs and 4,679 sense IDs and GUIDs are preserved. No aliases, moves, retirements or new identities were applied. All 50 prototype notes keep their existing content and GUIDs.

All 50 unit and fixture tests pass locally. Real-data builds at two hash seeds match byte for byte, including a replay that consumes the append-only checkpoint. Separate disposable Anki 25.9.2 collections imported the APKG and untagged update TSV with 257 default cards each. In the v0.1.1 update fixture, 50 original note GUIDs, 57 reviewed card IDs and their due dates, 57 FSRS/review-log fixtures, personal tags and the Kana/Listening/legacy fields were preserved. The update added 207 default cards. Rendered optional cues and local Japanese TTS tags passed backend checks. Human semantic review and Desktop playback remain pending Phase 6.

The next checkpoint is **batch-03**. The bilingual queue starts with 744 P3 candidates, followed by 558 P4 and 462 unranked candidates. Keep the held sense and fragment queues available for later adjudication. The private beta remains a work-in-progress artifact. [Import and backup](../../N3_BETA_IMPORT.md) · [Reproduction and resume](../../N3_BETA_REPRODUCING.md)
