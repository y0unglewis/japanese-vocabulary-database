# Phase 2 coverage audit

9 December 2026. The audit reconciled **29,843 rows** across OpenJLPT, Open Anki JLPT and the Bebop Chrome packs. **18,827 rows** were in the active N3 → N4 → N5 → N2 scope, and **11,016 N1 rows** were retained for cross-level comparison. These figures incorporate the [independent review corrections](phase-2-remediation.md). The [source manifest](../../sources/manifest.json) records each version and digest.

## Vocabulary counts

The first three numerical columns count source rows. An addition is a normalized written-form and kana-reading pair absent from both baseline snapshots across N5–N1. Some addition candidates still have plausible alternate spellings or related JMdict entries in the baselines.

| Level | OpenJLPT | Open Anki JLPT | Bebop 0.1.39 | Absent at the same level | Absent across all baseline levels | Possible baseline variant or shared JMdict entry among additions |
|---|---:|---:|---:|---:|---:|---:|
| N3 | 1,659 | 2,140 | 2,667 | 1,378 | 1,014 | 100 |
| N4 | 630 | 668 | 1,031 | 477 | 294 | 30 |
| N5 | 674 | 718 | 978 | 330 | 233 | 31 |
| N2 | 1,778 | 1,906 | 3,978 | 2,798 | 1,980 | 113 |
| N1, comparison | 3,070 | 2,699 | 5,247 | — | — | — |

There are **3,520 distinct addition pairs** across the four active levels. One pair occurs at two Bebop levels. The same-level gap also includes existing baseline pairs assigned to another level. The two baseline sources share Waller/Tanos ancestry. Bebop reuses part of that history and adds JLPT-level classifications through its own methodology.

| Level | Baseline union keys | Combined union keys | Keys common to both baselines | Keys in at least two sources |
|---|---:|---:|---:|---:|
| N3 | 2,208 | 3,586 | 1,587 | 1,711 |
| N4 | 734 | 1,211 | 548 | 624 |
| N5 | 770 | 1,100 | 604 | 677 |
| N2 | 2,106 | 4,904 | 1,557 | 1,674 |

Rows retain their individual meaning glosses, source identifiers and level labels. The exact comparison key uses NFC written form and normalized kana reading. Separate review categories identify source-declared alternates, kana script variants and common JMdict IDs. Review groups might include distinct senses or readings, so staging keeps each record and flags the relationship.

## Validation and reconciliation

| Disposition | Rows |
|---|---:|
| OpenJLPT and Bebop staged | 13,395 |
| Open Anki JLPT usable for comparison | 5,374 |
| Open Anki JLPT unresolved reading | 58 |
| N1 cross-level comparison | 11,016 |

There are 5,706 exact duplicate candidate groups and 1,985 exact-key groups spanning multiple levels. The other relationship methods overlap these groups, so their counts should be read separately by method. `row-reconciliation` lists one disposition per loaded snapshot row. `missing-fields` locates missing readings, EN glosses, POS, JMdict links, Japanese examples and paired English translations. Every staged row is pending linguistic review.

The shared projection includes **13,395 source rows and 15,619 verified example pairs** across the active levels. Each Japanese and English sentence has its own original ID, link, attribution and license. Another 19,213 example pairs remain in the rights review queue. Sense assignment and Vietnamese enrichment are later work. The audited packages supplied variant spellings, dictionary IDs, part of speech, classification source and sometimes a previous level. Exact frequency and rank were unavailable in the vocabulary pack and list fields.

Licensed staging covers **9,174 of 9,759 distinct active pairs**. The remaining 585 pairs occur only in the comparison source across the active levels. JMdict provides candidate pointers for 471 of them. See [the independent review report](phase-2-remediation.md) for the per-level licensed counts and the separate reading review queue.

## Bebop snapshot reconciliation

| Level | Research v1.0, publisher-reported | Captured Chrome JSON | Matching web rows |
|---|---:|---:|---:|
| N3 | 2,657 | 2,667 | 2,667 |
| N4 | 1,033 | 1,031 | 1,031 |
| N5 | 969 | 978 | 978 |
| N2 | 3,971 | 3,978 | 3,978 |
| N1 | 5,251 | 5,247 | 5,247 |

The website omits the reading span for kana-only headwords. For this corroboration check, the site form supplies its kana signature. A comparison of form, reading and English gloss, including multiplicity and normalizing web quote typography and case, matched all 13,901 captured rows. The website corroborates the extension snapshot as one source family. See the [research publication](https://bebopjapanese.com/jlpt-word-list) for its distinct counting and coverage methodology.

## Exam evidence

The evidence report has zero imported word-level observations. The count of distinct words attested in past official exams or official sample documents remains **unknown** and is serialized as `null`. Bebop's published aggregates cover its stated sample corpus. The individual Chrome classifications cite the decision source and sometimes its decision method, while word-level token counts and canonical sample document IDs are unavailable. Official JLPT pages returned maintenance or unavailable responses when checked. The implemented tier checks keep sample, administered exam, community, textbook and corpus evidence typed and require corroborated document identity for P1.

## Reproduction and files

`python scripts/audit_sources.py` verifies both uploaded ZIPs. `python -m scripts.bebop_extension` verifies the CRX and its packs. `python -m scripts.collect_bebop --offline` audits the cached website pages. `python -m scripts.support_inputs` verifies the dictionary and example evidence files. The build compares both the captured website file hashes and the parsed word-list digests. It emits deterministic JSON and CSV, including licensed coverage, unstaged candidates and example-rights disposition. See [the reproduction guide](../../REPRODUCING.md) for verification and packaging commands.

The regression suite, end-to-end builds against the captured inputs, schema validation and determinism checks cover the staging data. Anki import, translation review and deck QA are scheduled for later phases. See [the licensing inventory](phase-2-source-inventory.md) and [machine-readable coverage](phase-2-summary.json).
