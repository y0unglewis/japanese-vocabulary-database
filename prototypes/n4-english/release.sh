#!/bin/bash
# Usage: bash release.sh [OUT.apkg]   Rebuild from base/ + vocabulary.tsv, validate, compare with the shipped release.
set -e
OUT=${1:-rebuild.apkg}
python3 reports.py
python3 build.py "$OUT"
python3 validate.py "$OUT"
python3 fingerprint.py "$OUT" "$(python3 -c "import json;print(json.load(open('config.json'))['output_apkg'])")"
echo "content identical to the shipped release"
