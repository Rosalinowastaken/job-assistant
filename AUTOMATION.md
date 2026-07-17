# Automation Guide

Quick reference for the AI Job Search automation scripts.

## Quick Start

```bash
# Check project status
bash scripts/pipeline.sh status

# Search for jobs
bash scripts/pipeline.sh search

# Search only priority 1 (cybersecurity/SOC)
bash scripts/pipeline.sh search --priority 1

# Compile a specific application
bash scripts/pipeline.sh compile Baoss

# Compile all applications
bash scripts/pipeline.sh compile-all

# Track an application
bash scripts/pipeline.sh track add --company "Telefonica" --role "SOC Analyst" --status applied

# View tracked applications
bash scripts/pipeline.sh track list

# View statistics
bash scripts/pipeline.sh track stats
```

## Full Workflow

### Step 1: Search for Jobs
```bash
bash scripts/pipeline.sh search
```
Generates a search plan in `job_scraper/found_jobs.json`. The AI agent will then
use WebFetch to scrape the actual listings and populate the results.

### Step 2: Evaluate & Apply (AI-assisted)
Within Claude Code / OpenCode:
```
/apply <job_posting_url_or_text>
```
This will:
- Evaluate fit against your profile
- Generate a tailored CV (`cv/main_<Company>.tex`)
- Generate a tailored cover letter (`cover_letters/cover_<Company>_<Role>.tex`)
- Compile both to PDF
- Verify page counts and ATS compatibility

### Step 3: Compile (if not auto-compiled)
```bash
bash scripts/pipeline.sh compile CompanyName
# or
bash scripts/pipeline.sh compile-all --verify
```

### Step 4: Track the Application
```bash
bash scripts/pipeline.sh track add \
  --company "Company Name" \
  --role "Job Title" \
  --sector "Cybersecurity" \
  --status applied \
  --cv-file "cv/main_Company.tex" \
  --cl-file "cover_letters/cover_Company_Role.tex"
```

### Step 5: Record Outcome
Within Claude Code:
```
/outcome
```

## Scripts Reference

| Script | Purpose |
|--------|---------|
| `scripts/pipeline.sh` | Master orchestration |
| `scripts/search_jobs.py` | Job search automation |
| `scripts/compile_application.sh` | Compile single application |
| `scripts/compile_all.sh` | Batch compile all |
| `scripts/track_application.py` | Application tracker |

## AI Commands (run in Claude Code / OpenCode)

| Command | Purpose |
|---------|---------|
| `/apply <posting>` | Full application workflow |
| `/rank <list>` | Batch score job postings |
| `/upskill` | Gap analysis + learning plan |
| `/expand` | Enrich competencies from docs |
| `/setup` | Re-run onboarding |
| `/outcome` | Record application result |
| `/reset` | Reset candidate profile |

## Tracker Statuses

`found` -> `evaluated` -> `applying` -> `applied` -> `interview` -> `offer`
                                              |-> `rejected`
                                              |-> `no_response`
                                              |-> `withdrawn`

## File Locations

- `cv/main_*.tex` - Tailored CV source files
- `cv/main_*.pdf` - Compiled CVs
- `cover_letters/cover_*.tex` - Cover letter source files
- `cover_letters/cover_*.pdf` - Compiled cover letters
- `job_search_tracker.csv` - Application tracking
- `job_scraper/found_jobs.json` - Search results
- `job_scraper/seen_jobs.json` - Deduplication state
- `scripts/.compile_logs/` - Build logs
