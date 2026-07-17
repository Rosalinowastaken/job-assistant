#!/usr/bin/env bash
set -euo pipefail

# Batch compile ALL applications (CVs + Cover Letters)
#
# Usage:
#   bash scripts/compile_all.sh           # Compile all
#   bash scripts/compile_all.sh --verify  # Compile + verify page counts

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CV_DIR="$PROJECT_DIR/cv"
CL_DIR="$PROJECT_DIR/cover_letters"
LOG_DIR="$PROJECT_DIR/scripts/.compile_logs"

mkdir -p "$LOG_DIR"

VERIFY=false
if [ "${1:-}" = "--verify" ]; then
    VERIFY=true
fi

ERRORS=0
SUCCESS=0

echo "========================================="
echo " Batch Compile - All Applications"
echo "========================================="
echo ""

# Find all CV tex files
for cv_file in "$CV_DIR"/main_*.tex; do
    [ -f "$cv_file" ] || continue

    name=$(basename "$cv_file" .tex | sed 's/main_//')
    echo "--- $name ---"

    # Compile CV
    echo "  CV: lualatex main_${name}.tex"
    cd "$CV_DIR"
    if lualatex -interaction=nonstopmode "main_${name}.tex" > "$LOG_DIR/cv_${name}.log" 2>&1; then
        pages=$(pdfinfo "main_${name}.pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "?")
        if [ "$pages" = "2" ]; then
            echo "    OK ($pages pages)"
            ((SUCCESS++))
        else
            echo "    WARN (expected 2, got $pages)"
            ((SUCCESS++))
        fi
    else
        echo "    FAILED"
        ((ERRORS++))
    fi

    # Find and compile matching cover letter
    cl_file=$(find "$CL_DIR" -name "cover_${name}_*.tex" -print -quit 2>/dev/null || true)
    if [ -n "$cl_file" ] && [ -f "$cl_file" ]; then
        cl_basename=$(basename "$cl_file" .tex)
        echo "  CL:  xelatex ${cl_basename}.tex"
        cd "$CL_DIR"
        if xelatex -interaction=nonstopmode "${cl_basename}.tex" > "$LOG_DIR/cl_${name}.log" 2>&1; then
            pages=$(pdfinfo "${cl_basename}.pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "?")
            if [ "$pages" = "1" ]; then
                echo "    OK ($pages page)"
                ((SUCCESS++))
            else
                echo "    WARN (expected 1, got $pages)"
                ((SUCCESS++))
            fi
        else
            echo "    FAILED"
            ((ERRORS++))
        fi
    else
        echo "  CL:  (not found)"
    fi
    echo ""
done

# Verify mode
if [ "$VERIFY" = true ]; then
    echo "========================================="
    echo " PDF Verification"
    echo "========================================="
    echo ""

    for cv_pdf in "$CV_DIR"/main_*.pdf; do
        [ -f "$cv_pdf" ] || continue
        name=$(basename "$cv_pdf" .pdf)
        if command -v pdftotext &>/dev/null; then
            text=$(pdftotext -layout "$cv_pdf" - 2>/dev/null | head -5)
            if [ -n "$text" ]; then
                echo "  $name: text layer OK"
            else
                echo "  $name: text layer EMPTY"
            fi
        else
            echo "  $name: pdftotext not available, skipping text check"
        fi
    done

    for cl_pdf in "$CL_DIR"/cover_*.pdf; do
        [ -f "$cl_pdf" ] || continue
        name=$(basename "$cl_pdf" .pdf)
        if command -v pdftotext &>/dev/null; then
            text=$(pdftotext -layout "$cl_pdf" - 2>/dev/null | head -5)
            if [ -n "$text" ]; then
                echo "  $name: text layer OK"
            else
                echo "  $name: text layer EMPTY"
            fi
        else
            echo "  $name: pdftotext not available, skipping text check"
        fi
    done
    echo ""
fi

echo "========================================="
echo " Results: $SUCCESS OK, $ERRORS failed"
echo "========================================="

exit $ERRORS
