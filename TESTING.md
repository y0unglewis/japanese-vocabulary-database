# Testing
Run `python -m unittest discover -s tests -v`. The suite includes fixture checks for ZIP audit, reading normalization, stable IDs, variants, level conflicts, evidence tiers, source checks and the end-to-end staging projection. See the README for separate validation with the real inputs.

Independent-review regressions cover abnormal and annotated readings, missing corroboration and invalid source admission, English-ID and linked-text verification, incomplete exam evidence, JMdict reading restrictions and ZIP/member hash verification. Run the [reproduction guide](REPRODUCING.md) for schema and determinism checks against the full pins.

Phase 3 regressions exercise dictionary restrictions, duplicate adjudication, example alignment, incomplete level and frequency evidence, source reordering, explicit identity aliases and TSV GUIDs. The [Phase 3 replay guide](N3_REPRODUCING.md) contains real-input schema, deterministic build, ZIP and Anki backend checks. Human review and desktop Japanese TTS playback remain production gates.

v0.1.1 regressions cover partial gloss accounting, unresolved homographs, reviewed merges and splits, retention of retired GUIDs, cross-level and edition alias reuse, and conflicts in Kana, Kanji or mixed fronts. The real-input validator also compares each source gloss and example license reference with Phase 2, then verifies the v0.1.0 registry and all 50 preserved note identities.

Anki 25.9.2 backend QA exercises fresh TSV and APKG imports in separate disposable collections. It tests both prompted readings for おろす, verifies the Listening audio tags, blocks redundant fresh Kana cards and uses the v0.1.0 ZIP for the legacy review-state fixture. Desktop rendering and actual speech playback remain separate acceptance checks. [Recorded results](reports/coverage/phase-3-n3-remediation.md)

The Phase 4 beta suite checks proof gates, stale semantic review digests, supported adjective inflections, pinned recovery, cross-level fronts, append-only checkpoints and unmapping of local Anki preferences and tags. Beta.3 adds checks for incomplete fragment reviews, source conflicts and the separation of dictionary candidates from level support. Real-input replay compares both build directories and the handoff ZIP bytes.

Beta.4 adds regressions for sense-specific grammar rulings, both sides of licensed construction evidence, complete lexical bindings and cross-level matches with full qualifiers and POS. The pinned build compares every accepted Beta.3 TSV and enriched row byte for byte and verifies the original registry.

In separate Anki 25.9.2 collections, the Beta.4 APKG and TSV have equivalent note fields and templates. Upgrade tests start from the pinned v0.1.1, Beta.1, Beta.2 and Beta.3 APKGs, reimport the same TSV and check IDs, opt-in fields, card ordinals, due ordering, FSRS state and review logs. Tag tests check preview, preservation of personal and conflicting priority tags, schedule and idempotence. [Beta replay and verification](N3_BETA_REPRODUCING.md) · [Backend QA results](reports/coverage/phase-4-n3-beta4-backend-qa.json)

The N3 study builder verifies all Beta.4 ZIP members and checks the pinned hashes of the source ZIP, APKG and tagless TSV. Four unit tests cover assignment uniqueness, admission, cited page ranges and chapter-first order with stable within-unit priority. The real-input build reimports all 42 unit APKGs and the full APKG in Anki 25.9.2. It checks unit and new-card order, exact approved fields and tags, optional cards, full and partial combinations, repeat imports and the unchanged TSV update. Fixtures exercise card IDs, due dates, FSRS, review history and personal tags. [Study verification](reports/coverage/phase-4-n3-study.md)

The public documentation audit on 2026-12-28 independently ran 42/42 baseline fixture tests and 65/65 draft fixture tests using Python 3.12.16. Full pinned-data, APKG/TSV generation and Anki backend replay still require the separate handoff inputs.
