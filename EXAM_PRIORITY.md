# Exam-first vocabulary policy

Owner decision: 2026-12-08. Apply to all N5–N1 levels, with active release order N3 → N4 → N5 → N2; N1 deferred. Study ordering is separate from dataset admission and linguistic QA.

## Evidence and limitations
Bebop v1.0: https://bebopjapanese.com/jlpt-word-list . Published 2026-09-26; official sample evidence from 2009 sample booklets and 2012 official workbooks. Reported distinct-word coverage N3 93.4%, N2 94.5%, N1 96.6%. Small sample, OCR uncertainty, AI level assignment, no individual human review. Public methodology does not establish access to complete per-word counts or per-document identities. No prediction of future exam recurrence is justified.

Use only permitted occurrence metadata and source links. No redistribution of questions, answer keys, exam text or restricted textbooks. Official exam/sample, community recollection and corpus evidence are separate categories. Do not treat sample as actual administered exam. Deduplicate documents across copies and mirrors; distinguish token occurrences from document counts. A word match requires reading/sense disambiguation where possible; flag ambiguous evidence, do not attribute it to every homograph. Unknown is null, never zero.

## Proposed evidence fields
- source_id, source_version, source_url, evidence_kind (official_exam / official_sample / community_unverified / corpus / textbook), level, document_id (nullable), publication_date (nullable), token_count (nullable), distinct_document_count (nullable), match_status (verified / ambiguous / unverified), match_method, scope, attribution, and explicit occurrence confirmation (`present` or null).
- Keep source-level and entry-level evidence separate; aggregate reports may not be assigned to individual words.
- Deduplicate overlapping aggregate/direct counts; no fake years or source IDs.

## Priority tiers
P1 Exam: verified attestation in at least two distinct official exam/sample documents, with document identity and same target level or relevant lower level verified. P2 Attested: verified attestation in at least one official document, or reliable positive aggregate attestation with document identities unknown. P3 Core: independent frequency or approved textbook evidence supports common/core vocabulary, no verified official attestation known. P4 Extended: remaining admitted vocabulary. Missing evidence does not imply never tested.
Within a level, sort P1, P2, P3, P4; within a tier use verified distinct-document count when comparable, then reliable frequency and stable ID. Unknown evidence sorts after known evidence for the same comparable metric; no token-count comparison across different corpus scopes. Retain conflicting level evidence rather than overwriting level. Community recollection alone cannot promote to P1/P2.

## Anki behavior (planned)
Tags Priority::P1 through Priority::P4, Evidence::OfficialSample / OfficialExam / CommunityUnverified only where supported; no unsupported labels. Use deterministic new-card position ordering, not a scheduling reset. Reviews due remain governed by FSRS. Keep stable GUIDs; do not duplicate cards for priority. Optional filtered study by tags must not disrupt scheduling. Report counts and unresolved evidence per tier and level.

Phase 2 implements the tier checks and reads [the evidence inventory](sources/exam-evidence.json). Approving a future metadata source requires verified rights, evidence kind and canonical document IDs for document-level promotion. Keep individual word, reading and sense attribution traceable. Current Bebop packs provide classification methods, dictionary links and example provenance. Word-level exam counts and document IDs remain unavailable, so the current staging priorities are null.

Reporting works per vocabulary source, level, official evidence kind and measurement scope. An unmeasured scope or partly measured zero remains null. Zero is visible in its measured scope, and positive observations remain identifiable when measurement is partial. Each scope retains token and distinct-document measurements separately. A canonical document ID by itself only identifies a document. Verification of an occurrence can use a positive count or an explicit attestation. Evidence can be added after canonical normalization without resetting IDs.
