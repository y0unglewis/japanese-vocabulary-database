# Phase 1–2 independent review remediation

The review started from `bfafe4c8d16f11c8dc0343e42331f6444aaf8955`. The corrected run covers the pinned snapshots and active order N3 → N4 → N5 → N2. N1 remains available for cross-level comparison.

| Finding | Cause and correction | Actual impact |
|---|---|---|
| JVD-001 · Passed | The old status was assigned before reading validation. Kana and conventional single-boundary affix notation now produce keys. Ambiguous annotations, missing readings and abnormal content retain their raw data and a distinct review reason. | 56 active Open Anki JLPT rows moved from valid to unresolved, including 55 annotations and one non-kana reading. With the two previously missing readings, the active review queue contains 58 rows without comparable keys. A further 23 N1 rows moved to unresolved for comparison purposes. The validator retained 226 active affix spellings and 35 at N1. |
| JVD-002 · Passed | The reconciliation report and export used different admission rules. Both now derive from one disposition with a reason. Tests cover missing Bebop web corroboration and an unapproved status. | All 29,843 source rows have a disposition. The 13,395 IDs marked `staged` exactly match the projected output. The real snapshots had zero rows blocked solely by these two admission checks. |
| JVD-003 · Passed | OpenJLPT supplied a Japanese sentence ID and the old projection assumed its translation license. Both sentences now require an exact or typography-equivalent text match, a direct translation link and attribution and license verification in the pinned Tatoeba export. | 34,832 example pairs checked. 15,619 verified and 19,213 held. OpenJLPT contributes 2,855 verified pairs and Bebop 12,764. The lexical projection retains its 13,395 rows. |
| JVD-004 · Passed | A global presence flag treated unmeasured buckets as zero. Reports now track source, level, evidence kind and scope. Token counts and distinct documents stay separate. Study tiers require verified positive evidence, and a document pointer alone cannot promote a word. | Zero word-level observations in the real input. All 12 active source–level buckets remain unknown for both official evidence kinds. Fixtures verify partial, explicit-zero, positive and duplicate-document cases. |
| JVD-005 · Passed | The previous coverage report combined candidate and licensed pairs. The new report counts both at each level and in the active-level union. The unstaged queue preserves source locators and includes reading-compatible JMdict pointers. | 9,759 distinct candidate pairs, 9,174 licensed staging pairs and 585 comparison-only pairs across the active levels. JMdict supports 471 of the 585 comparison-only pairs as candidates. Canonical entry/sense totals remain pending. |
| JVD-006 · Passed | The old handoff had no internal file manifest and verified the Bebop web projection digest alone. The replay now checks exact web, vocabulary and support snapshots, validates staging and packages an auditable ZIP. | 18,827 local and 13,395 shareable rows validated. Two builds of the shareable tree matched byte for byte. The ZIP contains a SHA-256 and size manifest of all other members and the packaging command verifies the ZIP checksum. |

## Licensed vocabulary and the recovery queue

| Level | Candidate pairs | Licensed staging pairs | Comparison-only pairs | Comparison-only pairs with JMdict candidates | Rows without a comparable pair |
|---|---:|---:|---:|---:|---:|
| N3 | 3,586 | 3,143 | 443 | 433 | 4 |
| N4 | 1,211 | 1,131 | 80 | 41 | 16 |
| N5 | 1,100 | 1,030 | 70 | 55 | 18 |
| N2 | 4,904 | 4,615 | 289 | 234 | 20 |
| Distinct across active levels | 9,759 | 9,174 | 585 | 471 | 58 |

The per-level queue has 882 comparison-only pair–level combinations. Of those, 296 have licensed staging at another active level. Those matches still require a level decision. The 9 December JMdict snapshot covered 219,482 dictionary entries in the scan. Its match pointers preserve writing and reading restrictions and recognizable affix roles. Assigning a lexical identity, sense and JLPT level still requires adjudication. The remaining 114 globally comparison-only pairs lack a compatible JMdict pointer from this scan. The row reconciliation retains all 58 unresolved input rows for separate reading review.

The covered inventory consists of source rows and written-form/reading pairs. Canonical lexical entries and senses have not been counted. The current release-ready pair count is zero against the project's linguistic, bilingual and export gates. Missing exam evidence remains optional for progress on normalization.

## Example rights

| Source | Input pairs | Verified | Held |
|---|---:|---:|---:|
| OpenJLPT | 8,870 | 2,855 | 6,015 |
| Bebop | 25,962 | 12,764 | 13,198 |

Verified pairs carry separate JA and EN sentence IDs, original links, contributors and license URLs. The verifier uses the sentence-specific CC0 snapshot when applicable and otherwise uses the Tatoeba text terms for attributable records. Held pairs retain their source locators and reasons in `example-rights`. Missing IDs, an unavailable direct translation link, differing text, unverified attribution and other source licenses may require further review. Preserve the underlying vocabulary row and either clear the example's provenance or author a sense-aligned replacement during enrichment.

## Checks and remaining work

The run checked both original ZIPs, the CRX and its member hashes, the Bebop website snapshot and the six JMdict/Tatoeba support files. The 25 unit and integration tests passed. The real-data schema and reconciliation checks passed before packaging. Follow [the reproduction guide](../../REPRODUCING.md) with retained inputs if publishers have advanced their live downloads.

Native Bebop word-level occurrence metadata, exact frequency/rank and a cross-release lexical-ID contract remain pending. The [Bebop evidence follow-up](bebop-research-evidence.md) records the available card IDs and lawful acquisition paths. Schedule canonical review in the established level order while those research fields are pending.
