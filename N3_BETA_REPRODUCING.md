# Reproduce Phase 4 N3 Beta.3

Use the code in Draft PR #4. Keep the Phase 2 Remediation ZIP, the Phase 3 v0.1.1 ZIP, the prototype APKG and TSV, the Beta.2 ZIP and APKG, and the Beta.1 APKG locally. The builder verifies the pinned archives and members and checks the Beta.2 TSV against the cumulative export. It cross-checks the dictionary and frequency hashes against the replay members of v0.1.1. [Phase 4 input pins](sources/phase4-n3.json) · [Phase 3 inputs](N3_REPRODUCING.md)

## Build and resume

```sh
python -m pip install jsonschema==4.26.0 anki==25.9.2
python -m unittest discover -s tests -v

PYTHONHASHSEED=123 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.2.zip --out-dir data/raw/n3-beta-a

PYTHONHASHSEED=321 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.2.zip \
  --resume-from data/raw/n3-beta-a/reports/checkpoint.json --out-dir data/raw/n3-beta-b

diff -qr data/raw/n3-beta-a data/raw/n3-beta-b
```

Beta.3 leaves zero rows in the bilingual queue. Continue with batch-20 from `reports/checkpoint.json` and `reports/held-evidence-audit.jsonl`. Use the exact dictionary restrictions, level references and stable sense IDs in the audit. Record a separate semantic pass and digest for each new card, and retain all existing batch files and decisions. For an editorial reopening, use the `editorial_recheck` scope. For a provisional source claim, use `partial_claim_recheck` and record the actual source digest and every fragment equivalence in the batch's claims file.

```sh
unzip -p data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip reports/checkpoint.json > data/raw/beta3-checkpoint.json
python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.2.zip \
  --resume-from data/raw/beta3-checkpoint.json --out-dir data/raw/n3-batch-20
```

The builder rejects overlap, changed prior batch digests, unsupported source proof and ambiguous fronts. It validates the original and enriched schema projections and reconciles the held audit against the active queue. Each build requires an unused output directory.

## Backend verification and packaging

```sh
python -m scripts.qa_n3_beta data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta.tsv \
  data/raw/Ocean_Ember_N3_Beta.3.apkg --tagged-tsv data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta_Fresh.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --beta1-apkg data/raw/Ocean_Ember_N3_Beta.apkg \
  --previous-apkg data/raw/Ocean_Ember_N3_Beta.2.apkg \
  --summary data/raw/n3-beta-a/summary.json --create-apkg

python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip --build-dir data/raw/n3-beta-a
python -m scripts.package_n3_beta data/raw/n3-beta-replay.zip --build-dir data/raw/n3-beta-b
python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip --verify
cmp data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip data/raw/n3-beta-replay.zip
```

The build produces a deterministic dataset, TSV files and ZIP. Anki creates timestamps and collection metadata at APKG export time. Backend QA confirms equivalent note fields, templates and default cards, and separately checks APKG tags. The untagged TSV is the tested update path from v0.1.1, Beta.1 and Beta.2. The sibling SHA-256 list covers the ZIP, APKG, update TSV and standalone manifest. [Import and backup](N3_BETA_IMPORT.md)
