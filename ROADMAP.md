# Roadmap
| Phase | Deliverable | Exit gate |
|---|---|---|
| 0 | Governance, schema, CI and audit scaffold | PR review and checks |
| 1 | Source manifests and immutable snapshots | License/provenance approved |
| 2 | Coverage and candidate matches | Every input row reconciled |
| 3 | Normalized lexical entries and senses | IDs stable; conflicts tracked |
| 4 | Bilingual meaning and examples | Semantic review by batch |
| 5 | Anki and structured exports | Deterministic GUIDs; native TTS |
| 6 | QA | Structural, linguistic and import/update checks |
| 7 | Releases | Owner approval; separate releases by level |

Active build and release order is N3 → N4 → N5 → N2. N1 is deferred and available for cross-level comparison.

Phase 3 v0.1.0 delivers N3 canonical staging, traceable review queues and a 50-note Anki prototype. Human linguistic review, bulk Vietnamese enrichment and production export follow their own phase gates. [N3 work report](reports/coverage/phase-3-n3-normalization.md)

The owner merged the v0.1.1 prototype and accepted its Desktop import and study experience. Phase 4 starts with two partial enrichment batches and a private N3 beta. Retain the stable identity registry and the owner-approved card model. Desktop Japanese TTS playback and full human QA are Phase 6 gates. [Phase 4 checkpoint](reports/coverage/phase-4-n3-enrichment.md)

The owner cancelled third-party outreach on 2026-12-09. Independently available official evidence can be added when its scope and reuse rights are verified. A licensed corpus supports provisional new-card ordering while normalization continues. [Evidence report](reports/coverage/phase-3-n3-evidence.md)
