# Testing
Run `python -m unittest discover -s tests -v`. The suite includes fixture checks for ZIP audit, reading normalization, stable IDs, variants, level conflicts, evidence tiers, source checks and the end-to-end staging projection. See the README for separate validation with the real inputs.

Independent-review regressions cover abnormal and annotated readings, missing corroboration and invalid source admission, English-ID and linked-text verification, incomplete exam evidence, JMdict reading restrictions and ZIP/member hash verification. Run the [reproduction guide](REPRODUCING.md) for schema and determinism checks against the full pins.

Phase 3 regressions exercise dictionary restrictions, duplicate adjudication, example alignment, incomplete level and frequency evidence, source reordering, explicit identity aliases and TSV GUIDs. The [Phase 3 replay guide](N3_REPRODUCING.md) contains real-input schema, deterministic build, ZIP and Anki backend checks. Human review and desktop Japanese TTS playback remain production gates.

v0.1.1 regressions cover partial gloss accounting, unresolved homographs, reviewed merges and splits, retention of retired GUIDs, cross-level and edition alias reuse, and conflicts in Kana, Kanji or mixed fronts. The real-input validator also compares each source gloss and example license reference with Phase 2, then verifies the v0.1.0 registry and all 50 preserved note identities.

Anki 25.9.2 backend QA exercises fresh TSV and APKG imports in separate disposable collections. It tests both prompted readings for おろす, verifies the Listening audio tags, blocks redundant fresh Kana cards and uses the v0.1.0 ZIP for the legacy review-state fixture. Desktop rendering and actual speech playback remain separate acceptance checks. [Recorded results](reports/coverage/phase-3-n3-remediation.md)

The public baseline audit on 2026-12-28 ran the 42 unit and fixture tests successfully using Python 3.12.16. Full pinned data, APKG/TSV generation and Anki backend replay require the separate handoff inputs. Phase 4 draft results are documented in [PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4); its 65-test study checkpoint is not part of the merged Phase 3 baseline.

Separate N5 English v0.6.0: `python -m unittest discover -s tests -p 'test_n5_public_audio.py' -v` verifies checksums, archive membership, credits, 718 + 718 distinct clips and matching GUIDs. The private checkpoint's static and backend tests are distinct; see [independent sync audit](prototypes/n5-english/STABLE_STUDY_AUDIT.md).
