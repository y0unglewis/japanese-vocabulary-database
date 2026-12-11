# Quality gates
1. All approved source rows accounted for, including exclusions and conflicts; report denominator and matched counts per level and source family.
2. Zero duplicate internal IDs and Anki GUIDs; candidate duplicate groups resolved or explicitly blocked; do not collapse homophones/senses.
3. Release rows have verified reading, EN and VI meanings, POS, appropriate verb metadata and at least one sense-aligned JP example with EN/VI translation and provenance.
4. Every released sense linguistically reviewed; automated checks cannot certify semantic accuracy. Keep reviewer, method, date, corrections and unresolved queue; never label AI-only drafts human-reviewed.
5. Every shipped row has source traceability and eligible license; no unapproved source material in release.
6. Test TTS on target platform, schema, UTF-8 round-trip, deterministic build, APKG clean import and reimport preserving scheduling. Report actual counts, test logs and failure cases.
7. No claim of official JLPT completeness; coverage is defined against approved snapshots.

Release gates are targets, not current achievements.

8. Exam-priority labels must be traceable to actual evidence; unknown counts must not be converted to zero. Distinct exam documents and token counts are separate; a community recollection is never official. Ranking must not suppress any admitted vocabulary or alter existing review scheduling. Verify new-card order and tier totals before release.

Phase 2 applies the archived row totals, provenance, candidate and evidence checks. A flagged review row has a structural concern or a candidate relationship to inspect. All staging rows still await linguistic review, including rows with zero automated flags.

The licensed projection requires an approved source disposition for every included vocabulary row and two independently verified sentence records for each included example. Raw source values and unresolved or held records remain traceable through local staging and text-free review reports. Publication eligibility and example verification are separate from canonical lexical and sense review.

Phase 3 checks one disposition per staged N3 row, recovery pair, flagged annotation and rights-verified example. Retained examples pass a heuristic sense-alignment screen and await human review. The prototype is AI-reviewed and has disposable Anki backend import and scheduling checks. The production release gate still requires human review and desktop TTS playback checks.

Phase 4 beta requires licensed N3 evidence for the selected form, supported POS and valency, an AI semantic pass tied to the authored content, aligned JP/EN/VI fields and distinct prompted fronts. Held claims and recovered forms stay visible in the queue. Owner approval of prototype import and study experience allows this private beta. Phase 6 still owns human review and Desktop TTS playback.

A reviewed dictionary classification may supplement or correct verb valency for one exact pinned sense and source row. For a lexicalized potential taught as an evaluative predicate, the valency field may stay null with an independent grammatical reference, a rights-verified JP/EN construction and a learner-facing usage note. Verb group remains mandatory. The rule does not fill in unknown labels across the vocabulary set. [Beta.4 grammar decisions](reports/coverage/phase-4-n3-beta4.md)
