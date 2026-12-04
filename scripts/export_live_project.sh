#!/usr/bin/env bash
# Run on the original mainnode. Read-only export; no service changes.
set -euo pipefail
BASE="$HOME/campusgpt"
DEST="$HOME/campusgpt-live-export.tar.gz"
cd "$BASE"
# Explicit allowlist; no home directory, credentials, runtime logs or model weights.
find rag web scripts benchmarks documents -type f \( -name '*.py' -o -name '*.sh' -o -name '*.html' -o -name '*.css' -o -name '*.js' -o -name '*.txt' \) ! -path '*/__pycache__/*' ! -iname '*secret*' ! -iname '*password*' -print0 | tar --null -T - -czf "$DEST"
echo "Exported source and documents: $DEST"
echo 'Review all files for personal or confidential material before public upload.'
