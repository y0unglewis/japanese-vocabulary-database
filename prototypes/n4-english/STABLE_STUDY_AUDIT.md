# Independent integration audit: Ocean & Ember N4 v0.6.0

Date: 2027-01-02. Target: private checkpoint `N4_FINAL_Ocean_Ember_N4_v0_6_0_Checkpoint.zip` (44,785,232 bytes, SHA-256 `3addd2ab3f5fbd975db9a3c22a556e47f1eae1c7ab76132c4e5733ea19285ee9`) and shipped `ocean-and-ember-jlpt-n4-v0.6.0.apkg` (13,108,773 bytes, SHA-256 `aed942731e97eb7de1837d70cd24d81c0bcd2a2a0b2c4fd20d94fbf2920c6688`).

> **Input note:** An earlier `Ocean_Ember_N4_v0_6_0_Checkpoint.zip` (21,611,865 bytes, SHA-256 `6c43da7d48918a8bc93e347b77322dfdefb517069f58c2385b65f21453e9635e`) lacked `audio_sentences/` and `ocean-and-ember-jlpt-n4-v0.6.0.apkg`. All verification and artifacts below come from `N4_FINAL_Ocean_Ember_N4_v0_6_0_Checkpoint.zip`.

## Status classification

| Dimension | Status |
|---|---|
| Prototype maturity | Stable personal-study prototype (pending real-device acceptance) |
| Current 668-note source | Complete processing (audio, examples, corrections, locks, packaging) |
| Overall JLPT N4 coverage | **Not complete** (N5 718 + N4 668 = 1,386 notes combined, not exhaustive N5–N4) |
| Public APKG / lexical release | **Not published** (private checkpoint and restricted lexical datasets retained offline) |

## Reported historical tests (not rerun here)

From the supplied checkpoint's [validation-report-n4-v0.6.0.md](validation-report-n4-v0.6.0.md) and [test_results_v0.6.0.txt](test_results_v0.6.0.txt) (Linux x64, Python 3.12.3, Anki 26.11, numpy 2.5.4, ffmpeg):

- `validate_v060.py ocean-and-ember-jlpt-n4-v0.6.0.apkg`: **15/15 passed**
- `validate_v060_backend.py` (Anki 26.11 backend, throwaway collections): **91/91 passed**

These were **not** rerun in this integration environment because `anki`, `numpy`, and `ffmpeg` are not installed.

## Independent verification rerun locally (Python 3.12.10 stdlib, SQLite 3.49.1)

| Check | Result | Detail |
|---|---|---|
| Checkpoint, `v0.6.0`, `v0.5.0`, and `base/` ZIP CRCs | PASS | All `testzip() is None` |
| Standalone `N4_FINAL_ocean-and-ember-jlpt-n4-v0.6.0.apkg` matches checkpoint copy | PASS | SHA-256 `aed942731e97eb7de1837d70cd24d81c0bcd2a2a0b2c4fd20d94fbf2920c6688` |
| `base/open-anki-jlpt-n4-deck-v0.3.0.apkg` matches `config.json` | PASS | SHA-256 `78a14bedf9a7cb195c6138b63b3b9e10442cc25460dcc260614b537c94d88fb4` |
| `ref_n5/ocean-and-ember-jlpt-n5-v0.6.0.apkg` matches `config.json` | PASS | SHA-256 `bdb01d70809a9337ff6885b50aea61169751286b9d64fc4085dc6703f6ab4f48` |
| SQLite `PRAGMA integrity_check` (`v0.6.0` & `v0.5.0`) | PASS | `ok` |
| Notes, cards, ordinals, revlog | PASS | 668 notes, 668 cards (`ord 0`), 0 revlog entries |
| Deck ID & model ID | PASS | Deck `2097673790` (`Open Anki JLPT N4 Deck`), model `2000494194` (`Ocean & Ember JLPT`) |
| Note type parity with N5 v0.6.0 | PASS | Fields, templates, CSS, name, ID, and `mod` (`1798654754`) match N5 reference |
| Field counts in `vocabulary.tsv` | PASS | 668 rows, 540 populated `sino_vietnamese` (128 blank), 668 JP/EN pairs |
| Identity & field invariance vs `v0.5.0` | PASS | All 668 card rows, note IDs, GUIDs, tags, flags, `sfld`, `csum`, and fields 0–6 identical; only `example_audio` (index 7) changed; `mod` newer, `usn == -1` |
| Audio field formatting | PASS | `expression_audio`: `[sound:oe4_*.mp3]`; `example_audio`: manual `<audio controls>`, no `[sound:]`, no `autoplay` |
| Media hashes (disk, manifests, APKG) | PASS | 668/668 vocab MP3s + 668/668 sentence MP3s = 1,336 total, no missing/extra; all 668 `v0.5.0` clips byte-identical |
| Example locks (`examples_lock.json`) | PASS | 668/668 hashes match `vocabulary.tsv` via `lock.py` |
| Record counts | PASS | `corrections.tsv`: 57; `audio_overrides.tsv`: 4; `sentence_overrides.tsv`: 28; `review_queue.tsv`: 6 data rows (+ `kind` header); `source_issues.tsv`: 5; `queue_resolutions.tsv`: 9 (no header); `example_issues.tsv`: 10; `example_revisions.tsv`: 13 |
| Python script syntax (AST parse) | PASS | 38/38 top-level scripts parsed cleanly |
| Rebuild reproducibility (`build_v060.py`) | PASS (logical + same-host) | Two consecutive Windows rebuilds are byte-identical (`13,115,875` bytes, SHA-256 `6382cae23adc0a4beb01c28eb46047fe9d00d4153db0a2e52176c950411ca690`). Against the Linux-built shipped APKG: 1,339/1,340 ZIP members are byte-identical (all 1,336 MP3s, `meta`, `collection.anki2`, `media`) and all 7 SQLite tables (`cards`, `col`, `graves`, `notes`, `revlog`, `sqlite_stat1`, `sqlite_stat4`) are row-for-row identical; raw `collection.anki21` bytes differ due to SQLite 3.45.1 (Linux) vs 3.49.1 (Windows) header/page layout and ZIP `create_system` (`3` vs `0`)/zlib deflate output. |

## Licensing and publication boundary

- Public audio archives contain only generated VOICEVOX:四国めたん MP3s, `CREDIT.txt` (citing Core 0.17.2 / 0.vvm 0.17.1, speaker style 2, and `https://zunko.jp/con_ongen_kiyaku.html`), and source-minimized checksum manifests (`guid`, `filename`, `duration_s`, `bytes`, `sha256`, `status`).
- Complete APKG, private checkpoint ZIP, `vocabulary.tsv`, full private manifests, raw source APKG, reference dictionary files, and intermediate lexical batches are **excluded** from the repository pending full lexical redistribution review.

## Remaining limitations

- Real-device acceptance on Anki Desktop and AnkiDroid (offline airplane mode, audio playback, layout) is pending.
- Human listening, naturalness, and pitch-accent QA have not been performed.
- 6 Sino-Vietnamese review items remain open in `review_queue.tsv` (`4 filled_but_check`: 噛む, 気分, 随分, 大分; `2 held_blank`: 匂い, 込む).
- Import caution: keep **Merge note types unticked** when importing alongside N5.
