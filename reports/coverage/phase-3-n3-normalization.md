# Phase 3 N3 normalization · v0.1.0

The owner merged Phase 1–2 PR #2 into `develop` at `4ab7319bea4e7bc29d857513081f62699586eba7`. The verified Remediation ZIP is the Phase 3 input. It corresponds to checkpoint `9d0dd17357190a39557655690445961290d5044f` and SHA-256 `7828021d89cb9106d55a743f2cec945b77002ae6398e1cb4a83fc2d8e6a89ad1`. The ZIP had 43 members and reconciled 29,843 source rows. The underlying Bebop Chrome 0.1.39 package and all five pack hashes matched the Phase 2 pins.

## Counts

| Unit | Count | Scope |
|---|---:|---|
| Licensed input rows | 4,326 | N3 staging rows with source provenance |
| Licensed expression–reading pairs | 3,143 | Unique normalized N3 pairs |
| Comparable N3 pairs | 3,586 | Licensed N3 pairs plus 443 distinct comparison candidates |
| Canonical entries | 3,982 | Includes lexical recovery with level pending |
| Canonical senses | 4,679 | Includes 1,060 recovery-only senses with N3 status pending |
| Entries with a licensed N3 sense | 3,580 | Lexical entries can have distinct senses and forms |
| Senses with licensed N3 source evidence | 3,619 | Includes provisional source senses |
| Licensed rows attached to a JMdict sense | 3,199 | Unique compatible sense or explicit reviewed correction |
| Licensed rows with source sense pending | 1,127 | Preserved with their gloss claims and review reason |
| Senses with cross-level disagreement | 1,502 | Pair-level evidence and historical estimates for review |

### Recovery

All 443 comparison candidates and four Phase 2 reading annotations have a disposition. Among the 433 pairs with prior JMdict pointers, 429 have an independently attested lexical entry, two have licensed vocabulary evidence at another level and two have multiple compatible dictionary entries. Among the ten without pointers, five match licensed N2 pairs, four gained lexical evidence by checking attested spellings or affix notation and one remains held. The proposed link between 唯 and たった needs direct spelling and reading corroboration. Held cases retain locators and dictionary pointers. Recovery preserves eligible level references without assigning licensed N3 membership.

Three forms with a duplicated terminal `(かん)` were independently corroborated in existing N3 staging. The fourth, すみません, has licensed N5 sources and a matching JMdict interjection. Its N3 status remains pending. The original flagged rows remain traceable in the Phase 2 reconciliation.

### Sense and example adjudication

Reading and orthographic restrictions from the pinned JMdict entry and sense constrain each match. An entry can own several senses. Supported variants share an ID only with a compatible sense. Distinct homophones, homographs and source claims remain visible as separate senses or entries. Counter and affix notation, set expressions and grammaticalized vocabulary have category flags. Among 1,183 repeated-pair groups, 675 resolve to one corroborated sense, 32 preserve distinct senses and 476 include an unresolved claim.

`済ませる` is an ichidan transitive verb in the accepted sense. Its source claim “to be finished” remains traceable in the correction log. `降ろす` has separate verified dictionary senses for lowering an object and getting a passenger off. The source and prototype use examples tied to the specific sense.

Phase 2 provided 4,863 rights-verified JP/EN example pairs. The Phase 3 screen kept 2,113 as possible alignments for human review and held 2,750 for insufficient or ambiguous lexical or meaning cues. Another 737 licensed expression–reading pairs had no rights-verified example at intake. Every retained imported example carries individual Japanese and English sentence IDs, licenses and attributions. Held examples are identified by source row, position and sentence IDs. Vocabulary remains in staging when an example is held or unavailable.

## Handoff and verification

The 50-note prototype includes dictionary-linked vocabulary, AI-reviewed EN and VI meanings, original JP examples and EN/VI translations. The static Ocean & Ember Anki templates use the local Japanese voice for the reading and example. The code, schema, reports and raw support pins can be replayed from the versioned handoff. [Import guide](../../prototypes/n3/IMPORT.md) · [Reproduce Phase 3](../../N3_REPRODUCING.md)

Local checks covered 33 tests, schema validation of 13,395 Phase 2 staging rows and 3,982 canonical entries, 4,679 sense identities, candidate reconciliation and deterministic replay using the existing identity registry. Anki 25.09.2 backend QA imported 50 notes and 50 default cards, preserved existing review scheduling and FSRS state during a GUID-keyed update, and preserved the Kana preference and scheduled card on reimport. Human QA and desktop TTS playback remain pending. Stage 3 bulk Vietnamese fields remain nullable.

The owner cancelled third-party outreach on 2026-12-09. Official word-level counts remain unknown. The public Japanese wordfreq ranking classified 1,390 licensed senses as P3 and 914 as P4, with 1,315 unranked. The active build order is N3 → N4 → N5 → N2 and N1 is used for cross-level comparison. [Evidence and frequency methodology](phase-3-n3-evidence.md)
