# Phase 3 N3 independent review · v0.1.1

Replayed Draft PR #3 at review checkpoint `b09c2ad822f202d4042fa4b85eee874c16a80e4d` with the owner-supplied v0.1.0 ZIP. Its SHA-256 matched `6d823ded76958bbe5b695ecfd1462b5598012859eef4b0552b7a55ee74801216`. CRC and the hashes and sizes of 39 manifest-listed members passed. The build used the baseline registry, the JMdict and wordfreq members extracted from that ZIP, the pinned Phase 2 handoff and the original comparison archive.

## JVD-007 · Source claims

Every original English gloss field remains visible in order. Each fragment is classified using qualified gloss evidence. A fragment supported by a competing compatible dictionary sense or explicitly rejected in a reviewed correction is conflicting. A fragment without enough evidence remains unassigned. Candidate sense pointers remain on the source claim. A partially supported row retains a provisional dictionary relationship. Unresolved source rows get independent anchors. The v0.1.0 registry already had one anchor per unresolved row.

| Reconciliation | v0.1.0 | v0.1.1 |
|---|---:|---:|
| Licensed input rows | 4,326 | 4,326 |
| Licensed expression–reading pairs | 3,143 | 3,143 |
| Canonical entries | 3,982 | 3,982 |
| Canonical senses | 4,679 | 4,679 |
| Entries / senses with licensed N3 source evidence | 3,580 / 3,619 | 3,580 / 3,619 |
| Dictionary-linked rows for which every fragment matches | Previously grouped with partials | 2,439 |
| Dictionary-linked rows with provisional gloss claims | Previously grouped with complete matches | 760 |
| Source-only rows pending sense confirmation | 1,127 | 1,127 |
| Rights-verified examples with possible alignment / held | 2,113 / 2,750 | 2,113 / 2,750 |
| Recovery-only senses with pending N3 status | 1,060 | 1,060 |

The 6,760 original English fields yielded 8,105 classified fragments, with 4,878 matched, 8 conflicting and 3,219 unassigned. Of 443 recovery cases, 433 have lexical evidence, 7 are licensed at another level and 3 are held. Three of the four reading annotations are represented in N3 staging. The remaining form has independent lexical evidence and retains pending N3 status. All 4,863 example dispositions and the Japanese/English licensing provenance were checked. The example screen remains a heuristic for subsequent linguistic review.

## JVD-008 · Identity and migration

Both registry copies in the handoff have identical bytes. All 3,982 entry IDs, 4,679 sense IDs and 4,679 GUIDs were preserved, including the 50 prototype notes. Zero new or retired identities and zero moved bindings are recorded for v0.1.1. The `reports/identity-transitions.json` report lists the 50 prototype mappings and the full changeset for each identity category.

For future reviewed corrections, the registry supports direct aliases for a changed edition anchor. A reviewed provisional-to-dictionary merge retains the retired GUID and selects the target's existing GUID as survivor. An existing retired card stays in its collection for an owner decision about its separate review history. A reviewed split keeps the old GUID on the original sense and allocates a new GUID to the new sense. The tested migration workflow runs on lexical data. It checks exact source bindings and refuses ambiguous or implicit moves. N4, N5 and N2 will reuse one registry when their own normalization starts. [Migration procedure](../../N3_REPRODUCING.md)

## JVD-009 · Prototype

All 50 notes were AI-reviewed against the pinned JMdict entry and sense plus the JP/EN/VI content, with a per-note rationale and digest. The 事情 example now uses 返事を保留する for delaying one's own reply. 下ろす and 降ろす have self-contained usage notes and different Vietnamese context cues for おろす. Grammar labels use Vietnamese terminology. 誤解 illustrates a transitive を construction and 納得 an intransitive に construction. Both notes retain their noun and verbal meanings, and each usage note states both valencies recorded for the dictionary sense. [Per-note review](../../prototypes/n3/sense-review.tsv)

| Collision audit | Licensed N3 inventory | Prototype |
|---|---:|---:|
| Written expression shared by multiple senses | 517 | 0 duplicated default fronts |
| Normalized reading shared by multiple senses | 580 | 1 Kana group and 1 Listening group for おろす, both resolved by context cues |
| Expression–reading pair shared by multiple senses | 508 | 0 shared pairs |
| Expression and reading with identical visible text within a pair | 412 | 3 suppressed fresh Kana cards |
| Folded surface shared across written and reading roles for multiple senses | 107 | 0 indistinguishable mixed visual fronts |

The inventory groups are review candidates. For a sense-specific export, require a reviewed distinguishing cue on ambiguous surfaces and reject duplicate rendered prompts. AI review checks that the cue sets context without supplying the answer. A future multi-meaning design would need a separately reviewed identity policy. Eligible Kana cards are opt-in. The legacy marker preserves any existing Kana card for わざわざ, あいにく or ついでに. Listening cards play the local Japanese voice without visible Japanese on the front and are off by default. [Anki instructions](../../prototypes/n3/IMPORT.md)

On Anki 25.9.2, the APKG and TSV each imported 50 notes with 50 default cards into separate disposable collections. A baseline-to-v0.1.1 update preserved eight scheduled card states and review-history fixtures, four Kana preferences and three pre-existing Kana-only cards. Tests also verified distinct rendered backend cues and audio tags for the two おろす cards. Human linguistic review and desktop rendering and TTS playback remain pending.

## Verification scope

Local verification ran 42 unit and fixture tests, schema-checked 13,395 Phase 2 rows and 3,982 canonical entries, and verified 4,679 sense identities. Both staging builds used the prior registry with different Python hash seeds. The reproducible ZIP includes the TSV, templates, licensed replay inputs, both registry copies and internal file hashes. The separately delivered APKG is generated by Anki for a fresh profile.

Official administered and sample evidence remains unknown. Wordfreq method and scope are the same as the baseline, with 1,390 P3, 914 P4 and 1,315 unranked licensed senses. The work is limited to N3 staging and the 50-note prototype. The active order remains N3 → N4 → N5 → N2, with N1 used for comparison. Owner approval is the gate for merging and bulk enrichment.
