# Reproduce Phase 4 N3 Beta.4

Use the code in Draft PR #4. Keep the Phase 2 Remediation ZIP, Phase 3 v0.1.1 ZIP, prototype APKG and TSV, Beta.3 ZIP and APKG, and the Beta.1 and Beta.2 APKGs locally. The builder verifies the pinned archives and members, checks both accepted Beta.3 projections and uses the exact Phase 3 dictionary and frequency replay members. The adjudication compares licensed rows in the pinned Phase 2 handoff. Public grammar and variant citations are recorded with the individual reviews. [Phase 4 input pins](sources/phase4-n3.json) · [Phase 3 inputs](N3_REPRODUCING.md)

## Build and resume

```sh
python -m pip install jsonschema==4.26.0 anki==25.9.2
python -m unittest discover -s tests -v

PYTHONHASHSEED=123 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip --out-dir data/raw/n3-beta-a

PYTHONHASHSEED=321 python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip \
  --resume-from data/raw/n3-beta-a/reports/checkpoint.json --out-dir data/raw/n3-beta-b

diff -qr data/raw/n3-beta-a data/raw/n3-beta-b
```

Beta.4 leaves zero rows in the original bilingual queue. Continue with batch-30 from `reports/checkpoint.json` and `reports/held-evidence-backlog.jsonl`. Use `held_adjudication.next_individual_sense_id` for the next outstanding individual review. The current evidence and outcomes for all 2,644 Beta.3 held records are in `reports/held-adjudication.jsonl`. Cases deferred for missing evidence include a reopen condition. Retain completed batch files and record separate semantic review and evidence assessments for additions.

```sh
unzip -p data/raw/JLPT_Phase_4_N3_v0.2.0-beta.4.zip reports/checkpoint.json > data/raw/beta4-checkpoint.json
python -m scripts.build_n3_beta \
  --phase2 data/raw/JLPT_Phase_1-2_Remediation.zip \
  --phase3 data/raw/JLPT_Phase_3_N3_v0.1.1.zip \
  --prototype-tsv data/raw/Ocean_Ember_N3_v0.1.1.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --previous-beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.3.zip \
  --resume-from data/raw/beta4-checkpoint.json --out-dir data/raw/n3-batch-30
```

The builder rejects claimed changes to earlier batch files, unsupported source proof, ambiguous fronts and unverified identity associations. It validates the schemas and reconciles the active queue against the predecessor and current decisions. Keep the original source body and bind reviews by digest. An editorial reopening can include a separate grammar ruling. Use `partial_claim_recheck` for provisional fragments and `lexical_recheck` for an explicitly reviewed binding or association. Each build requires an unused output directory.

## Backend verification and packaging

```sh
python -m scripts.qa_n3_beta data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta.tsv \
  data/raw/Ocean_Ember_N3_Beta.4.apkg --tagged-tsv data/raw/n3-beta-a/anki/Ocean_Ember_N3_Beta_Fresh.tsv \
  --prototype-apkg data/raw/Ocean_Ember_N3_v0.1.1.apkg \
  --beta1-apkg data/raw/Ocean_Ember_N3_Beta.apkg \
  --beta2-apkg data/raw/Ocean_Ember_N3_Beta.2.apkg \
  --previous-apkg data/raw/Ocean_Ember_N3_Beta.3.apkg \
  --summary data/raw/n3-beta-a/summary.json --create-apkg

python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.4.zip --build-dir data/raw/n3-beta-a
python -m scripts.package_n3_beta data/raw/n3-beta-replay.zip --build-dir data/raw/n3-beta-b
python -m scripts.package_n3_beta data/raw/JLPT_Phase_4_N3_v0.2.0-beta.4.zip --verify
cmp data/raw/JLPT_Phase_4_N3_v0.2.0-beta.4.zip data/raw/n3-beta-replay.zip
```

The build produces a deterministic dataset, TSV files and ZIP. Anki creates timestamps and collection metadata at APKG export time. Backend QA confirms equivalent note fields, templates and default cards, and separately checks APKG tags. The untagged TSV is the tested update path from v0.1.1, Beta.1, Beta.2 and Beta.3. The sibling SHA-256 list covers the ZIP, APKG, update TSV and standalone manifest. [Import and backup](N3_BETA_IMPORT.md)
