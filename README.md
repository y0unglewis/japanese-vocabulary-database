# Japanese Vocabulary Database

Japanese-only vocabulary for JLPT N5–N1, with English and Vietnamese meanings, sense-aligned examples and Anki exports. This is an unofficial study resource, not an official JLPT syllabus.

**Status** — Phase 1–2 source audit, staging and independent review remediation. Active build priority is N3 → N4 → N5 → N2. N1 is deferred to a later release.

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

Phase 2 produces staging JSON and CSV/JSON reports for coverage, additions, duplicate candidates, level conflicts, missing fields, row reconciliation and exam evidence. Later phases cover canonical senses, bilingual enrichment, SQLite and Anki exports with native Japanese TTS.

## Licensing
See NOTICE.md. Upstream data terms apply. Code licensing is pending owner approval. No textbook scans or unapproved datasets are redistributed.
