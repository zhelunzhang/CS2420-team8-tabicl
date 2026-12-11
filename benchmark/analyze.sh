#!/bin/bash
# Build the tables, figures and REPORT.md for one results directory.
# usage: ./analyze.sh results/h200
# The fork's analyze.py fails when all tiers sit in one directory (duplicate workload labels across tiers),
# so each group of tiers is analysed through a temporary directory of symlinks.
set -euo pipefail
FORK_DIR="$(realpath "${FORK_DIR:-$(dirname "$0")/../fork}")"
R="$(realpath "${1:?results directory}")"
source "${VENV:-$FORK_DIR/.venv}/bin/activate"
export PYTHONPATH="$FORK_DIR/src"
for group in "quick" "discovery confirmation" "approx"; do
  name="${group// /_}"
  view="$(mktemp -d)"
  for t in $group; do [ -d "$R/$t" ] && ln -s "$R/$t" "$view/$t"; done
  [ -n "$(ls "$view")" ] || { rmdir "$view"; continue; }
  python "$FORK_DIR/benchmarks/validate_results.py" --results "$view" > "$view/validation.txt" 2>&1 || true
  python "$FORK_DIR/benchmarks/analyze.py" --results "$view" 2>&1 | grep -v "RuntimeWarning\|nanmean" | tail -1
  rm -rf "$R/analysis/$name"; mkdir -p "$R/analysis"
  mv "$view/analysis" "$R/analysis/$name"; mv "$view/validation.txt" "$view/VALIDATION.json" "$R/analysis/$name/" 2>/dev/null || true
  rm -rf "$view"
done
