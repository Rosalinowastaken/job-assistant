#!/usr/bin/env bash
set -euo pipefail

# Compile a single application (CV + Cover Letter)
#
# Usage:
#   bash scripts/compile_application.sh Baoss
#   bash scripts/compile_application.sh "Grupo_Hasten"
#   bash scripts/compile_application.sh --list

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CV_DIR="$PROJECT_DIR/cv"
CL_DIR="$PROJECT_DIR/cover_letters"
LOG_DIR="$PROJECT_DIR/scripts/.compile_logs"

mkdir -p "$LOG_DIR"

list_applications() {
    echo "Available applications:"
    echo ""
    for f in "$CV_DIR"/main_*.tex; do
        [ -f "$f" ] || continue
        basename "$f" .tex | sed 's/main_//' | while read -r name; do
            cl_file=$(find "$CL_DIR" -name "cover_${name}_*.tex" -print -quit 2>/dev/null || true)
            if [ -n "$cl_file" ]; then
                cl_name=$(basename "$cl_file" .tex)
                echo "  $name"
                echo "    CV:     cv/main_${name}.tex"
                echo "    Cover:  cover_letters/${cl_name}.tex"
            else
                echo "  $name (cover letter not found)"
                echo "    CV:     cv/main_${name}.tex"
            fi
            echo ""
        done
    done
}

compile_cv() {
    local name="$1"
    local tex_file="$CV_DIR/main_${name}.tex"

    if [ ! -f "$tex_file" ]; then
        echo "ERROR: CV file not found: $tex_file"
        return 1
    fi

    echo "Compiling CV: main_${name}.tex"
    cd "$CV_DIR"
    if lualatex -interaction=nonstopmode "main_${name}.tex" > "$LOG_DIR/cv_${name}.log" 2>&1; then
        # Check page count
        local pages
        pages=$(pdfinfo "main_${name}.pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "unknown")
        if [ "$pages" = "2" ]; then
            echo "  OK - $pages pages"
        elif [ "$pages" = "unknown" ]; then
            echo "  WARN - Could not determine page count (pdfinfo not available)"
        else
            echo "  WARN - Expected 2 pages, got $pages"
        fi
        return 0
    else
        echo "  FAILED - See log: $LOG_DIR/cv_${name}.log"
        tail -20 "$LOG_DIR/cv_${name}.log"
        return 1
    fi
}

compile_cover_letter() {
    local name="$1"
    local cl_file

    cl_file=$(find "$CL_DIR" -name "cover_${name}_*.tex" -print -quit 2>/dev/null || true)

    if [ -z "$cl_file" ] || [ ! -f "$cl_file" ]; then
        echo "WARN: Cover letter not found for: $name"
        return 0
    fi

    local cl_basename
    cl_basename=$(basename "$cl_file" .tex)

    echo "Compiling Cover Letter: ${cl_basename}.tex"
    cd "$CL_DIR"
    if xelatex -interaction=nonstopmode "${cl_basename}.tex" > "$LOG_DIR/cl_${name}.log" 2>&1; then
        local pages
        pages=$(pdfinfo "${cl_basename}.pdf" 2>/dev/null | grep "^Pages:" | awk '{print $2}' || echo "unknown")
        if [ "$pages" = "1" ]; then
            echo "  OK - $pages page"
        elif [ "$pages" = "unknown" ]; then
            echo "  WARN - Could not determine page count"
        else
            echo "  WARN - Expected 1 page, got $pages"
        fi
        return 0
    else
        echo "  FAILED - See log: $LOG_DIR/cl_${name}.log"
        tail -20 "$LOG_DIR/cl_${name}.log"
        return 1
    fi
}

verify_pdf() {
    local pdf_file="$1"
    local expected_pages="$2"
    local label="$3"

    if [ ! -f "$pdf_file" ]; then
        echo "  VERIFY FAIL - PDF not found: $pdf_file"
        return 1
    fi

    if command -v pdftotext &>/dev/null; then
        local text
        text=$(pdftotext -layout "$pdf_file" - 2>/dev/null || true)
        if [ -n "$text" ]; then
            echo "  VERIFY OK - $label text layer parses correctly"
        else
            echo "  VERIFY WARN - $label text layer empty or unreadable"
        fi
    fi
}

# Main
if [ "${1:-}" = "--list" ] || [ "${1:-}" = "-l" ]; then
    list_applications
    exit 0
fi

if [ $# -lt 1 ]; then
    echo "Usage: $0 <application_name> | --list"
    echo ""
    echo "Examples:"
    echo "  $0 Baoss"
    echo "  $0 UST"
    echo "  $0 --list"
    exit 1
fi

NAME="$1"
ERRORS=0

echo "========================================="
echo " Compiling: $NAME"
echo "========================================="
echo ""

compile_cv "$NAME" || ((ERRORS++))
echo ""
compile_cover_letter "$NAME" || ((ERRORS++))
echo ""

# Verify PDFs
CV_PDF="$CV_DIR/main_${NAME}.pdf"
if [ -f "$CV_PDF" ]; then
    verify_pdf "$CV_PDF" 2 "CV"
fi

CL_PDF=$(find "$CL_DIR" -name "cover_${NAME}_*.pdf" -print -quit 2>/dev/null || true)
if [ -n "$CL_PDF" ] && [ -f "$CL_PDF" ]; then
    verify_pdf "$CL_PDF" 1 "Cover Letter"
fi

echo ""
echo "========================================="
if [ $ERRORS -eq 0 ]; then
    echo " SUCCESS - All documents compiled"
else
    echo " COMPLETED with $ERRORS error(s)"
fi
echo "========================================="

exit $ERRORS
