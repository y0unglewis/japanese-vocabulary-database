# Testing
Run python -m unittest discover -s tests and python scripts/audit_sources.py --raw-dir data/raw with both local archives. The scaffold audit checks SHA-256, ZIP integrity, expected files, parseable rows and counts. It does not verify translation, legal eligibility, or completeness.

Future tests: candidate matches (homophones, variants, Unicode, multi-sense), coverage reconciliation, JSON schema, sense QA, GUID stability, deterministic exports, clean Anki profile import/reimport and TTS. Record real results and environment; mark tests not run explicitly.
