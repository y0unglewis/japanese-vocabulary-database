# Japanese Vocabulary Database

Japanese-only vocabulary for JLPT N5–N1, with English and Vietnamese meanings, sense-aligned examples and Anki exports. This is an unofficial study resource, not an official JLPT syllabus.

**Status** — Ocean & Ember N3 has a study edition with 2,324 reviewed Beta.4 notes across 42 lessons and self-study units. Outstanding evidence reviews stay in the Phase 4 backlog. The active build order is N3 → N4 → N5 → N2. N1 is deferred and used for comparison only.

## Workflow
Read AGENTS.md, TASKS.md, DATA_SOURCES.md, DATA_SCHEMA.md and DATA_QUALITY.md before changing data. Place the two ZIPs named in `sources/manifest.json` under `data/raw/`. Verify the ZIPs, acquire the pinned Bebop snapshots, and build local staging with Python 3.11 or newer.

```sh
python scripts/audit_sources.py --raw-dir data/raw
python -m scripts.bebop_extension --download
python -m scripts.collect_bebop
python -m scripts.support_inputs --download
python -m scripts.build_coverage --out-dir data/raw/phase-2-local
python -m unittest discover -s tests -v
```

The build uses local files and the pinned hashes in the manifest. Use `--shareable` with a fresh output directory to produce a vocabulary projection for handoff. The [reproduction guide](REPRODUCING.md) covers exact inputs, schema validation, reproducible builds and ZIP verification. See the [Phase 2 audit](reports/coverage/phase-2-coverage.md) and the [remediation report](reports/coverage/phase-2-remediation.md) for results.

## Outputs

Phase 2 produces per-level staging JSON and coverage reports. The Phase 3 v0.1.1 handoff adds canonical N3 entries and senses, two registry copies, review reports and the 50-note TSV with native Japanese Anki TTS templates. A separate APKG supports fresh-profile import. [Reproduce Phase 3](N3_REPRODUCING.md) · [Independent review report](reports/coverage/phase-3-n3-remediation.md) · [Anki import guide](prototypes/n3/IMPORT.md)

The Phase 4 handoff includes the enriched N3 dataset, held-sense decisions and evidence, identity associations, and Anki exports for a new profile or a GUID-based update. [Beta.4 results](reports/coverage/phase-4-n3-beta4.md) · [Beta import and update](N3_BETA_IMPORT.md) · [Phase 4 replay](N3_BETA_REPRODUCING.md)

The N3 study edition provides a complete APKG, one APKG per unit and a GUID-keyed tagless update for existing profiles. Its first 18 units follow confirmed lesson matches from Irodori Pre-Intermediate. Its 24 self-study units cover supplemental vocabulary. [Study import and rebuild](N3_STUDY_IMPORT.md) · [Study staging report](reports/coverage/phase-4-n3-study.md)

## Licensing
See NOTICE.md. Upstream data terms apply. Code licensing is pending owner approval. No textbook scans or unapproved datasets are redistributed.
