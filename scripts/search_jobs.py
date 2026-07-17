#!/usr/bin/env python3
"""
Job Search Automation for Spanish Job Market

Searches multiple job portals via web scraping and saves results
in a structured JSON format for evaluation and application generation.

Usage:
    python scripts/search_jobs.py                    # Run all priority queries
    python scripts/search_jobs.py --priority 1       # Only priority 1 queries
    python scripts/search_jobs.py --query "SOC Analyst Madrid"
    python scripts/search_jobs.py --output job_scraper/found_jobs.json
"""

import json
import sys
import argparse
import hashlib
import re
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import quote_plus

PROJECT_ROOT = Path(__file__).parent.parent
DEFAULT_OUTPUT = PROJECT_ROOT / "job_scraper" / "found_jobs.json"
SEEN_JOBS_FILE = PROJECT_ROOT / "job_scraper" / "seen_jobs.json"
QUERIES_FILE = PROJECT_ROOT / ".claude" / "skills" / "job-scraper" / "search-queries.md"

# Search queries organized by priority
SEARCH_QUERIES = {
    1: [
        {"query": "Junior Ciberseguridad Madrid", "site": "infojobs.net"},
        {"query": "SOC Analyst Madrid OR Remoto", "site": "tecnoempleo.com"},
        {"query": "Beca Ciberseguridad Spain", "site": "linkedin.com/jobs"},
        {"query": "Contrato practicas Ciberseguridad Madrid", "site": "linkedin.com/jobs"},
    ],
    2: [
        {"query": "Junior DevSecOps Madrid", "site": "infojobs.net"},
        {"query": "Security Engineer Junior Madrid OR Remoto", "site": "tecnoempleo.com"},
        {"query": "Wazuh Madrid Spain", "site": "linkedin.com/jobs"},
    ],
    3: [
        {"query": "Junior Full Stack Java Madrid", "site": "infojobs.net"},
        {"query": "Junior Angular Spring Boot Madrid OR Remoto", "site": "tecnoempleo.com"},
    ],
    4: [
        {"query": "Python Ollama OR LLM Madrid", "site": "infojobs.net"},
        {"query": "Junior System Administrator Linux Madrid", "site": "linkedin.com/jobs"},
    ],
}

# Deal-breakers from candidate profile
DEAL_BREAKERS = [
    r"carnet de conducir",
    r"driving license",
    r"permiso de conducir",
    r"relocation",
    r"reubicacion",
]


def generate_job_id(title: str, company: str, url: str = "") -> str:
    """Generate a unique ID for a job posting."""
    raw = f"{title.lower().strip()}|{company.lower().strip()}|{url}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def load_seen_jobs() -> set:
    """Load previously seen job IDs."""
    if SEEN_JOBS_FILE.exists():
        with open(SEEN_JOBS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data.get("seen_ids", []))
    return set()


def save_seen_jobs(seen_ids: set):
    """Save seen job IDs."""
    SEEN_JOBS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SEEN_JOBS_FILE, "w", encoding="utf-8") as f:
        json.dump({"seen_ids": list(seen_ids), "last_updated": datetime.now().isoformat()}, f, indent=2)


def check_deal_breakers(text: str) -> list:
    """Check if job posting contains deal-breakers."""
    found = []
    text_lower = text.lower()
    for pattern in DEAL_BREAKERS:
        if re.search(pattern, text_lower):
            found.append(pattern)
    return found


def build_search_urls(query_data: dict, location: str = "Madrid") -> list:
    """Build search URLs for different portals."""
    urls = []
    query = query_data["query"]
    site = query_data.get("site", "")

    if site:
        # Google site-specific search
        google_query = f'site:{site} {query}'
        urls.append({
            "url": f"https://www.google.com/search?q={quote_plus(google_query)}&tbs=qdr:w2",
            "source": "google",
            "portal": site,
            "query": google_query,
        })

    # Direct portal searches
    portals = {
        "infojobs.net": f"https://www.infojobs.net/ofertas-trabajo/{quote_plus(query)}",
        "linkedin.com/jobs": f"https://www.linkedin.com/jobs/search/?keywords={quote_plus(query)}&location={quote_plus(location)}",
        "tecnoempleo.com": f"https://www.tecnoempleo.com/buscador-empleo/?q={quote_plus(query)}",
        "indeed.es": f"https://es.indeed.com/jobs?q={quote_plus(query)}&l={quote_plus(location)}",
    }

    for portal_key, url in portals.items():
        if not site or portal_key in site:
            urls.append({
                "url": url,
                "source": "direct",
                "portal": portal_key,
                "query": query,
            })

    return urls


def parse_job_from_text(text: str, source_url: str = "") -> dict:
    """Parse a job listing from scraped text. Returns structured data."""
    lines = text.strip().split("\n")
    title = lines[0].strip() if lines else "Unknown Title"
    company = lines[1].strip() if len(lines) > 1 else "Unknown Company"

    # Clean up common prefixes
    company = re.sub(r"^(en|at|@)\s+", "", company, flags=re.IGNORECASE)

    description = "\n".join(lines[2:]).strip() if len(lines) > 2 else ""

    return {
        "title": title,
        "company": company,
        "description": description,
        "source_url": source_url,
        "scraped_at": datetime.now().isoformat(),
    }


def save_results(jobs: list, output_path: Path):
    """Save job results to JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    existing = []
    if output_path.exists():
        with open(output_path, "r", encoding="utf-8") as f:
            existing = json.load(f)

    # Merge, avoiding duplicates by ID
    existing_ids = {j.get("id") for j in existing}
    new_jobs = []
    for job in jobs:
        if job["id"] not in existing_ids:
            new_jobs.append(job)
            existing_ids.add(job["id"])

    all_jobs = existing + new_jobs

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, indent=2, ensure_ascii=False)

    return len(new_jobs)


def main():
    parser = argparse.ArgumentParser(description="Job Search Automation")
    parser.add_argument("--priority", type=int, choices=[1, 2, 3, 4],
                        help="Only run queries for a specific priority level")
    parser.add_argument("--query", type=str, help="Custom search query")
    parser.add_argument("--output", type=str, default=str(DEFAULT_OUTPUT),
                        help="Output file path")
    parser.add_argument("--list-queries", action="store_true",
                        help="List all search queries and exit")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be searched without executing")
    args = parser.parse_args()

    # List queries mode
    if args.list_queries:
        for priority, queries in SEARCH_QUERIES.items():
            print(f"\n=== Priority {priority} ===")
            for q in queries:
                urls = build_search_urls(q)
                print(f"  Query: {q['query']}")
                for u in urls:
                    print(f"    -> {u['url'][:80]}...")
        return

    # Determine which queries to run
    if args.query:
        queries = [{"query": args.query, "site": ""}]
        priority_label = "custom"
    elif args.priority:
        queries = SEARCH_QUERIES.get(args.priority, [])
        priority_label = f"priority-{args.priority}"
    else:
        queries = []
        for p in sorted(SEARCH_QUERIES.keys()):
            queries.extend(SEARCH_QUERIES[p])
        priority_label = "all"

    if not queries:
        print("No queries to run.", file=sys.stderr)
        sys.exit(1)

    # Load seen jobs
    seen_jobs = load_seen_jobs()

    # Build search URLs
    all_searches = []
    for q in queries:
        urls = build_search_urls(q)
        all_searches.extend(urls)

    print(f"Job Search Automation")
    print(f"  Priority: {priority_label}")
    print(f"  Queries: {len(queries)}")
    print(f"  Search URLs generated: {len(all_searches)}")
    print(f"  Previously seen jobs: {len(seen_jobs)}")
    print()

    if args.dry_run:
        print("DRY RUN - Search URLs that would be used:")
        for s in all_searches:
            print(f"  [{s['portal']}] {s['url'][:100]}")
        return

    # Output the search plan as JSON for the AI agent to execute
    search_plan = {
        "generated_at": datetime.now().isoformat(),
        "priority": priority_label,
        "total_queries": len(queries),
        "total_urls": len(all_searches),
        "searches": all_searches,
        "instructions": (
            "Use WebFetch to scrape each URL above. For each job found:\n"
            "1. Extract: title, company, location, description, URL\n"
            "2. Check for deal-breakers (driving license, relocation)\n"
            "3. Skip if already in seen_jobs.json\n"
            "4. Save new jobs to the output file\n"
            "5. Update seen_jobs.json with new IDs"
        ),
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(search_plan, f, indent=2, ensure_ascii=False)

    print(f"Search plan saved to: {output_path}")
    print(f"\nThe AI agent will execute these searches and populate the results.")


if __name__ == "__main__":
    main()
