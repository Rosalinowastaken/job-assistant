#!/usr/bin/env bash
set -euo pipefail

# ============================================================
# AI Job Search - Master Pipeline
# ============================================================
#
# Orchestrates the full job search workflow:
#   1. Search for jobs
#   2. Display found jobs
#   3. Evaluate fit (manual or AI-assisted)
#   4. Generate CV + Cover Letter for selected jobs
#   5. Compile all documents
#   6. Track applications
#
# Usage:
#   bash scripts/pipeline.sh search              # Step 1: Search jobs
#   bash scripts/pipeline.sh search --priority 1 # Search priority 1 only
#   bash scripts/pipeline.sh list                # List found jobs
#   bash scripts/pipeline.sh compile <name>      # Compile specific application
#   bash scripts/pipeline.sh compile-all         # Compile all applications
#   bash scripts/pipeline.sh track add --company X --role Y
#   bash scripts/pipeline.sh track list
#   bash scripts/pipeline.sh track stats
#   bash scripts/pipeline.sh status              # Show project status
#   bash scripts/pipeline.sh help                # Show full help

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

show_status() {
    echo "========================================="
    echo " AI Job Search - Project Status"
    echo "========================================="
    echo ""

    # Applications generated
    cv_count=$(find "$PROJECT_DIR/cv" -name "main_*.tex" ! -name "main_example.tex" 2>/dev/null | wc -l)
    cl_count=$(find "$PROJECT_DIR/cover_letters" -name "cover_*.tex" 2>/dev/null | wc -l)
    echo "  Applications generated: $cv_count CVs, $cl_count cover letters"

    # Tracked applications
    if [ -f "$PROJECT_DIR/job_search_tracker.csv" ]; then
        tracked=$(tail -n +2 "$PROJECT_DIR/job_search_tracker.csv" | grep -c . || true)
        echo "  Tracked applications:   $tracked"
    else
        echo "  Tracked applications:   0"
    fi

    # Found jobs
    if [ -f "$PROJECT_DIR/job_scraper/found_jobs.json" ]; then
        found=$(python3 -c "import json; print(len(json.load(open('job_scraper/found_jobs.json'))))" 2>/dev/null || echo "?")
        echo "  Jobs found:             $found"
    else
        echo "  Jobs found:             0"
    fi

    # Seen jobs
    if [ -f "$PROJECT_DIR/job_scraper/seen_jobs.json" ]; then
        seen=$(python3 -c "import json; print(len(json.load(open('job_scraper/seen_jobs.json')).get('seen_ids',[])))" 2>/dev/null || echo "?")
        echo "  Jobs seen (deduped):    $seen"
    else
        echo "  Jobs seen (deduped):    0"
    fi

    # Compiled PDFs
    cv_pdfs=$(find "$PROJECT_DIR/cv" -name "main_*.pdf" 2>/dev/null | wc -l)
    cl_pdfs=$(find "$PROJECT_DIR/cover_letters" -name "cover_*.pdf" 2>/dev/null | wc -l)
    echo "  Compiled PDFs:          $cv_pdfs CVs, $cl_pdfs cover letters"

    echo ""
    echo "  Key commands:"
    echo "    /apply <job_posting>   - Generate tailored CV + cover letter"
    echo "    /rank <list>           - Batch score job postings"
    echo "    /outcome               - Record application results"
    echo "    /upskill               - Gap analysis"
    echo ""
}

show_help() {
    echo "AI Job Search - Pipeline"
    echo ""
    echo "Usage: $0 <command> [options]"
    echo ""
    echo "Commands:"
    echo "  search [--priority N]     Search for jobs (all priorities or specific)"
    echo "  list-queries              List all search queries"
    echo "  compile <name>            Compile a specific application"
    echo "  compile-all [--verify]    Compile all applications"
    echo "  track <subcommand>        Track applications (add/update/list/stats)"
    echo "  status                    Show project status"
    echo "  help                      Show this help"
    echo ""
    echo "Workflow:"
    echo "  1. $0 search              # Find new job postings"
    echo "  2. /apply <job>            # Evaluate and generate application"
    echo "  3. $0 compile <company>   # Compile LaTeX to PDF"
    echo "  4. $0 track add ...       # Track the application"
    echo "  5. /outcome                # Record result when known"
    echo ""
    echo "AI Commands (run within Claude Code):"
    echo "  /apply <url_or_text>      Full application workflow"
    echo "  /rank <list>              Batch scoring"
    echo "  /upskill                  Learning plan"
    echo "  /expand                   Enrich competencies"
    echo ""
}

# Main
case "${1:-help}" in
    search)
        shift
        python3 "$SCRIPT_DIR/search_jobs.py" "$@"
        ;;
    list-queries)
        python3 "$SCRIPT_DIR/search_jobs.py" --list-queries
        ;;
    compile)
        if [ $# -lt 2 ]; then
            echo "Usage: $0 compile <application_name>"
            echo "Run '$0 compile --list' to see available applications"
            exit 1
        fi
        bash "$SCRIPT_DIR/compile_application.sh" "$2"
        ;;
    compile-all)
        shift
        bash "$SCRIPT_DIR/compile_all.sh" "$@"
        ;;
    track)
        shift
        python3 "$SCRIPT_DIR/track_application.py" "$@"
        ;;
    status)
        show_status
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "Unknown command: $1"
        echo "Run '$0 help' for usage information"
        exit 1
        ;;
esac
