# Exam-first vocabulary policy

Owner decision: 2026-12-08. Apply to all N5–N1 levels, with active release order N3 → N4 → N5 → N2; N1 deferred. Study ordering is separate from dataset admission and linguistic QA.

## Evidence and limitations
Bebop v1.0: https://bebopjapanese.com/jlpt-word-list . Published 2026-09-26; official sample evidence from 2009 sample booklets and 2012 official workbooks. Reported distinct-word coverage N3 93.4%, N2 94.5%, N1 96.6%. Small sample, OCR uncertainty, AI level assignment, no individual human review. Public methodology does not establish access to complete per-word counts or per-document identities. No prediction of future exam recurrence is justified.

Use only permitted occurrence metadata and source links. No redistribution of questions, answer keys, exam text or restricted textbooks. Official exam/sample, community recollection and corpus evidence are separate categories. Do not treat sample as actual administered exam. Deduplicate documents across copies and mirrors; distinguish token occurrences from document counts. A word match requires reading/sense disambiguation where possible; flag ambiguous evidence, do not attribute it to every homograph. Unknown is null, never zero.

## Evidence fields
- source_id, source_version, source_url, evidence_kind (official_exam / official_sample / community_unverified / corpus / textbook), level, document_id (nullable), publication_date (nullable), token_count (nullable), distinct_document_count (nullable), match_status (verified / ambiguous / unverified), match_method, scope, attribution, and explicit occurrence confirmation (`present` or null).
- Keep source-level and entry-level evidence separate; aggregate reports may not be assigned to individual words.
- Deduplicate overlapping aggregate/direct counts; no fake years or source IDs.

## Priority tiers
| Tier | Required evidence |
|---|---|
| P1 | Verified attestation in two or more distinct, eligible official exam or sample documents at the target level or a relevant lower level, with verified canonical document IDs |
| P2 | Verified official attestation in one eligible document, or a verified positive official aggregate with individual document identities unknown |
| P3 | Independently supported core vocabulary when verified official attestation is unavailable |
| P4 | Measured extended vocabulary when an eligible ranking is available |
| Unknown | Evidence unavailable, ambiguous or out of scope |

Within a level, sort verified tiers P1 through P4 and keep unknown records after measured records. Within a tier, use verified distinct-document counts when scopes match, followed by eligible corpus frequency and a stable ID. Keep level disagreements and community reports visible in their own evidence fields.

## Anki behavior

Emit priority and evidence tags for verified fields. Apply the Phase 3 sort order to new notes in a fresh prototype deck and retain all due reviews, GUIDs and FSRS state on update. Report counts and unresolved evidence per tier and level.

The N3 learning edition introduces new cards in manifest unit order. Each unit keeps the Beta.4 priority and frequency sequence. Existing cards keep their due and FSRS state on update. [N3 study import](N3_STUDY_IMPORT.md)

Phase 2 implements official-evidence tier checks in the [evidence inventory](sources/exam-evidence.json). The owner cancelled all third-party outreach on 2026-12-09. N3 official exam and sample counts remain unknown at word level. Phase 3 uses the independent Japanese wordfreq 3.1.1 surface ranking for P3 at Zipf ≥ 4.00 and P4 below it, where a compatible single lexical entry and reading are identified within staging. Unknown and recovery-only senses have no tier. [N3 evidence report](reports/coverage/phase-3-n3-evidence.md)

Reporting works per vocabulary source, level, official evidence kind and measurement scope. An unmeasured scope or partly measured zero remains null. Zero is visible in its measured scope, and positive observations remain identifiable when measurement is partial. Each scope retains token and distinct-document measurements separately. A canonical document ID by itself only identifies a document. Verification of an occurrence can use a positive count or an explicit attestation. Evidence can be added after canonical normalization without resetting IDs.
