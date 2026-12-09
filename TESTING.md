# Testing
Run `python -m unittest discover -s tests -v`. The suite includes fixture checks for ZIP audit, reading normalization, stable IDs, variants, level conflicts, evidence tiers, source checks and the end-to-end staging projection. See the README for separate validation with the real inputs.

Independent-review regressions cover abnormal and annotated readings, missing corroboration and invalid source admission, English-ID and linked-text verification, incomplete exam evidence, JMdict reading restrictions and ZIP/member hash verification. Run the [reproduction guide](REPRODUCING.md) for schema and determinism checks against the full pins.

Phase 3 regressions exercise dictionary restrictions, duplicate adjudication, example alignment, incomplete level and frequency evidence, source reordering, explicit identity aliases and TSV GUIDs. The [Phase 3 replay guide](N3_REPRODUCING.md) contains real-input schema, deterministic build, ZIP and Anki backend checks. Human review and desktop Japanese TTS playback remain production gates.
