# Reproduce the Phase 4 N3 beta

Use the owner-merged develop checkpoint `4119b2678ce541e9fa117736811c405781f15aa8` plus the Phase 4 code. Keep the Phase 2 Remediation ZIP, the Phase 3 v0.1.1 ZIP and its standalone APKG and TSV locally. The builder checks their pinned hashes and ZIP/CRC evidence. The exact dictionary and frequency input hashes are cross-checked against the replay members of the v0.1.1 ZIP. [Phase 4 input pins](sources/phase4-n3.json) · [Phase 3 inputs](N3_REPRODUCING.md)

## Build and resume

```sh
python -m pip install jsonschema==4.26.0 anki==25.9.2
python -m unittest discover -s tests -v

PYTHONHASHSEED=123 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg --out-dir data/raw/n3-beta-a

PYTHONHASHSEED=321 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --resume-from data/raw/n3-beta-a/reports/checkpoint.json --out-dir data/raw/n3-beta-b

diff -qr data/raw/n3-beta-a data/raw/n3-beta-b
```

For batch-03, read the P3 queue sorted by corpus rank in `reports/sense-queue.jsonl`. Keep linked collision cases in view. Add new sense IDs in the batch TSV, a second-pass review ledger with verified content digests and a held log where applicable. Append the batch to `enrichment/n3/batches.json` and use `--resume-from` with the checkpoint of the last completed run. The builder rejects overlap, changed prior batch hashes, unsupported source proof and ambiguous fronts. It checks all `vi_glosses` and enrichment overlays before exporting. New builds write into unused output directories.

## Backend verification and packaging

```sh
python -m scripts.qa_n3_beta data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta.tsv \
  data/raw/Ocean_Ember_N3_Beta.apkg --tagged-tsv data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta_Fresh.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --summary data/raw/n3-beta-a/summary.json --create-apkg

python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.1.zip --build-dir data/raw/n3-beta-a
python -m scripts.package_n3_beta data/raw/n3-beta-replay.zip --build-dir data/raw/n3-beta-b
python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.1.zip --verify
cmp data/raw/JLPT_Phase_4_N3_v0.2.0-beta.1.zip data/raw/n3-beta-replay.zip
```

The build produces a deterministic dataset, TSV files and ZIP. Anki creates APKG metadata at export time. The separate APKG is checked for equivalent note fields, templates and default cards, as well as the tagged export's labels. Update the v0.1.1 prototype using the untagged TSV to preserve local Anki state. [Import and backup](N3_BETA_IMPORT.md)
