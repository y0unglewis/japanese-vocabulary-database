# Validation report: N4 v0.2.0 (Sino-Vietnamese)

## Coverage
668 notes, 668 recognition cards. Notes with Kanji: 542. Filled: 539 (11 of them flagged). Held blank: 3. Kana-only (blank): 126.
No examples or audio.

## Recovery
Notes 1-100 from the partial checkpoint reproduced byte-identically with its script and references before continuing.

## Tests actually run (Anki 26.11 Python backend, Linux)
- validate.py: 56/56 (test_results.txt). Full output in test_results.txt.
- render.py (Chromium): no horizontal overflow on any front or back at 390 or 1000 px.
- Static checks in validate.py (ZIP CRC, SQLite integrity_check, SHA-256) are listed in the same output.
Not run: AnkiDroid, Anki Desktop or AnkiMobile apps, sync, the owner's collection.

## Importing
See INSTALL.md. In backend tests, default settings deliver all 539 readings from a clean v0.1.0, with or without N5.
An old original-N4 upgrade that still has the English-to-Japanese card type gets none with default settings.

## Limitations
- Readings were chosen by an AI (Claude). No human proofreading.
- "Attested" means a source lists the syllable for that Kanji or its traditional or variant form, not that it confirms this word.
- The two sources overlap (hvpw cites Thiều Chửu), so agreement is weak evidence.
- This release changes the modification time only of notes that gained a reading. A local edit to one of those made before this build
  is overwritten by the import.

## Review queue (also review_queue.tsv, which adds the v0.1.0 source issues)
| Word | On card | Candidate | Why |
|---|---|---|---|
| 揺れる | DAO |  | 揺: DAO is the usual form (搖); Thiều Chửu lists DIÊU |
| 噛む | GIẢO |  | 噛: GIẢO rests on one source (嚙); the other listed value, nhai, is native Vietnamese |
| 捕まえる | (blank) | BỘ | 捕: BỘ is the standard reading, but neither packaged source lists it |
| 気分 | KHÍ PHÂN |  | 分: PHÂN or PHẬN |
| 住所 | TRÚ SỞ |  | 住: TRÚ and TRỤ are both in use |
| 匂い | (blank) | ? | 匂: Japanese-made Kanji; neither source lists a Sino-Vietnamese reading |
| 味噌 | VỊ TĂNG |  | 噌: TĂNG (味噌 = vị tăng) rests on one source |
| 随分 | TÙY PHÂN |  | 分: PHÂN or PHẬN |
| 十分 | THẬP PHÂN |  | 分: PHÂN or PHẦN |
| 輸入 | THÂU NHẬP |  | 輸: THÂU is the listed reading; everyday Vietnamese often says du (du nhập) |
| 込む | (blank) | ? | 込: Japanese-made Kanji; neither source lists a Sino-Vietnamese reading |
| 糸 | TI |  | 糸: TI (as 絲); MỊCH is the radical's own reading |
| 輸出 | THÂU XUẤT |  | 輸: THÂU is the listed reading; everyday Vietnamese often says du (du nhập) |
| 大分 | ĐẠI PHÂN |  | 分: PHÂN or PHẦN |
