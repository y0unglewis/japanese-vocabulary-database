# Handoff: N5 v0.6.0 example-sentence audio

State: sentence audio 718/718, 718 referenced in vocabulary.tsv. Vocabulary audio 718/718 (frozen). Next: v0.6.0 built and validated; open: human listening check and playback test on Anki Desktop / AnkiDroid
Voice: 四国めたん ノーマル (VOICEVOX core 0.17.2 / 0.vvm 0.17.1). Credit required when sharing: VOICEVOX:四国めたん

## Workflow (Linux or Windows, x64)
1. `python setup_tts.py`  2. `python gen_sentences.py` (resumes)  3. `python gen_sentences.py --finalize`
4. `pip install anki==26.11`, then `bash release.sh ocean-and-ember-jlpt-n5-v0.6.0.apkg`
Readings: sentence_readings.tsv (reviewed by the AI from engine output), fixes in sentence_overrides.tsv (synthesis only).
Do not edit accepted vocabulary or example content. No N4, no redesign. Not done: human listening check.
