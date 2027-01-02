# Validation report: N4 v0.3.0 (example sentences)

## Counts
| Completed pairs | Held | Pending |
|---|---|---|
| 668 | 0 | 0 |

100 pairs came from the accepted partial-100 checkpoint and are unchanged. 568 were written in this session.

## How this release was built
`anki` 26.11 is not installed and package installs are blocked, so `build.py`, `milestone.py`, `validate.py` and `render.py` could not run.
`build_sqlite.py` wrote the sentences into the previous package's SQLite database; `validate_sqlite.py` checked the files.

## Executed
`validate_sqlite.py`, 21/21:

```
PASS source and N5 reference SHA-256 as recorded 
PASS ZIP CRC and SQLite integrity_check 
PASS 668 notes, 668 cards, all ord 0; no media, no review log 
PASS GUIDs equal TSV, partial-100 and v0.2.0 
PASS card rows identical to partial-100 (IDs, deck, scheduling, timestamps) 
PASS card IDs, note links, deck and scheduling columns identical to v0.2.0 
PASS collection row (note type, templates, CSS, decks) identical to partial-100 
PASS other package members identical to partial-100 
PASS note IDs, note type ID, tags, sort field, checksum identical to v0.2.0 
PASS all eight fields equal vocabulary.tsv 
PASS non-example fields identical to v0.2.0 
PASS non-example TSV columns identical to partial-100 
PASS the 100 accepted example pairs unchanged 
PASS unchanged notes keep their timestamp 100 unchanged
PASS updated notes have a newer timestamp and usn -1 568 updated
PASS lock covers exactly the completed pairs 668
PASS each sentence has one underline; Japanese underline matches the word []
PASS Japanese sentences unique 
PASS completed + held + pending = 668, disjoint 
PASS no GUID shared with accepted N5 v0.6.0 
PASS note type identical to accepted N5 v0.6.0 
INFO completed 668, held 0, pending 0
21/21 passed; Anki import and upgrade tests NOT RUN
```

Rendering (`render_static.py`, Chromium, simplified field substitution, not Anki's renderer):

```
width 390: 668 fronts and 668 backs, horizontal overflow: none
width 1000: 668 fronts and 668 backs, horizontal overflow: none
```

## NOT RUN
- Anki import of this package, or of any partial package made in this session.
- Upgrades from v0.2.0 or partial-100, with or without studied cards; review-log and scheduling preservation.
- Mixed N5/N4 import. Static facts only: no shared GUID, identical note type, and all 668 note IDs and card IDs collide with N5's.
  Anki 26.11 remapped such collisions in the v0.1.0 tests (test_results.txt); not retested.
- `validate.py` and `render.py`. `validate.py` describes the v0.2.0 state, so its empty-example assumptions need updating before it can pass.
- AnkiDroid, Anki Desktop, sync.

Back up the collection before importing. After importing, check that the note and card counts did not grow unexpectedly.

## Quality limits
- Sentences and translations were written by an AI (Claude). No native or human proofreading; no linguistic QA pass.
- "N4 level" is a judgment, not checked against a word or grammar list.
- The automatic target-word check is a heuristic on the underlined text.

## Changes made during this session
- `checks.py`: the target check rejected split patterns such as いくら～ても; it now requires every part, in order.
- Eight sentences written this session were revised on re-reading (example_revisions.tsv). The partial APKGs up to 600 hold the earlier wording;
  importing v0.3.0 carries newer modification times for those notes.

## Source observations (flagged, nothing corrected)
From `example_issues.tsv`; `source_issues.tsv` lists the earlier structural ones.

| Word | Observation |
|---|---|
| ～軒 | EN: the counter 軒 has no English equivalent; the number is underlined |
| 落る | 落る: nonstandard okurigana on the front; the usual spelling is 落ちる |
| 中学校 | 中学校: meaning says "junior high school pupil"; the word names the school (a pupil is 中学生) |
| 辞典 | 辞典: meaning says "encyclopedia, reference book"; 辞典 normally means a dictionary |
| 楽む | 楽む: nonstandard okurigana on the front; the usual spelling is 楽しむ |
| ～ちゃん | ～ちゃん: meaning says "(female)"; ちゃん is also used for boys and pets |
| 下る | 下る: listed reading さがる belongs to 下がる; 下る is normally read くだる |
| 御～ | EN: the honorific ご has no English equivalent; "your" is underlined |
| 落す | 落す: nonstandard okurigana on the front; the usual spelling is 落とす |
| 看護婦 | 看護婦: dated term for a female nurse; the current word is 看護師 |
