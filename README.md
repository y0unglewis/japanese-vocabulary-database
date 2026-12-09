# Japanese Vocabulary Database

Japanese-only vocabulary for JLPT N5–N1, with English and Vietnamese meanings, sense-aligned examples and Anki exports. This is an unofficial study resource, not an official JLPT syllabus.

**Status** — Phase 3 N3 staging and a 50-note Ocean & Ember prototype are available for review. The active build order is N3 → N4 → N5 → N2. N1 is deferred and used for comparison only.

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

Phase 2 produces per-level staging JSON and coverage reports. Phase 3 adds canonical N3 entries and senses, an identity registry, six review reports and a 50-note TSV with native Japanese Anki TTS templates. The versioned ZIP contains licensed outputs, manifests and import instructions. The repository tracks the build, the pins and aggregate reports. [Reproduce Phase 3](N3_REPRODUCING.md) · [Normalization report](reports/coverage/phase-3-n3-normalization.md) · [Anki import guide](prototypes/n3/IMPORT.md)

## Licensing
See NOTICE.md. Upstream data terms apply. Code licensing is pending owner approval. No textbook scans or unapproved datasets are redistributed.
