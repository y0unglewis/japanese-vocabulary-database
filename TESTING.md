# Testing
Run `python -m unittest discover -s tests -v`. The suite includes fixture checks for ZIP audit, reading normalization, stable IDs, variants, level conflicts, evidence tiers, source checks and the end-to-end staging projection. See the README for separate validation with the real inputs.

Independent-review regressions cover abnormal and annotated readings, missing corroboration and invalid source admission, English-ID and linked-text verification, incomplete exam evidence, JMdict reading restrictions and ZIP/member hash verification. Run the [reproduction guide](REPRODUCING.md) for schema and determinism checks against the full pins.

Phase 3 regressions exercise dictionary restrictions, duplicate adjudication, example alignment, incomplete level and frequency evidence, source reordering, explicit identity aliases and TSV GUIDs. The [Phase 3 replay guide](N3_REPRODUCING.md) contains real-input schema, deterministic build, ZIP and Anki backend checks. Human review and desktop Japanese TTS playback remain production gates.

v0.1.1 regressions cover partial gloss accounting, unresolved homographs, reviewed merges and splits, retention of retired GUIDs, cross-level and edition alias reuse, and conflicts in Kana, Kanji or mixed fronts. The real-input validator also compares each source gloss and example license reference with Phase 2, then verifies the v0.1.0 registry and all 50 preserved note identities.

Anki 25.9.2 backend QA exercises fresh TSV and APKG imports in separate disposable collections. It tests both prompted readings for おろす, verifies the Listening audio tags, blocks redundant fresh Kana cards and uses the v0.1.0 ZIP for the legacy review-state fixture. Desktop rendering and actual speech playback remain separate acceptance checks. [Recorded results](reports/coverage/phase-3-n3-remediation.md)

The Phase 4 beta suite checks proof gates, stale semantic review digests, pinned recovery, cross-level fronts, append-only checkpoints and unmapping of local Anki preferences and tags. Real-input replay compares both build directories. In separate Anki 25.9.2 collections, the beta APKG and TSV have equivalent note fields and templates. The update QA starts from the pinned v0.1.1 APKG, adds review-log and FSRS fixtures and verifies they survive. [Beta replay and verification](N3_BETA_REPRODUCING.md)
