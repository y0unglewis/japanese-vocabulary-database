# Validation report: N4 v0.6.0 (sentence audio)

## Result
**Complete.** 668 of 668 sentence clips generated and built into `ocean-and-ember-jlpt-n4-v0.6.0.apkg`.
SHA-256 `aed942731e97eb7de1837d70cd24d81c0bcd2a2a0b2c4fd20d94fbf2920c6688`

Environment: Linux x64, Python 3.12.3, VOICEVOX Core 0.17.2, voice model 0.vvm 0.17.1, ONNX Runtime 1.17.3, Open JTalk dictionary 1.11,
numpy 2.5.4, lameenc 1.9.0, Anki 26.11 (Python backend). Pinned downloads passed their SHA-256 checks. Voice: **VOICEVOX:四国めたん** (style 2). No other TTS engine was used.

## Tests run on the final build (full log: test_results_v0.6.0.txt)
| Test | Result |
|---|---|
| `validate_v060.py` (package, data, audio signal, rebuild) | 15/15 passed |
| `validate_v060_backend.py` (Anki 26.11 backend, throwaway collections) | 91/91 passed |

Also checked against the uploaded checkpoint:
- 668 vocabulary MP3s byte-identical, both as files and as media inside the v0.6.0 APKG.
- Earlier APKGs, templates and N5 reference files unchanged.
- In vocabulary.tsv only the `example_audio` column changed. Lexical fields, identities and example locks are as before.

The static test reports four clips outside 0.7-1.4x the median time per mora (notes 53, 481, 511, 520). All are short sentences with
punctuation pauses; with pauses removed they run 0.14-0.15 s per mora against a median of 0.124. They were not listened to.

## Reading review
The engine readings of all 668 sentences were read by the AI assistant, not by a native speaker. Two screens supported this: a comparison with
the target word spelled in kana, and a cross-check with SudachiPy (a dictionary analyser used for QA only). The screens do not find every
error, and several fixes below came from reading alone. 28 sentences have a synthesis-only override; card text is unchanged.

日本 was read にっぽん and is now にほん in notes 63, 328, 329, 417, 429, 459, 490, 500, 508, 541, 543, 588, 653. This is a consistency choice (にほんご elsewhere); にっぽん is also correct.

| Note | Card text | Synthesized as | Reason |
|---|---|---|---|
| 5 | 大抵家 | 大抵いえ | engine read 家 as か after 大抵 (たいていか) |
| 33 | 表に | おもてに | card word 表=おもて; engine read ひょう |
| 86 | 止めました | やめました | card word 止める=やめる (quit smoking); engine read とめました |
| 271 | 何の | なんの | engine read なにの |
| 381 | 降り続け | ふり続け | rain falling: engine read おり |
| 510 | 空いて | すいて | card word 空く=すく (bus not crowded); engine read あいて |
| 522 | 十分 | 10分 | ten minutes late; engine read じゅうぶん |
| 550 | この間 | このあいだ | card word このあいだ; engine read このかん |
| 555 | 明日 | あす | card word 明日=あす; engine read あした |
| 575 | 昨日程 | きのうほど | card word 程=ほど; engine read さくにってい |
| 617 | この頃 | このごろ | card word このごろ; engine read このころ |
| 625 | 青葉町 | あおばちょう | card word ～町=ちょう; engine read まち |
| 648 | 角を | かどを | street corner; engine read かく |
| 649 | 何ですか | なんですか | engine read なにですか |
| 660 | 大分 | だいぶ | card word 大分=だいぶ; engine read おおいた (place name) |

Kept as the engine read them: 木の葉 このは (note 81), 家 いえ (notes 305, 311). 明日 is あす only in note 555, whose card word is あす.
The 19 remaining "TARGET READING NOT FOUND" flags in sentence_review_focus.tsv were inspected: they are false positives of that check.

## Not run
Human listening, pitch accent and intonation review, browser rendering of the cards, Anki Desktop and AnkiDroid app tests, real devices.
The reading check compares sounds only; it cannot show that accent or rhythm is natural.

## Limitations and import cautions
- Import with default settings and **Merge note types unticked**. With N5 installed, ticking it can create hundreds of English-to-Japanese cards.
  In the simulated later-release probe, merge + Always after Change Note Type also altered N5 content.
- N4 notes edited before 01 January 2027 22:45 UTC are overwritten on update; a note edited after that keeps the edit and gets no sentence audio.
- The two-template and converted-note-type cases behave as described in INSTALL.md.

## Device checks to do
On Desktop and AnkiDroid, in airplane mode: front silent; the word plays once on reveal; the sentence plays only when tapped; replay works;
no device TTS. Spot-listen to numbers, dates, names, notes 53, 481, 511, 520 and the overridden notes above.

## Attribution
**VOICEVOX:四国めたん.** Licensing details are in `NOTICE.md`.
