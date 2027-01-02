# Validation report: N4 v0.5.0 (vocabulary audio)

## Result
`ocean-and-ember-jlpt-n4-v0.5.0.apkg`: 668 notes, 668 recognition cards, 668 embedded vocabulary clips. example_audio is empty.
SHA-256 `1d8f99cb6e6e400107bbb134a897e21dc1549ba78ff1cd52126c9712b18178db`. Audio: 7.7 minutes, 3.0 MB.
Not tested on a real device, and **no clip has been listened to** by anyone.

## 1. Pending v0.4.0 backend validation (run before audio)
anki 26.11 was available. Result after correcting the test script: **61/61 passed** (test_results_v0.4.0_backend.txt).
No change to the v0.4.0 package was needed. The first run had three failures and a crash; all were in validate.py:
- Temporary collections were garbage-collected while still in use (crash).
- Two checks expected corrected text straight after Change Note Type, before any N4 release had been imported.
- One check expected corrected text after "merge + If newer", which skips those notes because the merge re-stamps them.

**Documentation defect found and fixed:** INSTALL.md route C said no import was needed after Change Note Type. Those notes would never get
corrections, examples or audio. Step 5 now says to import with Update notes: Always and Merge note types unticked (tested).

## 2. Anki 26.11 backend tests on v0.5.0 (actual imports, not static)
70/70 passed (test_results_v0.5.0_backend.txt). Covers clean import, reimport, upgrade from the original deck, v0.3.0 and v0.4.0, studied
collections with FSRS, scheduling and review log preservation, mixed N5/N4 in both orders, overlapping numeric note and card IDs, Check Database,
Check Media, card front/back content, one embedded clip and no TTS tag per card.
"HAZARD" lines in the log: ticking Merge note types with the original N4 and N5 both installed still creates extra English-to-Japanese cards in N5.

## 3. Static and file checks
- Every clip decodes with ffmpeg; SHA-256 matches the manifest; no missing or orphaned files (validate_audio.py, audio_qa.tsv): 668/668, 0 failures.
- Limits: no sample at full scale, peak below -0.5 dBFS, level within 2.5 dB of -20 dBFS, duration 0.25-5 s. Level, peak and duration distributions are close to N5 v0.6.0's.
- Same engine, model, voice and settings as N5 (speed 0.95, 24 kHz mono, 48 kbps, RMS -20 dB, peak ceiling -1.5 dB). 20 of 20 sampled N5 clips resynthesise byte-identically.
- 21 of 21 sampled N4 clips resynthesise byte-identically. A second build gives a byte-identical APKG.
- Only expression_audio differs from v0.4.0 in the notes; the deck description gained the credit line.

## 4. Pronunciation
For every clip, the morae sent to synthesis match the intended reading (long-vowel spelling differences normalised). Pitch accent is not checked.
Input used per spoken part: {'expression': 657, 'reading': 18}. The 18 notes below did not use the written form alone:

| No | Expression | Reading | Input |
|---|---|---|---|
| 33 | 表 | おもて | reading |
| 76 | ～軒 | ～けん | reading |
| 86 | 止める | やめる | reading |
| 122 | ～家 | ～か | reading |
| 125 | 建て | ～だて | reading |
| 368 | 米 | こめ | reading |
| 382 | 毛 | け | reading |
| 401 | 空く | あく | reading |
| 504 | ～様 | ～さま | reading |
| 510 | 空く | すく | reading |
| 530 | 御～ | ご～ | reading |
| 550 | この間 | このあいだ | reading |
| 555 | 明日 | あす | reading |
| 563 | ～君 | ～くん | reading |
| 595 | 汚れる | よごれる | reading |
| 617 | この頃 | このごろ | reading |
| 625 | ～町 | ～ちょう | reading |
| 660 | 大分 | だいぶ | reading |

Choices worth a listen:
- (する) is not spoken, as in N5. (タイム) in パート and (マーケット) in スーパー are not spoken either.
- The (て)/(に) in ～(て) しまう, ～(に) よると and ～(に) ついて IS spoken, and いくら～ても has a short pause (audio_overrides.tsv).
- または is forced to "mata-wa". Two readings or spellings in one note are spoken in turn with a 0.35 s pause.

## Not run
AnkiDroid, AnkiMobile, Anki Desktop GUI, actual playback and autoplay, sync, visual re-rendering (templates and CSS unchanged).
build.py was not run for this release; build_v050.py adds audio to the v0.4.0 database.

## Reproduce
`pip install anki==26.11`, `python setup_tts.py` (in a virtualenv), `python gen_audio.py`, `python build_v050.py`, `python validate.py`, `python validate_audio.py`.

## Open items
The six Sino-Vietnamese review items from v0.4.0 are unchanged.

## Vocabulary audio (v0.5.0)
- Credit required when using or sharing: **VOICEVOX:四国めたん**. It is also in the deck description.
- Generated offline with VOICEVOX Core 0.17.2, voice model 0.vvm 0.17.1, speaker 四国めたん ノーマル (style 2).
- VOICEVOX voice model and ONNX Runtime terms allow commercial and non-commercial use; generated audio follows the voice library terms, and anyone you allow to use it
  must be bound by the same condition. Character/voice terms: https://zunko.jp/con_ongen_kiyaku.html
- Terms texts: TERMS.txt in github.com/VOICEVOX/voicevox_vvm (0.17.1) and in the voicevox_onnxruntime 1.17.3 archive. Text analysis: Open JTalk dictionary 1.11 (see its COPYING).
- MP3 encoding: lameenc 1.9.0. The TTS engine and model files are not included in this checkpoint; setup_tts.py downloads them with pinned SHA-256.
