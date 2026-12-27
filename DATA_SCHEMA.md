# Data model v0 (proposal)
Canonical lexical entry has stable entry_id, expression, reading, variants, level, source_refs, senses and status. JSON Schema: schemas/entry.schema.json.

Senses have a stable sense_id, POS, English and Vietnamese meanings, optional verb_group and transitivity, and aligned examples (ja/en/vi plus provenance). Each sense's example must illustrate that specific meaning; not simply contain the same spelling. Keep unresolved fields nullable in staging only; reviewed exports must pass stricter validation.

Retain original source level and original row IDs in source_refs; source levels may disagree. Store source membership per entry or sense as appropriate. Do not conflate reading variants with homophones.

Anki export will flatten selected senses into cards/notes with stable GUID mapping stored separately. Default front: Japanese expression. Back: reading, EN/VI meaning, POS, verb information when applicable and JP/EN/VI example. Kana and listening variants optional. TTS playback via native Anki template, not packaged MP3.

## Phase 2 staging

[The staging row schema](schemas/staging-row.schema.json) defines the output of `python -m scripts.build_coverage`. The source ID and original ID produce `source_record_id`, which follows the upstream identity through reordering and spelling edits. `row_id` identifies the exact occurrence in the pinned snapshot, including repeated upstream IDs. Provenance records the version, archive digest, source path and 1-based logical data-row number. Local staging also retains the raw row.

The comparison key uses NFC, halfwidth kana folding and whitespace normalization. Only its reading component is folded from ordinary katakana to hiragana. Display forms, readings and source-provided alternatives remain available. Exact pairs, known alternate spellings, kana script variants and common JMdict entry IDs produce review groups. Each group preserves all member rows and any conflicting levels. Bebop classifications retain the original method and previous-level references where provided.

`reading_validation` distinguishes structurally valid kana or single-boundary affix notation, abnormal text and unverified annotations or gaps. The reading key preserves recognized prefix and suffix placeholders. Unresolved readings remain in local staging with the original value and reason. The same disposition drives reconciliation and licensed export.

`entry_id` and `anki_guid` are reserved until reviewed lexical identities have been assigned. `vi_glosses`, verb group, transitivity, frequency, textbook membership and example sense IDs remain nullable in staging. Imported example pairs retain their source and current review status. A later reviewed sense record must link each retained example to one meaning. Kana recognition, kanji recognition and listening cards can then share the same stable identity.

Every distributed example includes a Tatoeba snapshot version and separate Japanese and English sentence IDs, URLs, contributors and licenses. Local example rows with uncertain rights retain a review reason and source position. The shareable vocabulary reports total and held examples per row, including words whose examples all need review.

Exam evidence uses [the exam priority policy](EXAM_PRIORITY.md). The schema keeps document identities, explicit token and document counts, matching status, source and scope alongside a nullable priority. Future frequency values must carry their units and corpus scope.

## Phase 3 canonical N3 staging

Each canonical entry owns one or more senses. A sense has stable IDs, a list of written and reading pairs with admission status, dictionary form and reading evidence, POS and verb metadata, license-aware source claims, level estimates, nullable corpus frequency, and example candidates. A JMdict English sense pointer couples an entry sequence and ordinal to the pinned edition. N3 membership is only a licensed source estimate. Recovered forms can share a dictionary sense with a licensed form while their own N3 status remains pending.

The persistent registry maps entry anchors, sense anchors and source IDs and stores an immutable Anki GUID per sense. Entry or sense aliasing requires a direct existing target. ID collisions and implicit rebinding fail validation. Source glosses and historical estimates remain visible alongside corrections. Vietnamese glosses remain nullable in canonical staging. The 50-note prototype owns its AI-reviewed, original example triples. [Canonical N3 schema](schemas/n3-canonical.schema.json) · [Registry replay and migration](N3_REPRODUCING.md)

Phase 3 v0.1.1 retains each original English field with its position and ordered gloss fragments. Each fragment has a matched, conflicting or unassigned status and dictionary pointers where applicable. Partial rows keep a provisional sense link. Unresolved source claims have independent identities. Recovery requires independent N3 evidence to enter licensed N3 coverage.

Phase 4 adds an `enrichment` overlay to the existing senses. Exportable senses carry the selected form and reading, scoped EN/VI glosses, POS and verb metadata, one reviewed JP/EN/VI example, exact source proof and a content-bound semantic review. Other senses carry a held or queued disposition and reason. The inherited source field and fragment accounting remain available. Queue entries and batch checksums reuse the verified registry IDs. [Enrichment schema](schemas/n3-enriched.schema.json)

The global registry records alias anchors, audited source moves and retired senses. The handoff includes the original registry, the active registry and an identity transition report. Prototype notes keep their GUIDs, per-note AI review and dictionary sense pointers. `ContextCue` disambiguates sense-specific fronts and `KanaEligible` gates new Kana cards. Learner opt-in and legacy fields stay local to Anki. [Identity replay and migrations](N3_REPRODUCING.md)

Beta.4 may attach an independently sourced grammar ruling to an eligible verb or a reviewed lexical binding to a licensed source-only sense. The binding preserves the source claim and existing entry, sense and GUID. A `resolved_to_existing` overlay records the reviewed source and target identities, exact form relationship and target export status. Both IDs remain in the registry. The source association produces no card. Supported other-level candidates remain pending in the N3 overlay. The handoff records their licensed rows and exact same-sense evidence separately. [Evidence methods and scope](reports/coverage/phase-4-n3-beta4.md)
