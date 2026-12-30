#!/bin/bash
# Proof P5: Holders on each capture, first from a scratch copy of the plugin that also counts
# pointer-like values below 4 GB (LOW = 0x10000), then from the real plugin.
# usage: tools/low.sh IMAGE...     writes evidence/proofs/low-address.txt
set -euo pipefail
cd "$(dirname "$0")/.."
out=evidence/proofs/low-address.txt; scratch=$(mktemp -d); trap 'rm -rf "$scratch"' EXIT
mkdir -p "$scratch/linux" evidence/proofs
sed 's/^LOW = 1 << 32 .*/LOW = 0x10000/' plugins/linux/telltale.py > "$scratch/linux/telltale.py"
grep -q '^LOW = 0x10000$' "$scratch/linux/telltale.py"
rows() { vol -q -s symbols -p "$1" -f "$2" linux.telltale.Holders 2>&1; }
count() { grep -cE $'\t(COPY|TRACE)\t' <<< "$1" || true; }
{
  echo "Rows Holders printed for each capture. Scratch: LOW = 0x10000. Real: LOW = 1 << 32."
  echo "Full output of both runs for every capture follows the table."
  echo
  printf '%-28s %8s %8s\n' capture scratch real
  for image in "$@"; do
    low=$(rows "$scratch" "$image"); real=$(rows plugins "$image")
    printf '%-28s %8s %8s\n' "$(basename "$image" .elf)" "$(count "$low")" "$(count "$real")"
    printf '\n$ vol -f %s linux.telltale.Holders   (scratch, LOW = 0x10000)\n%s\n' "$image" "$low" \
      >> "$scratch/detail"
    printf '\n$ vol -f %s linux.telltale.Holders   (real plugin)\n%s\n' "$image" "$real" \
      >> "$scratch/detail"
  done
  cat "$scratch/detail"
} > "$out"
echo "wrote $out"
