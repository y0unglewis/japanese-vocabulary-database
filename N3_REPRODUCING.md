# Reproduce the Phase 3 N3 handoff

Run from the repository root on Python 3.11 or newer. Place the pinned inputs in the ignored `data/raw/` tree or pass their paths explicitly.

| Local path | Verified input | SHA-256 |
|---|---|---|
| `data/raw/JLPT_Phase_1-2_Remediation.zip` | Phase 1–2 licensed handoff | `7828021d89cb9106d55a743f2cec945b77002ae6398e1cb4a83fc2d8e6a89ad1` |
| `data/raw/JLPT_Phase_3_N3_v0.1.0.zip` | Owner-supplied review checkpoint with previous registry and prototype | `6d823ded76958bbe5b695ecfd1462b5598012859eef4b0552b7a55ee74801216` |
| `data/raw/open-anki-jlpt-decks-main.zip` | Original comparison-only archive. The source manifest records its commit and five level files. | `7ea55d1a3ef603035a81721a1e5b0e08e3c4e77bd3cfd080a3216b0417a9655a` |
| `data/raw/support/JMdict_e.gz` | JMdict English snapshot 2026-12-09. Both Phase 3 handoffs preserve the exact file as `replay/JMdict_e.gz`. | `ac05e84acc04950a0ec45a737f7a0bc0312b35f3fb565beaa9279f0b62cf4c3a` |
| `data/raw/support/large_ja.msgpack.gz` | Japanese large list from the pinned wordfreq 3.1.1 wheel. Both handoffs preserve it as `replay/large_ja.msgpack.gz`. | `e6ab743b939c1802fc03791f1d58dee2861e822ceecdcdee3f0e05b863ef26d8` |

The Phase 2 Remediation ZIP includes the audited Bebop Chrome 0.1.39 vocabulary projection. The original verified CRX can be checked separately with `python -m scripts.bebop_extension --package data/raw/bebop-official.crx`. For the raw audit and Tatoeba licensing replay, use the Phase 2 guide. [Phase 2 reproduction](REPRODUCING.md)

The JMdict upstream URL may advance, so use the preserved support file. If fetching the approved wordfreq member separately, use `python -m pip download --no-deps wordfreq==3.1.1 -d data/raw/support`, verify the wheel hash `4b1c6ecffc6198be3396d5cf871c4423ca71c907c231348d352dd54d62b97473`, then extract `wordfreq/data/large_ja.msgpack.gz` and verify the member hash above. The Phase 3 build uses the local copies. [Snapshot pins](sources/phase3-n3.json)

## Build and compare

```sh
python -m pip install msgpack==1.2.4 jsonschema==4.26.0
python -m unittest discover -s tests -v

PYTHONHASHSEED=123 python -m scripts.build_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip \
  --previous-handoff data/raw/JLPT_Phase_3_N3_v0.1.0.zip \
  --out-dir data/raw/phase-3-n3-a

python -m scripts.validate_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip \
  --previous-handoff data/raw/JLPT_Phase_3_N3_v0.1.0.zip data/raw/phase-3-n3-a

PYTHONHASHSEED=321 python -m scripts.build_n3 \
  --input data/raw/JLPT_Phase_1-2_Remediation.zip \
  --previous-handoff data/raw/JLPT_Phase_3_N3_v0.1.0.zip \
  --previous-identity data/raw/phase-3-n3-a/canonical/identity-registry-v0.1.0.json \
  --out-dir data/raw/phase-3-n3-b

diff -qr data/raw/phase-3-n3-a data/raw/phase-3-n3-b
```

Use fresh output directories. `--comparison-dir`, `--jmdict` and `--wordfreq` let you reuse retained files in another directory. The versioned handoff requires the verified snapshots and the previous handoff. Invalid checksums stop the build.

## Persistent lexical and Anki identities

Use the same registry and namespace across N3, N4, N5 and N2. Dictionary entry anchors use JMdict sequence numbers. An initial sense anchor also records the pinned edition and ordinal. Provisional source rows keep their own source anchors. UUIDv5 allocates new identities once. The registry stores entry IDs, sense IDs, GUIDs and source bindings. Glosses, examples, priority, and display forms are content. Inspect `reports/identity-transitions.json` for changes and exact prototype mappings. In v0.1.1, the two included registry copies are byte-identical.

For a confirmed equivalent sense in another dictionary edition, record the reviewed evidence and a direct `sense_aliases` or `entry_aliases` mapping from the new anchor to its registered anchor. Keep the original IDs and GUID. Chained aliases, collisions and implicit rebindings fail validation.

For a reviewed split or provisional-to-dictionary merge, apply a JSON array of decisions to the prior registry with `--migration-plan`. Each decision has `id`, `kind` (`merge` or `split`), `from_sense`, `to_entry`, `to_sense`, `sources` (explicit `source_record_id` values), `reviewer` and `evidence`. The build checks the exact source bindings and reconciles them with revised lexical evidence. A merge requires every binding from the active provisional sense and an existing dictionary target. The archive retains the retired ID and GUID, and the target keeps its own schedule. Any retired note in an existing collection keeps its separate history until the owner approves a decision. A split moves a proper subset of the old bindings into a fresh sense with a new GUID and preserves the original GUID on the original sense. The data migration operates on a registry only.

## Prototype and ZIP

```sh
python -m pip install anki==25.9.2
python -m scripts.n3_anki data/raw/phase-3-n3-a/prototype/Ocean_Ember_N3_Prototype.tsv \
  data/raw/Ocean_Ember_N3_v0.1.1.apkg
python -m scripts.qa_n3_anki data/raw/phase-3-n3-a/prototype/Ocean_Ember_N3_Prototype.tsv \
  --previous-handoff data/raw/JLPT_Phase_3_N3_v0.1.0.zip --apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg

python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip --build-dir data/raw/phase-3-n3-a
python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.1-replay.zip --build-dir data/raw/phase-3-n3-b
python -m scripts.package_n3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip --verify
cmp data/raw/JLPT_Phase_3_N3_v0.1.1.zip data/raw/JLPT_Phase_3_N3_v0.1.1-replay.zip
```

Anki backend QA uses disposable collections. The APKG is the generated fresh-profile import and is delivered separately from the deterministic ZIP. The bytewise replay compares staging, TSV and ZIP. The writer fixes ZIP order, paths, timestamps and permissions. The verifier checks CRC and the hashes and sizes in `FILE_MANIFEST.json`. The outer SHA-256 covers the manifest itself. The recorded replay used Python 3.12.16 and zlib 1.3.2.

Keep the raw comparison source and Phase 2 input in private storage. The corrected ZIP contains the licensed projection, prototype, both registry copies and the two permitted replay support files. [Attribution and licenses](NOTICE.md)
