# Provenance and attribution
- N4 source: `open-anki-jlpt-n4-deck-v0.3.0.apkg`, supplied by the owner. SHA-256 78a14bedf9a7cb195c6138b63b3b9e10442cc25460dcc260614b537c94d88fb4
  (matches the v0.3.0 release file of jamsinclair/open-anki-jlpt-decks downloaded in the N5 v0.1 session).
- Vocabulary: Open Anki JLPT Decks by Jamie Sinclair, MIT, https://github.com/jamsinclair/open-anki-jlpt-decks, from Jonathan Waller's JLPT lists.
- Design: Ocean & Ember, https://github.com/y0unglewis/japanese-vocabulary-database (templates/anki/ocean-and-ember), via N5 v0.6.0.
- ref_n5/: accepted N5 v0.6.0 package (audio: VOICEVOX:四国めたん), original N5 source, vocabulary table, and dictionary inputs:
  hanviet.csv (github.com/ph0ngp/hanviet-pinyin-wordlist @ b9923df9, MIT), thieuchuu.tab (github.com/catusf/tudien @ a7dd918e, CC0 per
  OpenCidian's record; contains Vietnamese definitions, build input only), JPShinjitaiCharacters.txt (github.com/BYVoid/OpenCC @ 27a96158, Apache-2.0).

## Vocabulary audio (v0.5.0)
- Credit required when using or sharing: **VOICEVOX:四国めたん**. It is also in the deck description.
- Generated offline with VOICEVOX Core 0.17.2, voice model 0.vvm 0.17.1, speaker 四国めたん ノーマル (style 2).
- VOICEVOX voice model and ONNX Runtime terms allow commercial and non-commercial use; generated audio follows the voice library terms, and anyone you allow to use it
  must be bound by the same condition. Character/voice terms: https://zunko.jp/con_ongen_kiyaku.html
- Terms texts: TERMS.txt in github.com/VOICEVOX/voicevox_vvm (0.17.1) and in the voicevox_onnxruntime 1.17.3 archive. Text analysis: Open JTalk dictionary 1.11 (see its COPYING).
- MP3 encoding: lameenc 1.9.0. The TTS engine and model files are not included in this checkpoint; setup_tts.py downloads them with pinned SHA-256.

## Sentence audio (v0.6.0)
- Credit: **VOICEVOX:四国めたん**. Same engine, voice model, speaker and terms as the vocabulary audio above.
