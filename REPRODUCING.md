# Reproduce the Phase 1–2 audit

Use the exact snapshots named and hashed in [the source manifest](sources/manifest.json). Keep the input files and local build outputs under the ignored `data/raw/` tree or another private working directory.

| Local path | Input |
|---|---|
| `data/raw/OpenJLPT-main.zip` and `data/raw/open-anki-jlpt-decks-main.zip` | The original supplied archives, including their embedded commit comments |
| `data/raw/bebop-official.crx` | Bebop Chrome 0.1.39, with the collection/five pack hashes in the manifest |
| `data/raw/bebop-web/` | The captured Bebop methodology, robots policy and five HTML word lists, with the file names in the manifest |
| `data/raw/support/` | JMdict 2026-12-09 and the five Tatoeba 2026-12-05 detailed, CC0 and link exports |

The upstream URLs for Bebop, JMdict and Tatoeba may advance to newer content. Use retained copies when that happens. Cache filling is available through `python -m scripts.bebop_extension --download`, `python -m scripts.collect_bebop` and `python -m scripts.support_inputs --download`. The coverage build checks the actual file and projection SHA-256 values against the pins. An updated copy requires an intentional manifest update and a new audit.

Run from the repository root with Python 3.11 or newer. The build and tests use the standard library. The optional schema validator uses `jsonschema`.

```sh
python scripts/audit_sources.py --raw-dir data/raw
python -m scripts.bebop_extension
python -m scripts.collect_bebop --offline
python -m scripts.support_inputs
python -m unittest discover -s tests -v

python -m scripts.build_coverage --out-dir data/raw/remediation-local
python -m scripts.build_coverage --shareable --out-dir data/raw/remediation-share-a
python -m scripts.build_coverage --shareable --out-dir data/raw/remediation-share-b

python -m pip install jsonschema==4.26.0
python -m scripts.validate_staging data/raw/remediation-local
python -m scripts.validate_staging data/raw/remediation-share-a
diff -qr data/raw/remediation-share-a data/raw/remediation-share-b
```

Use fresh output directories. `--raw-dir`, `--bebop-extension`, `--bebop-web-dir` and `--support-dir` let you reuse exact snapshots stored elsewhere. In Windows, compare the trees with equivalent file hashes if your shell lacks `diff`. Both projections retain every input disposition in the reconciliation report. The shareable output includes only approved vocabulary and independently verified sentence pairs.

```sh
python -m scripts.package_audit data/raw/JLPT_Phase_1-2_Remediation.zip --audit-dir data/raw/remediation-share-a
python -m scripts.package_audit data/raw/JLPT_Phase_1-2_Remediation-repeat.zip --audit-dir data/raw/remediation-share-b
python -m scripts.package_audit data/raw/JLPT_Phase_1-2_Remediation.zip --verify
```

Compare the printed ZIP SHA-256 values. The exporter fixes member paths, order, timestamps, permissions and compression settings. Byte-for-byte ZIP reproduction was checked with Python 3.12.16 and zlib 1.3.2. Reusing the same compressor version avoids format differences between environments. `FILE_MANIFEST.json` verifies every other file inside the ZIP. The external ZIP SHA-256 covers the manifest itself.
