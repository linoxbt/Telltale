#!/bin/bash
# Rerun every check in evidence/checks.tsv, then rebuild README.md.
# Keeps going after a failure, so the score shows it.
set -uo pipefail
cd "$(dirname "$0")/.."
failed=0
while IFS=$'\t' read -r case image plugin expect; do
  case "$case" in ""|\#*) continue ;; esac
  python tools/record.py "$case" "$image" "$plugin" "$expect" || failed=1
done < evidence/checks.tsv
python tools/scorecard.py
exit $failed
