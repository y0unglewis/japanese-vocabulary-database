# Ocean & Ember JLPT N5 v0.1: validation report

## Source and output
- **Source:** the official `open-anki-jlpt-n5-deck-v0.3.0.apkg` from jamsinclair/open-anki-jlpt-decks. Your attachments did not arrive, so your own copy was not inspected.
  SHA-256 `3bcea76953606905a48d8d4dee35bc72b013e98e0436072cea12f63f79b5fa7d` (file not modified)
- **Output:** `ocean-and-ember-jlpt-n5-v0.1.apkg`
  SHA-256 `81f723bf2d49e7e0e1f03f4749e29edf73f5122851e498963341bd8a9bfb44c7`

| | Original | v0.1 |
|---|---|---|
| Notes | 718 | 718 |
| Cards | 1,436 (two directions) | 718 (Japanese to English) |
| Fields | expression, reading, meaning | same three, plus 5 empty fields |

Empty fields reserved for later: sino_vietnamese, example_ja, example_en, expression_audio, example_audio.

Kept: note type ID, template name "JLPT JP to EN", GUIDs, recognition card IDs, field text, tags and deck name. The note type is renamed "Ocean & Ember JLPT".

## New install
Import the file. Nothing else to do.

## Upgrading a deck you have already studied (desktop)
1. Sync all devices, then make a backup.
2. **File > Import**, tick **Merge note types**, set **Update note types** to **Always**, leave **Update notes** at **If newer**.
3. To drop English to Japanese, either:
   - Keep it but hide it: in Browse, search `card:"JLPT EN to JP"`, select all, Suspend.
   - Delete it: **Tools > Manage Note Types > Ocean & Ember JLPT > Cards > Options > Remove Card Type**. This permanently deletes those cards and their scheduling.
4. At the next sync Anki should ask for a one-way sync. Choose **Upload**.

Without **Merge note types**, your existing cards are left unchanged and keep the old design.

N4 uses the same note type. If you already have it, its cards also get the new design, and step 3 affects it too.

## Tests performed (Anki 26.11 Python library, Linux)
All checks in the final run passed.
- Clean import: 718 notes, 718 cards, Check Database OK, no empty cards, re-import adds nothing.
- All 718 cards rendered front and back; all template field references match exactly, including case.
- Upgrade over the original N5 with FSRS on, answered, rescheduled, suspended and flagged cards: existing card rows and review log identical before and after. This covered both card directions.
- Upgrade with N5 and N4 installed, with N4 only, and original N4 imported after the new N5.
- A simulated v0.2 content update applied without merging and kept scheduling.
- Sample cards viewed in Chromium at 390 px and 1000 px.

## Not tested
- The Anki Desktop window and import dialog (the import engine was tested directly).
- AnkiDroid and AnkiMobile, on a device or emulator.
- Audio playback. The back uses your device's Japanese text-to-speech voice, which you may need to install. It is **not embedded audio**.
- Your own collection, and older Anki versions.

## Source data kept as is
- Eight expressions have two notes each, so their fronts look identical: 一日, 九, ～時, 十, ～中, ～人, 外, 私. Either meaning may be the one asked.
- Some readings hold alternatives or notes, such as `いく; ゆく` or `べんきょう (する)`.
- For N4 later: ごらんになる and かまう have no reading, and いただく has 頂く in the reading field.
- This was a structural audit, not a linguistic proofread. That belongs to v1.0.

## Credits
Vocabulary: Open Anki JLPT Decks by Jamie Sinclair (MIT), derived from Jonathan Waller's JLPT lists. Design: your Ocean & Ember stylesheet, with small additions.
