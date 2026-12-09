# Testing
Run `python -m unittest discover -s tests -v`. The suite includes fixture checks for ZIP audit, reading normalization, stable IDs, variants, level conflicts, evidence tiers, source checks and the end-to-end staging projection. See the README for separate validation with the real inputs.

Independent-review regressions cover abnormal and annotated readings, missing corroboration and invalid source admission, English-ID and linked-text verification, incomplete exam evidence, JMdict reading restrictions and ZIP/member hash verification. Run the [reproduction guide](REPRODUCING.md) for schema and determinism checks against the full pins.

Keep sense QA, canonical GUID stability, production Anki import/reimport and TTS checks for their release phases. The Phase 2 report records which commands ran on the pinned real snapshots.
