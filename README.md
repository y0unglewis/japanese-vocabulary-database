# Japanese Vocabulary Database

A reproducible Japanese vocabulary research and learning-data project for JLPT learners, with English and Vietnamese glosses, sense-aligned examples, source provenance and Anki tooling.

The target scope is N5–N1. The active development order is **N3 → N4 → N5 → N2**; N1 is comparison-only for now. This is an unofficial resource, not an official JLPT syllabus or a complete production-ready dictionary.

## Current status

| Milestone | Status |
|---|---|
| Phase 0–2: source audit, licensing, schema and coverage | Complete for pinned snapshots |
| Phase 3: N3 canonical staging and v0.1.1 prototype | Merged; 50 AI-reviewed prototype notes |
| Phase 4: N3 Beta.4 and study units | In progress in [draft PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4) |
| Phase 5–7: production exports, QA and releases | Pending; no published GitHub release |

### Audited inventory (not a count of unique vocabulary)

| Measure | Count |
|---|---:|
| Source rows reconciled across N5–N1 | 29,843 |
| Active N3/N4/N5/N2 source rows | 18,827 |
| N1 comparison rows | 11,016 |
| Approved-source staging rows across active levels | 13,395 |
| Rights-verified JP/EN example pairs across active levels | 15,619 |
| N3 canonical entries / senses (including held candidates) | 3,982 / 4,679 |
| N3 senses with licensed source evidence | 3,619 |
| AI-reviewed N3 prototype notes (v0.1.1) | 50 |

See the [coverage audit](reports/coverage/phase-2-coverage.md), [N3 summary](reports/coverage/phase-3-n3-summary.json) and [independent review](reports/coverage/phase-3-n3-remediation.md). Source rows, unique written-form/reading pairs, lexical entries, senses and Anki notes are different units. Verified example rights do not imply human linguistic review.

### What's next: Ocean & Ember N3

The unmerged [Phase 4 draft](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4) reports a Beta.4 study edition of **2,324 AI-reviewed notes** (2,299 entries), arranged into 42 units: 18 Irodori lesson-aligned units (230 notes) and 24 original self-study units (2,094 notes). It preserves prior Anki identities and supports a full deck, per-unit deck exports and GUID-based updates.

Phase 4 remains open for 2,120 evidence reviews, owner acceptance of study staging before N4, and later human linguistic QA and Japanese TTS playback on Anki Desktop. The beta is not part of the merged baseline and is not a public production deck.

## What's in this repository?

| Path | Purpose |
|---|---|
| [sources/](sources/) | Source versions, SHA-256 pins, admission policy and correction records |
| [schemas/](schemas/) | JSON schemas for lexical data and staging |
| [scripts/](scripts/) | Source audit, normalization, coverage, identity, validation and Anki build tools |
| [reports/coverage/](reports/coverage/) | Coverage, provenance and review reports |
| [prototypes/n3/](prototypes/n3/) | 50-note AI-reviewed seed and sense-review TSVs |
| [prototypes/grammar/](prototypes/grammar/) | Isolated JLPT N5/N4 grammar foundation v0.1.0 (50-lesson inventory, L01–L05 pilot, QA fixture, templates, builder) |
| [templates/anki/](templates/anki/) | Ocean & Ember recognition, optional Kana/listening and native Anki TTS templates |
| [tests/](tests/) | Unit, fixture and integration checks |
| [data/raw/](data/raw/) · [exports/](exports/) | Local input and generated-output instructions |

The repository does not contain the full 29,843-row dataset, raw archives, or generated APKG/ZIP handoffs. The separate N5 study snapshot includes owner-authorized generated audio-only archives. These are built separately from pinned inputs; do not commit private Anki collections, unapproved sources or textbook files.

## Getting started

Use Python 3.11 or newer. Clone the repository and run the dependency-free unit and fixture suite:

```sh
git clone https://github.com/y0unglewis/japanese-vocabulary-database.git
cd japanese-vocabulary-database
python -m unittest discover -s tests -v
```

To reproduce Phase 2 or Phase 3, obtain the exact retained source snapshots named in the manifests and place them under the ignored `data/raw/` tree. Follow the [Phase 1–2 reproduction guide](REPRODUCING.md) and [Phase 3 N3 reproduction guide](N3_REPRODUCING.md) for checksum, schema, deterministic build and packaging commands. Live upstream downloads may have changed; a matching hash is required for an exact replay.

For the prototype Anki model and safe GUID-keyed update workflow, see the [N3 import guide](prototypes/n3/IMPORT.md). Use a backup or disposable profile for testing. Fresh-profile APKGs and update TSVs serve different purposes. Audio uses the local Japanese TTS voice; actual playback acceptance is still pending.

## Project documentation

- [Roadmap](ROADMAP.md) · [Task backlog](TASKS.md) · [Changelog](CHANGELOG.md) · [Work log](WORK_LOG.md)
- [Data sources](DATA_SOURCES.md) · [Data schema](DATA_SCHEMA.md) · [Quality gates](DATA_QUALITY.md) · [Exam-first priority](EXAM_PRIORITY.md)
- [Testing](TESTING.md) · [Contributing](CONTRIBUTING.md) · [Agent rules](AGENTS.md)

The project retains wordfreq corpus-based priority estimates where supported. Official word-level JLPT exam and sample occurrence counts remain unknown.

## Attribution and licensing

See [NOTICE.md](NOTICE.md) and the [source inventory](reports/coverage/phase-2-source-inventory.md). Upstream terms apply to the relevant data and derived material. Code licensing is pending owner approval; a publicly visible GitHub repository does not by itself grant an open-source license. No blanket license is asserted for third-party material.

## Separate N5 English study checkpoint

An owner-directed N5 English-only study edition is tracked separately in [prototypes/n5-english/](prototypes/n5-english/). v0.6.0 contains 718 recognition cards, 718 JP/EN examples and 1,436 embedded clips (718 vocabulary + 718 sentences). The owner accepted the tablet study experience; the full APKG and source checkpoint remain private. The public progress snapshot includes all generated clips and validation records, not a canonical-data admission or public production deck. Human linguistic/listening QA, Desktop/iOS playback and publication-rights review remain open. The N3 canonical roadmap is unchanged.

## Ocean & Ember JLPT N5/N4 Grammar Foundation (v0.1.0)

An independent grammar workstream lives in [prototypes/grammar/](prototypes/grammar/), isolated from vocabulary note types, GUIDs, deck IDs, and PRs. v0.1.0 establishes the canonical UTF-8 schema, normalized 50-lesson Minna no Nihongo inventory (227 entries: 118 N5 L01–L25, 109 N4 L26–L50 — curriculum grouping, not an official JLPT list), Ocean & Ember grammar templates/CSS, deterministic TSV/APKG pipeline, a 27-note Minna L01–L05 pilot, and a separate 6-note later-level QA fixture. Generated APKGs and private references remain outside git. Human linguistic QA, live Anki backend testing, and real-device acceptance remain pending at the v0.1.0 owner acceptance gate.
