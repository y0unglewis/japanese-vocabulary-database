# Ocean & Ember N4 — English study edition (v0.6.0)

**Complete processing of the 668-note source for the owner's private study; not a canonical or public production deck, and not exhaustive JLPT N4 coverage.** Real-device acceptance (Anki Desktop and AnkiDroid) and human listening remain pending. Together with N5 v0.6.0 (718 notes), the two study editions contain **1,386 notes combined** — this is not exhaustive N5–N4 vocabulary coverage. The existing N3 canonical roadmap and EN/VI data model remain unchanged.

- 668 notes and Japanese-to-English recognition cards (`ord 0`); 668 English meanings and JP/EN example pairs.
- 540 populated Sino-Vietnamese readings; 128 blank (including 2 held-blank kokuji items in `review_queue.tsv`). 6 open Sino-Vietnamese review items remain (`4 filled_but_check`, `2 held_blank`).
- 1,336 embedded MP3s: 668 unchanged v0.5.0 vocabulary clips (`oe4_*.mp3`) and 668 manual-play sentence clips (`oe4s_*.mp3`). Front silent; word autoplays on back; sentence playback manually controlled via `<audio controls>` (no `[sound:]`, no autoplay).
- 57 logged linguistic corrections (`corrections.tsv`), 4 vocabulary audio overrides (`audio_overrides.tsv`), 28 sentence pronunciation overrides (`sentence_overrides.tsv`).
- Shared note type `Ocean & Ember JLPT` (ID `2000494194`, matching N5 v0.6.0) and deck `Open Anki JLPT N4 Deck` (ID `2097673790`).
- VOICEVOX:四国めたん (normal, style 2), Core 0.17.2 / 0.vvm 0.17.1. Keep credit when sharing.
- **Reported historical validation** (supplied checkpoint logs, not rerun here — requires `anki`, `numpy`, `ffmpeg`): `validate_v060.py` **15/15** and `validate_v060_backend.py` (Anki 26.11) **91/91**.
- **Independently verified locally** (Python 3.12.10 stdlib): ZIP CRCs, SQLite integrity, 668 GUID/card/field invariants, all 1,336 media hashes, 668 example locks, all 38 script AST parses, deterministic same-host rebuild (all 7 SQLite tables and 1,339/1,340 ZIP members identical; see cross-OS note), and public archive regression tests. [Audit](STABLE_STUDY_AUDIT.md).

## Audio archives

All 1,336 generated MP3s are included in source-minimized audio-only ZIPs following the N5 convention and VOICEVOX:四国めたん redistribution terms. Extract `audio/` and `audio_sentences/` into the corresponding private checkpoint folders. Do not overwrite the full private manifests with the subset public manifests.

- [Vocabulary audio (668; unchanged v0.5.0)](audio/N4-v0.5.0-vocabulary-audio.zip)
- [Sentence audio part 01 (167)](audio/N4-v0.6.0-sentence-audio-part01.zip)
- [Sentence audio part 02 (167)](audio/N4-v0.6.0-sentence-audio-part02.zip)
- [Sentence audio part 03 (167)](audio/N4-v0.6.0-sentence-audio-part03.zip)
- [Sentence audio part 04 (167)](audio/N4-v0.6.0-sentence-audio-part04.zip)

Each archive contains `CREDIT.txt` and a source-minimized checksum manifest. [Artifact pins](ARTIFACTS.json) record exact bytes and SHA-256 for both private checkpoint artifacts and public archives.

## Private study import

Use the owner's private `ocean-and-ember-jlpt-n4-v0.6.0.apkg`. Back up and sync first. Follow [INSTALL.md](INSTALL.md): import with default settings and **Merge note types unticked** (ticking Merge with N5 installed can create reverse cards). Verify existing study history and sample cards before removing anything.

## Resume and limitations

This public directory tracks scripts, templates/CSS, config, project/handoff docs, correction/override/review records, example locks, validation reports, artifact pins, and audio-only archives. It intentionally excludes `.apkg` packages, the private checkpoint `.zip`, `vocabulary.tsv`, full private manifests, raw reference dictionaries, and intermediate lexical batches.

- **Status distinction:** stable personal-study prototype scope; complete processing of the current 668-note source; overall JLPT N4 vocabulary coverage is **not** complete.
- **Pending checks:** real-device Anki Desktop and AnkiDroid acceptance, human listening and pitch-accent QA, the 6 open Sino-Vietnamese review items, and public deck redistribution rights.
- **Input checkpoint note:** This integration used the complete `N4_FINAL_Ocean_Ember_N4_v0_6_0_Checkpoint.zip` (44,785,232 bytes, SHA-256 `3addd2ab3f5fbd975db9a3c22a556e47f1eae1c7ab76132c4e5733ea19285ee9`), not the earlier incomplete `Ocean_Ember_N4_v0_6_0_Checkpoint.zip` (21,611,865 bytes, lacking `audio_sentences/` and `v0.6.0.apkg`).
- Never run builder scripts against a live Anki collection. Do not modify N5 or canonical N3 data from this directory.
