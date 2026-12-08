# Japanese Vocabulary Database

Japanese-only vocabulary for JLPT N5–N1, with English and Vietnamese meanings, sense-aligned examples and Anki exports. This is an unofficial study resource, not an official JLPT syllabus.

**Status:** Phase 0 scaffold; no production-ready deck yet. Active build priority: N3 → N4 → N5 → N2; N1 deferred.

## Workflow
Read AGENTS.md, TASKS.md, DATA_SOURCES.md, DATA_SCHEMA.md and DATA_QUALITY.md before changing data. Keep source archives local under data/raw/; audit them using:
```sh
python scripts/audit_sources.py --raw-dir data/raw
python -m unittest discover -s tests
```
Place the two exact archives named in sources/manifest.json there. No API keys, paid services, or Anki add-ons are required for this audit.

## Outputs (planned)
Versioned JSON, CSV/TSV, SQLite and APKG by level; coverage, provenance, corrections and release reports. Native Anki TTS is planned; no claim of recorded audio or successful desktop import yet.

## Licensing
See NOTICE.md. Upstream data terms apply. Code licensing is pending owner approval. No textbook scans or unapproved datasets are redistributed.
