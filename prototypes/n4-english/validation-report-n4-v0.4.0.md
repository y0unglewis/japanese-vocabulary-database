# Validation report: N4 v0.4.0 (linguistic QA)

## Result
`ocean-and-ember-jlpt-n4-v0.4.0.apkg` is built. **It has not been imported into Anki.** Anki 26.11 is not installed and could not be installed (no package access),
so clean import, reimport, upgrade, scheduling preservation and mixed N5/N4 behaviour are untested. Back up before importing.

SHA-256: `5d1d36e2383e6399bb09c27da9d5001c0823d32303995536ec5b4098c2853636`

## Counts
| Reviewed | Pending | Corrections (total) | Earlier sessions | This session: notes 388-668 | This session: review queue | Open review items |
|---|---|---|---|---|---|---|
| 668 | 0 | 57 | 30 | 22 | 5 | 6 |

All 668 example pairs are locked and match the lock. 57 logged corrections change 57 fields on 57 notes
relative to v0.3.0. The other 611 notes are unchanged, including their timestamps. No audio in this release.

## Corrections made in this session
Reason and evidence for each are in `corrections.tsv`.

| No | Expression | Field | Before | After |
|---|---|---|---|---|
| 402 | 計画 | reading | けいかくする | けいかく (する) |
| 417 | 遊び | example_en | This is a game that Japanese children [play]. | This is a [game] that Japanese children play. |
| 418 | 支度 | reading | したくする | したく (する) |
| 440 | 以上 | meaning | more than; this is all | or more, not less than; above; this is all |
| 465 | 放送 | reading | ほうそうする | ほうそう (する) |
| 481 | 承知 | reading | しょうちする | しょうち (する) |
| 517 | 退院 | reading | たいいんする | たいいん (する) |
| 522 | 遅れる | meaning | to (be) become late | to be late; to become late |
| 538 | 世話 | reading | せわする | せわ (する) |
| 541 | 億 | example_en | Japan's population is more than one [hundred million]. | Japan has a population of at least one [hundred million]. |
| 545 | 習慣 | meaning | custom (in reference to culture) | habit; custom |
| 556 | 出発 | reading | しゅっぱつする | しゅっぱつ (する) |
| 557 | 拝見 | reading | はいけんする | はいけん (する) |
| 562 | 回る、回す | meaning | to go around, to revolve | to go around, to revolve; to turn, to spin (something) |
| 591 | 優しい | meaning | kind (person), gentle (person), easy (problem) | kind (person), gentle (person) |
| 597 | 経験 | reading | けいけんする | けいけん (する) |
| 610 | もうすぐ | meaning | very soon; in a few moments; days | very soon; in a few moments or days |
| 622 | 入院 | reading | にゅういんする | にゅういん (する) |
| 629 | 相談 | reading | そうだんする | そうだん (する) |
| 635 | 食事 | reading | しょくじする | しょくじ (する) |
| 642 | 集まる | example_en | A lot of people are [gathering] in front of the station. | A lot of people have [gathered] in front of the station. |
| 644 | 生活 | reading | せいかつする | せいかつ (する) |
| 14 | やはり; やっぱり | meaning | as I thought, absolutely | as expected, as I thought; after all; still |
| 125 | 建て | meaning | ~ storied, separate housing | ~ storied (building); -built, as in 一戸建て (detached house) |
| 173 | 住所 | sino_vietnamese | TRÚ SỞ | TRỤ SỞ |
| 421 | 十分 | sino_vietnamese | THẬP PHÂN | THẬP PHẦN |
| 429 | 輸入 | sino_vietnamese | THÂU NHẬP | DU NHẬP |

- 以上 now reads as inclusive ("or more, not less than"), matching the earlier 以下 correction. The 億 example (一億人以上) now says "at least".
- 13 reading changes only mark する as an annotation, following N5 and the earlier batches.

## Review queue
15 items at the start: 9 closed (5 corrected, 4 kept with evidence in `queue_resolutions.tsv`), 6 left open with their cards unchanged.

| Expression | Card value | Why it stays open |
|---|---|---|
| 噛む | GIẢO | GIẢO kept. romajidesu and the local hvpw list give giảo, the latter lists nhai for 嚙; independence of the two not established |
| 気分 | KHÍ PHÂN | KHÍ PHÂN kept. 分 reads phân, phần or phận; no dictionary entry for the compound 氣分 found |
| 匂い | (blank) | blank. 匂 is a Japanese-made Kanji with no listed Sino-Vietnamese reading |
| 随分 | TÙY PHÂN | TÙY PHÂN kept. Sense "according to one's lot" suggests phận, but no compound entry found and sources differ on the Chinese tone |
| 込む | (blank) | blank. 込 is a Japanese-made Kanji with no listed Sino-Vietnamese reading |
| 大分 | ĐẠI PHÂN | ĐẠI PHÂN kept. phần or phận are both plausible; no compound entry found |

## Executed
**Static checks** (`validate_v040_sqlite.py`, reads the files directly):

```
PASS source and N5 reference SHA-256 as recorded 
PASS ZIP CRC and SQLite integrity_check 
PASS 668 notes, 668 cards, all ord 0; no media, no review log 
PASS GUIDs equal TSV, original source and v0.3.0 
PASS card rows identical to v0.3.0 (IDs, deck, scheduling, timestamps) 
PASS recognition card IDs and note IDs identical to the original source 
PASS collection row (note type, templates, CSS, decks) identical to v0.3.0 
PASS other package members identical to v0.3.0 
PASS note IDs, note type ID, tags, flags identical to v0.3.0; tags equal source 
PASS all eight fields equal vocabulary.tsv 
PASS sort field and checksum match the expression on all notes 
PASS correction chains are continuous; no/guid/expression agree with the TSV 
PASS every correction has a reason and evidence 57
PASS every logged correction is in the package 
PASS differences from v0.3.0 are exactly the logged corrections 57
PASS lexical fields equal source except logged corrections 
PASS unchanged notes keep mod and usn 611 unchanged
PASS changed notes have build_mod (newer than v0.3.0) and usn -1 57 changed
PASS example lock covers all 668 pairs and matches 
PASS each sentence has one underline; Japanese underline matches the word []
PASS Japanese sentences unique 
PASS readings: none empty; する appears as a suffix only where the expression has it []
PASS linguistic review complete: 668 reviewed, 0 pending 
PASS open review items refer to current values 6 open
PASS template and CSS files equal notetype.json 
PASS note type identical to accepted N5 v0.6.0 
PASS no GUID shared with accepted N5 v0.6.0 718
PASS config names this release 
INFO note IDs / card IDs colliding with N5: 668 / 668
28/28 passed; Anki import, reimport, upgrade and mixed-collection tests NOT RUN
```

**Rendering** (`render_apkg_static.py`, Chromium; package template and CSS, simplified field substitution, not Anki's renderer):

```
width 390: 668 fronts and 668 backs, horizontal overflow: none; content mismatches: none
width 1000: 668 fronts and 668 backs, horizontal overflow: none; content mismatches: none
```

Four 390 px back sides (建て, 以上, 優しい, 回る、回す) were also inspected by eye during the session; the 建て wording was then
tidied, and the automated checks and screenshots were rerun.

**Rebuild:** a second build from v0.3.0 with the same timestamp produced a byte-identical APKG.

## NOT RUN
- `build.py` (the Anki-based build). The APKG was written by `build_v040_sqlite.py`, which edits the v0.3.0 SQLite database.
- `validate.py`. It was updated for v0.4.0 (logged corrections, filled examples, upgrade from v0.3.0) and only compile-checked.
- Clean import and reimport.
- Upgrade from v0.3.0, studied or unstudied; scheduling and review-log preservation.
- Mixed N5/N4 import. Static facts only: no shared GUID, identical note type, and all 668 note IDs and card IDs collide with N5's.
  Anki 26.11 remapped such collisions in the v0.1.0 tests; not retested.
- Anki Desktop, AnkiDroid, sync, device text-to-speech.

The static checks support the upgrade design (same GUIDs and IDs, newer timestamps only on changed notes) but do not prove Anki's behaviour.

## To finish testing where Anki is available
Run `pip install anki==26.11`, then `python validate.py` in the checkpoint folder.

## Quality limits
- The review was done by an AI (Claude). No native or human proofreading.
- Most notes were checked from the reviewer's own knowledge. External sources were consulted only for disputed items,
  mostly as search-result excerpts; the 住所 source is a mirror of Wiktionary.
- Some fixes are editorial or grammar judgements with no external source; `corrections.tsv` says which.
- Noticed and left unchanged as acceptable, though stilted: 続く "to be continued"; the 程 translation "to the same degree"; the underline "fift[ies]" for ～代.
