# Validation report: Ocean & Ember N4 v0.1.0 (Foundation)

## Result
The package is built. **51/51 checks passed** with Anki 26.11's backend (Python 3.12, Linux).
It has not been tested in Anki Desktop, AnkiDroid or AnkiMobile.

- Package: `ocean-and-ember-jlpt-n4-v0.1.0.apkg`, SHA-256 `4f62f5d03631ffa98d124b7594f7dd4aa041f471e29e6cdac55e2fe09a3f77ba`
- Source: your N4 file, unchanged; 668 notes and 1,336 cards confirmed.
- Output: 668 notes and 668 Japanese-to-English cards. GUIDs, note IDs, recognition card IDs, expression, reading, meaning and tags match the source.
- Design: note type, template and CSS are identical to the accepted N5 v0.6.0.
- Audio: **none embedded.** The back uses the device's Japanese text-to-speech, except on the two notes with no reading.
- Sino-Vietnamese, examples and sentence audio are empty and hidden.

## How to import
Pick the line that matches your collection. Back up first.

**A. N5 Ocean & Ember installed, or nothing installed (original N4 never imported)**
Import the file with **Merge note types unticked** and the other settings at their defaults. Check the box, because it may still be ticked from an earlier import. Nothing else is needed.

**B. Original N4 deck installed and studied, no N5**
Sync, then import with **Merge note types** ticked, **Update notes: Always**, **Update note types: Always**. "Always" overwrites local edits to those notes. English-to-Japanese cards stay; suspend them (Browse, search `card:"JLPT EN to JP"`) or remove that card type under Manage Note Types (this deletes their scheduling). Anki will ask for a one-way sync: choose Upload.

**C. Original N4 deck and N5 both installed, and N4 cards still look plain**
**Do not tick Merge note types**: in testing it created 718 English-to-Japanese cards in N5. A default import changes nothing here. Instead, on Anki Desktop:
1. Sync and back up.
2. Browse, search `deck:"Open Anki JLPT N4 Deck"`, select all, then **Notes > Change Note Type**.
3. New type: the **Ocean & Ember JLPT** type your N5 uses. Map expression, reading and meaning to the same names; leave the other fields empty.
4. Map card "JLPT JP to EN" to "JLPT JP to EN", and "JLPT EN to JP" to nothing.
5. Sync and choose Upload. You do not need to import the file.

This keeps recognition scheduling. It deletes the N4 English-to-Japanese cards and their scheduling.

**D. N4 cards already show the navy design**
You do not need to import v0.1.0.

**Later N4 releases:** use the default settings, with Merge note types unticked.

## What was tested
- Clean and repeated import, Anki Check Database, empty cards, and all 668 cards rendered front and back.
- Upgrade from a studied original N4 deck (FSRS on): all 1,336 card rows and the review log unchanged.
- Import beside a studied N5 v0.6.0: with defaults, N5 notes, cards, note type, deck, media and review log were identical, and no one-way sync was forced.
- With **Merge + Always** in that case, the N5 note type's modification time changed; its content did not. The first run of this check failed on that,
  so the check now compares content for Merge imports and reports the timestamp.
- Mixed original N4 + N5 in both orders, including the Change Note Type route (run through Anki's library, not through the menus).
- A simulated later content update with default settings.
- 390 px and 1000 px rendering in Chromium: no horizontal overflow on any card; five sample cards viewed.
- Release rebuilt from a freshly extracted checkpoint: content fingerprint identical (not byte-identical).

## Limitations
- If original N4 was imported before N5, the shared type can end up with a different internal ID. A default import of later releases still worked in testing;
  Merge added reverse cards.
- If your N5 was upgraded from the original download and still has two card types, a default import puts N4 in a copy of the note type ("Ocean & Ember JLPT+").
  It looks the same.
- Menu names in the import steps were not checked in the app.

## Source issues (kept as is)
| Expression | Issue |
|---|---|
| ごらんになる | no reading |
| かまう | no reading |
| いただく | reading field holds 頂く |
| お金持ち | two readings for one spelling |
| 堅; 硬; 固い | three spellings, one reading |

The last two are probably intentional. This was a structural check, not a linguistic review.

## N4 and N5 overlap
No shared GUIDs. Nothing was merged or deleted. Heuristic matching found:
- Same written form and reading, different meaning: そう / そう; そうです, and ～目 / 目.
- Same writing, different reading: 7 pairs, such as 開く (ひらく / あく) and 明日 (あす / あした).
- Same reading only: 30 homophone pairs and 4 possible spelling variants.

Pairs within N4 are listed in the checkpoint's `overlap_report.md` and `overlap_n4_n5.tsv`.
