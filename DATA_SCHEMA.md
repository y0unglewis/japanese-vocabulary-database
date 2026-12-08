# Data model v0 (proposal)
Canonical lexical entry has stable entry_id, expression, reading, variants, level, source_refs, senses and status. JSON Schema: schemas/entry.schema.json.

Senses have a stable sense_id, POS, English and Vietnamese meanings, optional verb_group and transitivity, and aligned examples (ja/en/vi plus provenance). Each sense's example must illustrate that specific meaning; not simply contain the same spelling. Keep unresolved fields nullable in staging only; reviewed exports must pass stricter validation.

Retain original source level and original row IDs in source_refs; source levels may disagree. Store source membership per entry or sense as appropriate. Do not conflate reading variants with homophones.

Anki export will flatten selected senses into cards/notes with stable GUID mapping stored separately. Default front: Japanese expression. Back: reading, EN/VI meaning, POS, verb information when applicable and JP/EN/VI example. Kana and listening variants optional. TTS playback via native Anki template, not packaged MP3.

Exam priority extension (proposal): see EXAM_PRIORITY.md for separate evidence records, attestation tiers and missing-data semantics. Priority is not part of the stable lexical ID. Do not infer per-document counts from aggregate token counts. Schema implementation pending.
