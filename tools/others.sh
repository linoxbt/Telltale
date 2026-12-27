#!/bin/bash
# What Volatility's own plugins say about the same process. usage: tools/others.sh CASE IMAGE PID
set -euo pipefail
cd "$(dirname "$0")/.."
out=evidence/$1/other-plugins.txt; : > "$out"
for plugin in "linux.malware.malfind.Malfind --pid $3" "linux.ptrace.Ptrace" \
  "linux.lsof.Lsof --pid $3"; do
  echo "\$ vol -f $2 $plugin" >> "$out"
  vol -q -s symbols -f "$2" $plugin >> "$out" 2>&1
  echo >> "$out"
done
