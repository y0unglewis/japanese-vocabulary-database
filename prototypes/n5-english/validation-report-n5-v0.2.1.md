# Validation report: N5 v0.2.1

## Coverage
718 notes: 563 with Kanji, 155 kana-only (field left empty). 560 filled (12 of them flagged), 3 held blank. 450 distinct Kanji (plus the repeat mark 々).
Kanji status: 300 single attested reading, 142 chosen among several, 5 to check, 3 held.

## Test output (Anki 26.11 Python library, Linux)
```
PASS 718 notes and 718 cards
PASS GUIDs identical to v0.1 and TSV
PASS card IDs, GUID links and ordinals identical to v0.1
PASS note type ID, fields, template and CSS identical to v0.1
PASS original three fields and tags unchanged
PASS enrichment fields equal TSV
PASS example and audio fields empty
PASS one uppercase reading per Kanji; kana-only words blank
PASS template references name existing fields
PASS 718 cards render; reading on back only, only when filled
PASS Check Database OK
PASS no empty cards
PASS re-import adds nothing
PASS upgrade from studied v0.1 (defaults): cards and review log identical
PASS upgrade from v0.1 (defaults): all readings arrive
PASS locally edited note is skipped by 'If newer', tag kept
PASS 'Always' fills the edited note
INFO local tag kept after 'Always': False
PASS upgrade from studied original (merge + Always): cards and review log identical
PASS upgrade from original (merge + Always): 718 notes, GUIDs kept, all readings arrive
PASS original -> v0.1 -> this release (merge + Always): all readings arrive, cards and review log identical
INFO same path with default options: readings present on 0 notes
PASS clean v0.1 with the same recommended settings: all readings arrive, cards and review log identical
21/21 passed
```
Also run: enrich.py re-run from the packaged ref/ gave byte-identical TSV files.

## Upgrade finding
Use **Merge note types**, **Update notes: Always**, **Update note types: Always**.
- With defaults, a collection upgraded from the original deck (with or without v0.1 in between) does not receive the readings.
  An earlier run of these tests failed on both paths; the package was not changed, only the tested settings.
- A collection installed fresh from v0.1 updates with default settings, except notes edited locally after the build.
- "Always" overwrites local edits to these notes; a locally added tag was lost in the test. Scheduling and review log were unchanged.

## Limitations
- Readings were chosen by an AI (Claude) among source-attested values. No human proofreading.
- "Attested" means the syllable is listed for that Kanji (or its traditional or variant form), not that a source confirms it for this word.
- The two reading sources overlap, so agreement between them is weak evidence.
- Not tested: Anki Desktop's import dialog, AnkiDroid, AnkiMobile, visual layout of the new line, your own collection.

## Review list
| Word | On card | Candidate | Why |
|---|---|---|---|
| 朝 | TRIÊU |  | 朝: morning sense is TRIÊU; many learner lists print TRIỀU |
| 朝御飯 | TRIÊU NGỰ PHẠN |  | 朝: morning sense is TRIÊU; many learner lists print TRIỀU |
| 今朝 | KIM TRIÊU |  | 朝: morning sense is TRIÊU; many learner lists print TRIỀU |
| 咲く | (blank) | TIẾU | 咲: Japanese sense 'bloom' differs; TIẾU rests on treating 咲 as a variant of 笑 |
| 自分 | TỰ PHÂN |  | 分: PHÂN or PHẬN |
| 好き | HẢO |  | 好: HẢO is the usual learner form; the verb sense 'to like' is HIẾU |
| 住む | TRÚ |  | 住: TRÚ and TRỤ are both in use |
| 石鹸 | (blank) | THẠCH KIỀM | 鹸: sources and learner lists disagree |
| 大好き | ĐẠI HẢO |  | 好: HẢO is the usual learner form; the verb sense 'to like' is HIẾU |
| 机 | (blank) | KỶ | 机: desk sense: KỶ is the convention (as 几); sources list only other senses of 机 |
| 箸 | TRỨ |  | 箸: TRỨ or TRỢ |
| 働く | ĐỘNG |  | 働: Japanese-made Kanji; ĐỘNG follows 動 by convention |
| 勉強 | MIỄN CƯỠNG |  | MIỄN CƯỠNG is the Chinese-word reading; some Japanese-study lists print CƯỜNG |
| 本当 | BẢN ĐƯƠNG |  | 当: ĐƯƠNG or ĐÁNG |
| 毎朝 | MỖI TRIÊU |  | 朝: morning sense is TRIÊU; many learner lists print TRIỀU |
