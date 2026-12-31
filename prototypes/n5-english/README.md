# Ocean & Ember N5 — English study edition (v0.6.0)

**Stable for the owner's private study; not a canonical or public production deck.** Owner accepted the tablet study experience on 2026-12-31. The existing N3 canonical roadmap and EN/VI data model remain unchanged.

- 718 notes and Japanese-to-English recognition cards; 718 English meanings and JP/EN example pairs.
- 562 of 563 kanji-containing notes have Sino-Vietnamese readings; 155 kana-only notes intentionally blank. Three open reading review items, one left blank (see private review queue).
- 1,436 embedded MP3s: 718 unchanged vocabulary clips and 718 manual-play sentence clips. Front silent; word autoplays on back; sentence playback manually controlled.
- VOICEVOX:四国めたん (normal), Core 0.17.2 / 0.vvm 0.17.1. Keep credit when sharing.
- Supplied validation: 46/46 Anki 26.11 tests and 21/21 static fallback tests. Independent audit: shipped APKG 19/21 strict static checks, with the two differences explained; new disposable fallback build 21/21; three public archive tests pass. [Audit](STABLE_STUDY_AUDIT.md).

## Audio archives

All 1,436 clips are present in the public snapshot at the owner's explicit request. Extract the MP3 directories from these archives into the corresponding private checkpoint folders. Do not overwrite the full private manifests with the subset public manifests.

- [Vocabulary audio (718; unchanged v0.5.0)](audio/N5-v0.5.0-vocabulary-audio.zip)
- [Sentence audio part 01 (180)](audio/N5-v0.6.0-sentence-audio-part01.zip)
- [Sentence audio part 02 (180)](audio/N5-v0.6.0-sentence-audio-part02.zip)
- [Sentence audio part 03 (180)](audio/N5-v0.6.0-sentence-audio-part03.zip)
- [Sentence audio part 04 (178)](audio/N5-v0.6.0-sentence-audio-part04.zip)

Each archive contains its own credit and a source-minimized checksum manifest. [Artifact pins](ARTIFACTS.json) record exact bytes and SHA-256. All audio has been matched against the supplied checkpoint and all references in the package.

## Private study import

Use the owner's original `ocean-and-ember-jlpt-n5-v0.6.0.apkg`. Back up and sync first. The supplied backend report found default update settings sufficient over v0.5.0. For an older original deck or inconsistent prior updates, enable Merge note types and set Update notes and Update note types to Always; this can overwrite local note edits/tags. Verify existing study history and a few cards; do not remove the old deck to force an import.

## Resume and limitations

The public repository keeps progress, scripts, reports and audio, not the full lexical source, raw reference inputs, full private manifests or APKG/checkpoint. Obtain the exact private checkpoint (see ARTIFACTS.json), extract it locally, and follow HANDOFF.md. The previous vocabulary and examples are frozen. Never run builder scripts against a live collection.

PROGRESS.json and HANDOFF.md remain upstream historical records; the earlier Sino-Vietnamese counters in PROGRESS.json are stale (actual TSV independently counts 562 populated). No new human review or listening was performed; systematic Desktop/AnkiDroid/AnkiMobile playback and publication-rights review remain open. No official JLPT coverage claim.

Next separate study milestone: N4 English edition using the same card design and workflow. Do not alter the N5 package or the N3 canonical branch unless specifically requested.
