# Task backlog

- [x] P0: Governance scaffold merged; PR and develop CI successful.
- [ ] P0/P1 carryover: validate schema beyond scaffold tests, run exact archive audit and confirm upstream data licensing.
- [ ] P1: Pin source snapshots, verify upstream rights and gather independent eligible sources. Include Minna, Mimikara, Soumatome and Tango as candidates only.
  - [x] Initial source research and limitations report (reports/coverage/phase-1-source-research.md).
  - [ ] Obtain eligible machine-readable snapshots and confirm source versions, hashes and counts.
  - [ ] Verify textbook membership and reuse terms before any ingestion.
- [ ] P2: Reconcile all source rows (accepted / matched / excluded with reason / unresolved). Produce coverage and duplicate candidate reports by level and source family.
- [ ] P3: Normalize expressions/readings, maintain stable IDs, distinguish senses, adjudicate JLPT disagreements.
- [ ] P4: Enrich EN/VI glosses and sense-aligned examples. Review in small batches, N3 then N4 then N5 then N2. N1 is deferred.
- [ ] P5: Implement Anki model, native Japanese TTS, optional kana/listening cards, stable GUIDs and exports.
- [ ] P6: Run quality gates, human linguistic QA, clean profile import and reimport test; confirm no progress loss.
- [ ] P7: Release eligible decks individually in order N3 → N4 → N5 → N2; defer N1. Include attribution, version and reports; owner approval required.

## Exam-first requirements (owner decision)
- [ ] P1/P2: Obtain permitted word-level exam occurrence evidence, document source/coverage and limitations; investigate availability of Bebop per-word counts.
- [ ] P2/P3: Resolve reading/sense matching; distinguish distinct documents from token occurrences and unknown from zero.
- [ ] P5: Export priority tags and deterministic new-card ordering without affecting due reviews or GUIDs.
- [ ] P6: Test ranking, missing evidence, conflicting levels and scheduling preservation; report priority counts per level.
