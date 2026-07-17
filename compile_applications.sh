#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# Legacy compile script (updated with correct paths)
# For new usage, prefer: bash scripts/pipeline.sh compile-all
# ============================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CV_DIR="$SCRIPT_DIR/cv"
CL_DIR="$SCRIPT_DIR/cover_letters"

echo "Compiling all CVs..."
cd "$CV_DIR"
for file in main_*.tex; do
    [ -f "$file" ] || continue
    echo "  lualatex $file"
    lualatex -interaction=nonstopmode "$file" >/dev/null 2>&1 || {
        echo "  FAILED: $file"
        exit 1
    }
done

echo "Compiling all cover letters..."
cd "$CL_DIR"
for file in cover_*.tex; do
    [ -f "$file" ] || continue
    echo "  xelatex $file"
    xelatex -interaction=nonstopmode "$file" >/dev/null 2>&1 || {
        echo "  FAILED: $file"
        exit 1
    }
done

echo "Verifying page counts..."
echo ""
for pdf in "$CV_DIR"/main_*.pdf; do
    [ -f "$pdf" ] || continue
    name=$(basename "$pdf")
    pages=$(pdfinfo "$pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "?")
    echo "  $name: $pages pages"
done

for pdf in "$CL_DIR"/cover_*.pdf; do
    [ -f "$pdf" ] || continue
    name=$(basename "$pdf")
    pages=$(pdfinfo "$pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "?")
    echo "  $name: $pages pages"
done

echo ""
echo "Done."
