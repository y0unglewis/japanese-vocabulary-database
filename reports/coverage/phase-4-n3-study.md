# N3 study staging

**GO for AI-reviewed N3 study staging.** Owner acceptance of this milestone gates N4. Production approval, human linguistic QA and Japanese TTS playback on Anki Desktop remain pending. The work resumes from Draft PR #4 at Beta.4 commit `b87ecdb489856a686f877552ed8e10414b3411e8`. The pinned ZIP SHA-256 is `1dac047a590220f323c39ce1d0bb04b6377668ab54a0604b493a3f5355908866`. [Draft PR #4](https://github.com/y0unglewis/japanese-vocabulary-database/pull/4)

## Study sequence and evidence

| Track | Units | Notes | Default cards |
| --- | ---: | ---: | ---: |
| Confirmed Irodori Pre-Intermediate lesson matches | 18 | 230 | 230 |
| Thematic 自習ユニット self-study extensions | 24 | 2,094 | 2,094 |
| **Total** | **42** | **2,324** | **2,324** |

The reference is the March 2026 online edition of *Irodori: Japanese for Life in Japan — Pre-Intermediate (A2/B1)* by The Japan Foundation. Its word list was published on October 29, 2026. Matching uses the approved written form, reading and meaning and excludes lookalikes with different senses. For example, 日光【にっこう】 in the sunlight sense stays in self-study because the candidate in lesson 15 refers to Nikkō. Each confirmed match has a single primary lesson and a one-based PDF page locator. The 18 lesson labels are original Vietnamese topic summaries. The rest of the material follows original thematic lessons from practical vocabulary and discourse to more specialized senses. [Irodori lessons](https://www.irodori.jpf.go.jp/en/pre-intermediate/pdf.html) · [Word list](https://www.irodori.jpf.go.jp/assets/data/wordlist_ZZ.pdf) · [Usage terms](https://www.irodori.jpf.go.jp/en/privacy.html)

The handoff contains no Irodori word-list text, examples, audio or textbook files. The assignment ledger stores source locators alongside stable project sense IDs. It covers the confirmed intersection with the existing N3 set. The Irodori A2/B1 level describes the learning reference. Official exam and sample occurrence values remain unknown. The full set has 1,186 P3, 666 P4 and 472 unranked cards. The unit sequence controls new learning, with existing rank order within each unit.

## Staging reconciliation

The 2,324 notes represent 2,299 lexical entries. The original denominator of 4,679 canonical sense IDs accounts for 2,324 admitted senses, 2,120 outstanding holds, 143 supported other-level candidates and 92 reviewed source associations. The 4,326 licensed N3 staging rows still reconcile to the Beta.4 audit. The package adds no new lexical admissions. The ZIP includes the pinned admitted-sense ledger, identity registry, held evidence and resume checkpoint. Batch-30 remains available for further evidence work. [Beta.4 coverage and dispositions](phase-4-n3-beta4.md)

## Verification and use

All 65 unit and fixture tests pass. The study build verifies the SHA-256 of the Beta.4 ZIP, every source member, the baseline APKG and the byte-preserved update TSV. Anki 25.9.2 imports the full APKG and each of the 42 partial APKGs in fresh collections. The module checks the exact note type and field values, default cards, tags, new-card order and absence of learning history from fresh packages.

The partial → full and full → partial tests retain reviewed card IDs, schedules, FSRS memory, review logs, opt-ins and personal tags. The repeat APKG and TSV tests preserve those values. The tested overlap option on APKG is **Never** for updating notes and note types, with import of learning progress turned off. The tagless update preserves the old hierarchy and the tested additive tag command can supplement project tags without overwriting personal tags. Fresh installations can use the new hierarchy. The evidence JSON inside the ZIP records the fixture counts and optional TTS markup checks. [Import and reproduction](../../N3_STUDY_IMPORT.md)
