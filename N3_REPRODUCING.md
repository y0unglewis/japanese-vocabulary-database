# Reproduce the Phase 3 N3 handoff

Run from the repository root on Python 3.11 or newer. The build uses local copies of the pinned inputs. Place them in the ignored `data/raw/` tree or pass their paths explicitly.

| Local path | Verified input | SHA-256 |
|---|---|---|
| `data/raw/JLPT_Phase_1-2_Remediation.zip` | Phase 1–2 licensed handoff. Any filename with these exact bytes can be passed to the build. | `7828021d89cb9106d55a743f2cec945b77002ae6398e1cb4a83fc2d8e6a89ad1` |
| `data/raw/open-anki-jlpt-decks-main.zip` | Original comparison-only archive. The input manifest records the embedded commit and five level files. Use the original supplied file. | `7ea55d1a3ef603035a81721a1e5b0e08e3c4e77bd3cfd080a3216b0417a9655a` |
| `data/raw/support/JMdict_e.gz` | JMdict English snapshot 2026-12-09. Exact bytes are in `replay/JMdict_e.gz` in the Phase 3 handoff. | `ac05e84acc04950a0ec45a737f7a0bc0312b35f3fb565beaa9279f0b62cf4c3a` |
| `data/raw/support/large_ja.msgpack.gz` | Japanese large list from the pinned wordfreq 3.1.1 wheel. Exact bytes are in `replay/large_ja.msgpack.gz` in the Phase 3 handoff. | `e6ab743b939c1802fc03791f1d58dee2861e822ceecdcdee3f0e05b863ef26d8` |

The Remediation ZIP includes the source manifest and audited Bebop Chrome 0.1.39 vocabulary projection. Use the original verified CRX for a separate underlying pack check with `python -m scripts.bebop_extension --package data/raw/bebop-official.crx`. The Phase 3 build needs the projection already in the input ZIP. The [Phase 2 replay guide](REPRODUCING.md) covers the exact raw archives and Tatoeba licensing replay.

Use the preserved JMdict file because its upstream URL can advance. To retrieve the exact wordfreq member independently, download the pinned wheel with `python -m pip download --no-deps wordfreq==3.1.1 -d data/raw/support`. Verify its SHA-256 is `4b1c6ecffc6198be3396d5cf871c4423ca71c907c231348d352dd54d62b97473`, then extract `wordfreq/data/large_ja.msgpack.gz` and verify the member digest above. [Phase 3 pin manifest](sources/phase3-n3.json)

## Build, validate and compare

```sh
python -m pip install msgpack==1.2.4 jsonschema==4.26.0
python -m unittest discover -s tests -v

PYTHONHASHSEED=123 python -m scripts.build_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip --out-dir data/raw/phase-3-n3-a

python -m scripts.validate_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip data/raw/phase-3-n3-a

PYTHONHASHSEED=321 python -m scripts.build_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip --out-dir data/raw/phase-3-n3-b \
  --previous-identity data/raw/phase-3-n3-a/canonical/identity-registry.json

diff -qr data/raw/phase-3-n3-a data/raw/phase-3-n3-b
```

Choose fresh output directories. Use `--comparison-dir`, `--jmdict` and `--wordfreq` to point to retained files in another directory. Missing comparison, dictionary or frequency files produce explicit unavailable evidence in a draft build. Use all three verified snapshots for the versioned handoff. Invalid checksums stop the build.

## Persistent lexical and Anki identities

Keep `canonical/identity-registry.json` from the previous handoff. An entry anchor comes from a pinned JMdict sequence or a traceable source record. For a new dictionary sense, the pinned edition and ordinal establish the first anchor. A source-only sense is provisional and keeps the original source-record anchor. UUIDv5 derives new entry and sense IDs from a fixed namespace. The registry stores each sense's Anki GUID and the bindings of contributing source IDs. Glosses, examples, priority and source order are content.

Pass the previous registry on every subsequent build. For a confirmed equivalent entry or sense in a later snapshot, add an `entry_aliases` or `sense_aliases` mapping from the new anchor directly to the registered anchor. Review the old and new forms, restrictions and gloss evidence. Preserve the original row, ID and GUID in the registry. Record the reviewer, snapshot hashes, reason and aliases alongside the source corrections. A collision, chained alias or implicit source reassignment stops the build. Splits and merges require a reviewed mapping of which existing sense keeps its identity. Keep retired IDs and review histories available for explicit migration. New distinct senses receive new IDs.

## Anki QA and ZIP

```sh
python -m pip install anki==25.09.2
python -m scripts.qa_n3_anki data/raw/phase-3-n3-a/prototype/Ocean_Ember_N3_Prototype.tsv

python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.0.zip --build-dir data/raw/phase-3-n3-a
python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.0-replay.zip --build-dir data/raw/phase-3-n3-b
python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.0.zip --verify
cmp data/raw/JLPT_Phase_3_N3_v0.1.0.zip data/raw/JLPT_Phase_3_N3_v0.1.0-replay.zip
```

The backend uses a disposable collection. The ZIP validator checks CRC and compares the SHA-256 and size of every member to `FILE_MANIFEST.json`. The externally printed SHA-256 covers the manifest too. The writer fixes order, paths, timestamps and permissions. Python 3.12.16 and zlib 1.3.2 were used for the recorded bytewise replay. On Windows, use a file hash comparison for the output directory and ZIP if the shell lacks `diff` or `cmp`.

The handoff contains the canonical licensed-source projections, review reports, prototype and the two redistribution-eligible replay inputs. Keep the Phase 2 comparator archive in the private source directory. [Attribution and licenses](NOTICE.md)
