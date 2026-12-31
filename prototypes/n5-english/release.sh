#!/bin/bash
# Usage: bash release.sh OUT.apkg   Rebuild v0.6.0 from base/ v0.5.0 + vocabulary.tsv + audio/ + audio_sentences/ and validate it.
set -e
B=base/ocean-and-ember-jlpt-n5-v0.5.0.apkg; V=base/ocean-and-ember-jlpt-n5-v0.1.apkg
python3 checkpoint.py
if python3 -c "import anki" 2>/dev/null; then
  python3 build_n5.py $B vocabulary.tsv $1; python3 validate.py $1 $B $V base/open-anki-jlpt-n5-deck-v0.3.0.apkg vocabulary.tsv
else
  python3 build_n5_sqlite.py $B vocabulary.tsv $1; python3 validate_sqlite.py $1 $B $V vocabulary.tsv
fi
