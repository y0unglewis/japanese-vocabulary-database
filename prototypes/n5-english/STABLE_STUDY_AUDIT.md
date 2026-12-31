# N5 v0.6.0 — independent study-checkpoint sync audit

Date: 2026-12-31. Owner accepted tablet study experience in chat. This marks a **private study milestone**, not production publication approval.

## Independently checked

| Check | Result |
|---|---|
| Checkpoint ZIP and shipped APKG CRC | PASS |
| Shipped APKG SQLite integrity | PASS |
| Notes and recognition cards | 718 / 718 |
| GUIDs and card IDs versus v0.1 and v0.5.0 | identical |
| Note type ID, field order, templates and CSS | identical |
| All non-example-audio TSV fields versus v0.5.0 | identical |
| Vocabulary MP3s versus v0.5.0 APKG and existing public archive | 718/718 byte-identical |
| Sentence MP3s, filenames and references | 718/718 matched |
| Total unique media / manifest hashes | 1,436/1,436 matched |
| Example pairs and underlines, immutable example lock | 718/718; static checks pass |
| Sino-Vietnamese coverage | 562/563 kanji notes, 155 kana-only, 1 kanji blank |
| Public archives | 5 archives, 1,436 MP3s; three new unit tests pass |
| Private build scripts | syntax parsed; no TTS regeneration |

## Explained strict static mismatches

Ran the supplied `checkpoint.py` (718/718 for both audio groups), and `validate_sqlite.py` on the shipped Anki-backend-exported APKG: **19/21**. The two failures are strict comparisons of deck/config/card rows and the legacy stub database versus a separately exported v0.5.0 APKG. Inspecting SQLite showed that the only changed card-table field was the generated deck ID (`did`) on all 718 cards; the card IDs, note links, ordinals and all other card columns match. The collection export timestamp/config current-model ID and legacy stub bytes differ; the actual note model is identical and deck name is unchanged. Review logs in these fresh exports are both empty. This does not independently prove a studied-profile upgrade.

Built a separate disposable APKG via `build_n5_sqlite.py` using the frozen v0.5.0 base and the v0.6.0 TSV, then repeated the static check: **21/21** passed. The shipped APKG was **not** replaced or modified. The difference is consistent with the static fallback validator expecting raw metadata identity rather than backend re-export identity. The supplied [Anki validation report](validation-report-n5-v0.6.0.md) reports **46/46** Anki 26.11 tests, including studied-collection import with preserved scheduling/history; the independent environment lacks the Anki library so these tests were not rerun.

## Remaining limitations

Human linguistic/listening QA and pitch accent have not been independently checked. Pending Sino-Vietnamese items: 自分, 石鹸 (blank), 本当. Owner reported tablet study acceptable; systematic Desktop/mobile playback and publication-rights review still open. The full private checkpoint/APKG remain unchanged and private. All publicly tracked sentence clips are generated speech and have VOICEVOX:四国めたん credit.

Next: merge the N5 progress snapshot after review; N4 is a separate feature branch. Canonical release gates remain unchanged.
