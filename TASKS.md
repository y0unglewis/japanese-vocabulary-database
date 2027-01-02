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
- [x] PR #3 merged into develop (v0.1.1). The Phase 4 handoff records owner acceptance of its Desktop import and study experience.
- [ ] Complete full human linguistic QA and actual Desktop Japanese TTS playback (Phase 6).
- [ ] Apply canonical normalization to subsequent levels in order N4 → N5 → N2 after owner acceptance of N3 study staging. Keep N1 comparison-only.
- [ ] P4: Enrich EN/VI glosses and sense-aligned examples. Review in small batches, N3 then N4 then N5 then N2. N1 is deferred.
- [x] Prototype Anki model, native Japanese TTS markup, optional Kana/listening and stable GUIDs.
- [ ] P5: Finish production-level structured and Anki exports.
- [ ] P6: Run quality gates, human linguistic QA, clean profile import and reimport test; confirm no progress loss.
- [ ] P7: Release eligible decks individually in order N3 → N4 → N5 → N2; defer N1. Include attribution, version and reports; owner approval required.

## Phase 4 draft checkpoint (not merged)

See [PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4) for the current beta source and its separate reports.

- [x] Draft reports 2,324 AI-reviewed Beta.4 study notes across 42 units, with generated full/per-unit APKGs and a tagless TSV update.
- [ ] Obtain owner acceptance of N3 study staging before N4.
- [ ] Resume batch-30: 2,120 outstanding evidence reviews; retain 143 other-level candidates and 92 reviewed associations in the audit.
- [ ] Complete Phase 6 human QA and Desktop Japanese TTS playback and Phase 7 release approval. Keep the draft open until reviewed.

## Exam-first requirements (owner decision)
- [x] Audit word-level evidence availability and implement the metadata and tier checks.
- [x] Record the owner decision of 2026-12-09 cancelling the earlier task to request word-level data or document IDs from Bebop or other third parties. Preserve the prior evidence inventory in the [follow-up record](reports/coverage/bebop-research-evidence.md).
- [x] Record which Bebop fields are available in the extension, website and research materials. Proceed with normalization while exact exam/frequency metadata is pending.
- [x] Investigate public evidence and pin the Japanese wordfreq snapshot for provisional new-card order. Record word-level official exam and sample fields as unknown. [Research and ranking](reports/coverage/phase-3-n3-evidence.md)
- [ ] Attach eligible public official occurrence metadata when available. Verify reading and sense identities, document scope and distinct counts.
- [ ] P5: Export priority tags and deterministic new-card ordering without affecting due reviews or GUIDs.
- [ ] P6: Test ranking, missing evidence, conflicting levels and scheduling preservation; report priority counts per level.

## Separate N5 English study edition (owner-directed)
- [x] Record v0.5.0 progress: 718 recognition notes, JP/EN examples and vocabulary clips; 38 Anki and 20 static checks reported in the handoff.
- [x] v0.6.0: generate 718 sentence clips, verify all 1,436 media references and preserve the vocabulary bytes. Handoff reports scheduling preservation in 46 Anki backend checks; independent static audit and fallback build recorded separately.
- [x] Owner accepted the N5 v0.6.0 tablet study experience; stable for private study. All generated audio archived with hashes and credit.
- [ ] Human linguistic/listening QA, pitch accent, systematic Desktop/mobile compatibility and publication-rights review. Keep the full handoff private until approved.
- [x] Next separate study milestone: integrate N4 English edition v0.6.0 checkpoint separately from canonical N3.

## Separate N4 English study edition (owner-directed)
- [x] Integrate v0.6.0 checkpoint (`prototypes/n4-english/`): 668 recognition notes/cards, 540 populated Sino-Vietnamese fields, 668 JP/EN example pairs, 57 linguistic corrections, 4 vocabulary + 28 sentence pronunciation overrides, templates/CSS, scripts, validation reports, artifact hashes, and 5 public audio-only archives (668 vocab + 668 sentence MP3s).
- [x] Record reported historical tests (15/15 static, 91/91 Anki 26.11 backend) separately from locally rerun independent verification (ZIP/SQLite/GUID/media/lock/rebuild + public archive regression tests).
- [ ] Resolve or disposition the 6 open Sino-Vietnamese review items in `prototypes/n4-english/review_queue.tsv` (`4 filled_but_check`, `2 held_blank`).
- [ ] Real-device acceptance on Anki Desktop and AnkiDroid (offline playback and layout).
- [ ] Human listening, naturalness, pitch-accent QA, and public lexical redistribution-rights review. Keep complete APKG and private checkpoint offline until approved.

## Future vocabulary expansion (N5–N4; not performed in this PR)
- [ ] Audit N5 (718) and N4 (668) coverage — 1,386 combined notes, not exhaustive N5–N4 coverage — against all 50 Minna no Nihongo lessons and the repository's existing vocabulary datasets.
- [ ] Identify missing vocabulary, duplicate entries, spelling variants, and lexical/level conflicts.
- [ ] Verify source licensing and reuse rights before admitting any new lexical items or textbook tags.
- [ ] Preserve all existing note GUIDs, card identities, and study progress during any future expansion.
- [ ] Do **not** perform expansion as part of the N4 v0.6.0 integration PR.
