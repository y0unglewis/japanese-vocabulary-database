# Task backlog

- [x] P0: Governance scaffold merged; PR and develop CI successful.
- [x] Verify SHA-256, CRC and ZIP commit provenance for both uploaded snapshots.
- [x] Pin the Bebop Chrome package, per-level JSON packs, attribution and matching web vocabulary snapshot.
- [x] Record licensing and admission decisions for active sources and textbook, dictionary and corpus references.
- [x] Reconcile all active input rows and N1 comparison rows. Produce coverage, Bebop additions, duplicate candidates, level conflicts and missing-field reports.
- [x] Remediate JVD-001 through JVD-006, rerun the pinned inputs and document the [results](reports/coverage/phase-2-remediation.md).
- [ ] Verify reuse rights and the exact source edition before adding any textbook membership tags.
- [x] Reconcile the N3 queue of 443 unstaged pairs and four reading annotations. Keep three pair cases held and retain recovered forms with their independent level evidence.
- [x] Build N3 canonical staging and a persistent ID registry. Reconcile source claims, duplicate groups, example candidates and level conflicts in the [Phase 3 report](reports/coverage/phase-3-n3-normalization.md).
- [x] Produce the versioned Phase 3 handoff and 50-note Ocean & Ember prototype. Check import, GUID-keyed updates, FSRS preservation and Kana opt-in with the Anki backend.
- [x] Remediate JVD-007, JVD-008 and JVD-009. Deliver the v0.1.1 review changes on PR #3, the corrected ZIP and TSV, and the fresh-profile APKG. [Independent review results](reports/coverage/phase-3-n3-remediation.md)
- [ ] Review pending N3 senses, examples and disagreements in batches. Assess eligible evidence before promoting recovery-only forms to the licensed N3 set.
- [x] Owner merged PR #3 and accepted import and study experience in Anki Desktop for the 50-note v0.1.1 prototype.
- [x] Deliver the first two Phase 4 bilingual batches, a private beta and a resume checkpoint. [Phase 4 report](reports/coverage/phase-4-n3-enrichment.md)
- [x] Replay the accepted Beta.1 checkpoint and process batch-03 through batch-10. Review all 744 queued P3 senses and the first 220 P4 senses. Preserve 257 earlier notes and test both upgrade paths, including optional additive project tags. [Beta.2 results](reports/coverage/phase-4-n3-beta2.md)
- [x] Complete batches 11–17 from Beta.2. Review 338 P4 and 462 unranked senses, admit 795 and record five editorial holds.
- [x] Re-screen 2,669 held decisions, resolve 25 through batches 18–19 and verify the cumulative Beta.3 handoff against all 1,215 Beta.2 notes. [Beta.3 results](reports/coverage/phase-4-n3-beta3.md)
- [x] Deliver the Beta.4 checkpoint for batches 20–29. Preserve 2,035 Beta.3 notes, add 289 reviewed N3 notes, associate 92 source identities with existing senses and record 143 sense-supported other-level candidates. [Beta.4 report](reports/coverage/phase-4-n3-beta4.md)
- [x] Package the 2,324 admitted Beta.4 notes for N3 study with a complete APKG, one APKG per lesson or self-study unit, tagless TSV update and a verified ZIP. [Study staging report](reports/coverage/phase-4-n3-study.md)
- [ ] Obtain owner approval of the N3 study staging milestone before N4.
- [ ] Retain the 2,120 outstanding reviews and reopen conditions at batch-30 for further N3 evidence work. Study staging can proceed with the admitted subset.
- [ ] Phase 6: Complete full human linguistic QA and Desktop Japanese TTS playback. The owner deferred the playback check from Phase 4.
- [ ] Apply canonical normalization to subsequent levels in order N4 → N5 → N2 after owner approval of N3 study staging. Keep N1 comparison-only.
- [ ] P4: Enrich EN/VI glosses and sense-aligned examples. Review in small batches, N3 then N4 then N5 then N2. N1 is deferred.
- [x] Prototype Anki model, native Japanese TTS markup, optional Kana/listening and stable GUIDs.
- [ ] P5: Finish production-level structured and Anki exports.
- [ ] P6: Run quality gates, human linguistic QA, clean profile import and reimport test; confirm no progress loss.
- [ ] P7: Release eligible decks individually in order N3 → N4 → N5 → N2; defer N1. Include attribution, version and reports; owner approval required.

## Exam-first requirements (owner decision)
- [x] Audit word-level evidence availability and implement the metadata and tier checks.
- [x] Record the owner decision of 2026-12-09 cancelling the earlier task to request word-level data or document IDs from Bebop or other third parties. Preserve the prior evidence inventory in the [follow-up record](reports/coverage/bebop-research-evidence.md).
- [x] Record which Bebop fields are available in the extension, website and research materials. Proceed with normalization while exact exam/frequency metadata is pending.
- [x] Investigate public evidence and pin the Japanese wordfreq snapshot for provisional new-card order. Record word-level official exam and sample fields as unknown. [Research and ranking](reports/coverage/phase-3-n3-evidence.md)
- [ ] Attach eligible public official occurrence metadata when available. Verify reading and sense identities, document scope and distinct counts.
- [x] Beta study exports implement priority tags and deterministic ordering; GUID-keyed upgrades preserve schedules in tested fixtures.
- [ ] P5: Carry the same controls into production exports.
- [ ] P6: Test ranking, missing evidence, conflicting levels and scheduling preservation; report priority counts per level.
