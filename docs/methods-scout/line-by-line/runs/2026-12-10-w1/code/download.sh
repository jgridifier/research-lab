#!/usr/bin/env bash
# Fetch the SEC Financial Statement & Notes monthly files used by W1 (not committed: ~90 MB zipped each).
# SEC fair-access policy requires a descriptive User-Agent "Name email"; set SEC_UA to your own.
set -euo pipefail
DATA=${1:-./data}; UA=${SEC_UA:-"Your Name your.email@example.com"}
mkdir -p "$DATA"
for m in 2026_08 2026_09 2026_10; do
  curl -sf -A "$UA" -o "$DATA/${m}_notes.zip" "https://www.sec.gov/files/dera/data/financial-statement-notes-data-sets/${m}_notes.zip"
  mkdir -p "$DATA/$m" && unzip -o -q "$DATA/${m}_notes.zip" sub.tsv cal.tsv num.tsv -d "$DATA/$m"
done
echo "done; now: python w1.py $DATA ./outputs"
