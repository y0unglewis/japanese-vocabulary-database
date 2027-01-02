## How to import
Back up first.

**Updating from N4 v0.1.0 through v0.5.0 to v0.6.0 (tested in Anki 26.11 backend, with and without N5 installed):** import with default settings, **Merge note types unticked**.
Note and card counts stay the same and scheduling is kept. **All 668 notes are updated, so tags or text you edited on N4 notes before 01 January 2027 22:45 UTC are replaced.**
Export a backup first. A note you edit after that time keeps your version and gets no sentence audio; use **Update notes: Always** if you want the audio instead.
The word plays when the answer is shown; the sentence plays only when you tap its player.
On AnkiDroid, if the word does not play on the answer side, check the deck's "Don't play audio automatically" option.

**Updating from N4 v0.1.0 to v0.2.0 (tested):** import with default settings, **Merge note types unticked**. Check the box, because it may still be ticked from an earlier import.
This also works if you upgraded N5 from the original download, or used Change Note Type (route C below) before 31 December 2026 09:00 UTC (for v0.5.0: before 01 January 2027 22:06 UTC; for v0.6.0: before 01 January 2027 22:45 UTC).
- Exception: you followed route B and still have the "JLPT EN to JP" card type. Default settings then add nothing. If N5 is not installed, use route B's settings.
- **Never tick Merge note types when N5 is installed:** in testing it could create hundreds of extra English-to-Japanese cards.

**First-time install or original N4 deck:**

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
5. Then import the .apkg with **Update notes: Always** and **Merge note types unticked**. This brings in the corrections and enrichment; scheduling is kept and no cards are added. "Always" overwrites your own edits to those notes.
6. Sync and choose Upload.

This keeps recognition scheduling. It deletes the N4 English-to-Japanese cards and their scheduling.

**D. N4 cards already show the navy design**
Follow "Updating from N4 v0.1.0" above.
