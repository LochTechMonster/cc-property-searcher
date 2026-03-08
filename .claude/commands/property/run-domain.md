---
description: Fast domain.com.au-only pipeline - Python scraping, Claude vision analysis
---

# Run Domain Pipeline

Fast pipeline for domain.com.au properties:
- **Python**: Email fetch + scraping (uses existing `scripts/` modules)
- **Claude**: Vision analysis (uses `property-analyzer` agent)

## Arguments

$ARGUMENTS

- No args → Last 7 days, with analysis
- `--days N` → Look back N days
- `--no-analyze` → Skip Claude analysis (scrape only)

## Workflow

### Phase 1: Fetch & Scrape (Python)

Run the domain pipeline script:

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config
config = Config()
scraped, skipped = run_domain_pipeline(config=config, days=7)
"
```

Or for CLI with options:

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config
config = Config()
scraped, skipped = run_domain_pipeline(config=config, days=7, verbose=True)
"
```

### Phase 2: Identify Unanalyzed Properties

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.output import list_unanalyzed
unanalyzed = list_unanalyzed()
print(f'Unanalyzed properties: {len(unanalyzed)}')
for path in unanalyzed:
    print(f'  {path}')
"
```

### Phase 3: Analyze (Claude Vision)

**Runs by default. Skip with `--no-analyze` flag.**

For each unanalyzed property, spawn the `property-analyzer` agent:

```
Agent (run_in_background: true):
  subagent_type: property-analyzer
  prompt: Analyze the property at <path>
```

Spawn multiple analyzers in parallel for efficiency. Wait for all to complete.

### Phase 4: Report Results

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.summary
```

## Example

```
/property:run-domain --days 7

=== Fetching emails ===
Found 5 domain.com.au URLs
  (Skipping 3 realestate.com.au - use /property:run-hybrid)

=== Scraping 5 properties ===
[1/5] https://www.domain.com.au/123-main-st...
  ✓ Saved: output/Mascot/12345678/
[2/5] https://www.domain.com.au/456-park-ave...
  ✓ Saved: output/Hurstville/87654321/
...

=== Analyzing (parallel) ===
Spawning 5 property-analyzer agents...
  ✓ Mascot/12345678: 78/100
  ✓ Hurstville/87654321: 85/100
...

# Results - 2026-03-08

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 85 | 456 Park Ave, Hurstville | $1.1M | 3 | 2 |
| 78 | 123 Main St, Mascot | $950K | 2 | 2 |
```

## Notes

- Uses existing `scripts/` Python modules - no duplicated logic
- `scripts.pipeline.run_domain_pipeline` handles fetch + scrape
- `scripts.output.list_unanalyzed` finds properties needing analysis
- `scripts.summary` generates the results report
- Claude `property-analyzer` agent does vision analysis
- Realestate.com.au URLs are skipped (use `/property:run-hybrid`)
