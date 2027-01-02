#!/bin/bash
# Usage: bash milestone_qa.sh REVIEWED_COUNT OUTDIR   (static check, HANDOFF, cumulative ZIP)
set -e
python3 finish.py
python3 checkpoint.py "$2/Ocean_Ember_N4_v0_4_0_QA_${1}_Checkpoint.zip"
