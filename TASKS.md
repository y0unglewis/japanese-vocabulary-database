# Task backlog

- [x] P0: Governance scaffold merged; PR and develop CI successful.
- [x] Verify SHA-256, CRC and ZIP commit provenance for both uploaded snapshots.
- [x] Pin the Bebop Chrome package, per-level JSON packs, attribution and matching web vocabulary snapshot.
- [x] Record licensing and admission decisions for active sources and textbook, dictionary and corpus references.
- [x] Reconcile all active input rows and N1 comparison rows. Produce coverage, Bebop additions, duplicate candidates, level conflicts and missing-field reports.
- [x] Remediate JVD-001 through JVD-006, rerun the pinned inputs and document the [results](reports/coverage/phase-2-remediation.md).
- [ ] Verify reuse rights and the exact source edition before adding any textbook membership tags.
- [ ] Review reading annotations and the JMdict candidate queue for comparison-only vocabulary, starting with N3. Confirm identity, sense, level and reuse before staging.
- [ ] P3: Normalize expressions/readings, maintain stable IDs, distinguish senses, adjudicate JLPT disagreements.
- [ ] P4: Enrich EN/VI glosses and sense-aligned examples. Review in small batches, N3 then N4 then N5 then N2. N1 is deferred.
- [ ] P5: Implement Anki model, native Japanese TTS, optional kana/listening cards, stable GUIDs and exports.
- [ ] P6: Run quality gates, human linguistic QA, clean profile import and reimport test; confirm no progress loss.
- [ ] P7: Release eligible decks individually in order N3 → N4 → N5 → N2; defer N1. Include attribution, version and reports; owner approval required.

## Exam-first requirements (owner decision)
- [x] Audit word-level evidence availability and implement the metadata and tier checks.
- [ ] Obtain permitted per-word Bebop sample counts and canonical document IDs where available. Review administered-exam metadata separately from published practice documents.
- [x] Record which Bebop fields are available in the extension, website and research materials. Proceed with normalization while exact exam/frequency metadata is pending.
- [ ] Resolve reading and sense identities before attaching evidence to canonical entries.
- [ ] P5: Export priority tags and deterministic new-card ordering without affecting due reviews or GUIDs.
- [ ] P6: Test ranking, missing evidence, conflicting levels and scheduling preservation; report priority counts per level.
