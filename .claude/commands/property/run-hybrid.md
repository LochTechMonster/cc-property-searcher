---
description: Hybrid pipeline - Python for bulk ops, Claude for bot bypass and vision analysis
---

# Run Hybrid Pipeline

Efficient mix: Python handles bulk operations, Claude handles what requires AI:
- **Python**: Email fetch, domain.com.au scraping, image downloads
- **Claude**: Realestate.com.au (Playwright bypass), property analysis (vision)

## Arguments

$ARGUMENTS

- No args → Last 7 days
- `--days N` → Look back N days

## Workflow

### Phase 1: Bulk Fetch & Scrape (Python)

Run domain pipeline and capture realestate URLs for Claude:

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.output import list_unanalyzed
from scripts.config import Config

config = Config()
scraped, realestate_urls = run_domain_pipeline(config=config, days=7)

print('=== REALESTATE_URLS_FOR_CLAUDE ===')
for url in realestate_urls:
    print(url)
print('=== END_REALESTATE_URLS ===')

print()
unanalyzed = list_unanalyzed()
print('=== UNANALYZED_PROPERTIES ===')
for path in unanalyzed:
    print(path)
print('=== END_UNANALYZED ===')
"
```

**Parse the output:**
- Extract URLs between `REALESTATE_URLS_FOR_CLAUDE` markers
- Extract paths between `UNANALYZED_PROPERTIES` markers

### Phase 2: Scrape Realestate.com.au (Claude + Playwright)

For each realestate.com.au URL from Phase 1, run the Playwright workflow:

```
For each URL:
  1. mcp__playwright__browser_navigate to URL
  2. mcp__playwright__browser_snapshot to extract data
  3. Click "Show more" on features if present
  4. mcp__playwright__browser_evaluate to get image URLs (with filtering)
  5. mcp__playwright__browser_close
  6. Download images with Python (batch)
  7. Write metadata.json
```

**Batch image download** using existing output module:

```bash
.venv/bin/python3 -c "
from scripts.output import save_images
from pathlib import Path

image_urls = [
    # paste extracted URLs here
]

property_dir = Path('output/<Suburb>/<property-id>')
saved = save_images(image_urls, property_dir)
print(f'Downloaded {len(saved)} images')
"
```

### Phase 3: Analyze All Unanalyzed (Claude Vision)

For each unanalyzed property path from Phase 1, spawn analyzer:

```
Agent: property-analyzer
prompt: Analyze the property at <path>
```

Run analyzers **in parallel** using background agents for efficiency:

```
For each unanalyzed path:
  Agent (run_in_background: true):
    subagent_type: property-analyzer
    prompt: Analyze property at <path>
```

Wait for all to complete, then gather results.

### Phase 4: Compile Report

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.summary
```

## Efficiency Comparison

| Task | Full Claude | Hybrid |
|------|-------------|--------|
| Fetch emails | Python | Python |
| Scrape domain.com.au | Python | Python (batch) |
| Scrape realestate.com.au | Playwright MCP | Playwright MCP |
| Download images | Sequential | **Parallel (5 threads)** |
| Analyze properties | Sequential agents | **Parallel agents** |

## Example Output

```
/property:run-hybrid --days 7

=== Phase 1: Bulk Operations (Python) ===
Fetching emails... 8 URLs found
  - domain.com.au: 5
  - realestate.com.au: 3

Scraping domain.com.au (batch)...
  [1/5] ✓ 123 Main St, Mascot
  [2/5] ✓ 456 Park Ave, Hurstville
  ...

=== Phase 2: Realestate.com.au (Playwright) ===
  [1/3] Navigating to realestate.com.au/property-...
        ✓ Extracted: 789 King St, Rockdale (7 images)
  [2/3] ...

=== Phase 3: Analysis (Parallel) ===
Spawning 8 analyzers in background...
  ✓ Mascot/12345: 78/100
  ✓ Hurstville/67890: 85/100
  ✓ Rockdale/11111: 62/100
  ...

=== Results ===
# Pipeline Report - 2026-03-08

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 85 | 456 Park Ave, Hurstville | $1.1M | 3 | 2 |
| 78 | 123 Main St, Mascot | $950K | 2 | 2 |
| 62 | 789 King St, Rockdale | $820K | 2 | 1 |
```

## When to Use

- **`/property:run-pipeline`** - Full Claude control, step-by-step visibility
- **`/property:run-hybrid`** - Maximum efficiency, batch operations
