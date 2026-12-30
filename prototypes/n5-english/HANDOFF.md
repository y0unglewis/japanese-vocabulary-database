# Handoff: N5 v0.5.0 vocabulary audio

State: 718/718 audio files generated, 718 referenced in vocabulary.tsv. Next: v0.5.0 released; nothing pending (human listening check optional)
Voice: 四国めたん ノーマル (VOICEVOX core 0.17.2 / 0.vvm 0.17.1). Credit required when sharing: VOICEVOX:四国めたん

## Workflow (Windows or Linux, x64)
1. `python setup_tts.py`  2. `python gen_audio.py` (resumes)  3. `python gen_audio.py --finalize`
4. `pip install anki==26.11`, then `bash release.sh ocean-and-ember-jlpt-n5-v0.5.0.apkg`
   (on Windows without bash, run the python commands inside release.sh one by one).
Linguistic content is accepted: do not edit it (checkpoint.py enforces this). No example-sentence audio, no N4, no redesign.
Open: 3 Sino-Vietnamese review items (review_queue.tsv); a human listening check (see validation-report.md).
