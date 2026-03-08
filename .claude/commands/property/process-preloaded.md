---
description: Process preloaded data - scrape pending realestate URLs, then analyze all
---

# Process Preloaded Properties

Continues from `./preload.sh`: scrapes pending realestate.com.au URLs with Playwright, then analyzes all unanalyzed properties.

## Prerequisites

Run `./preload.sh` first in your terminal:
```bash
./preload.sh --days 7
```

This creates:
- Scraped domain.com.au properties in `output/`
- `pending_realestate.json` with URLs for Claude to scrape

## Arguments

$ARGUMENTS

- No args → Process all pending + analyze all unanalyzed
- `--skip-scrape` → Skip realestate scraping, just analyze
- `--skip-analyze` → Skip analysis, just scrape realestate

## Workflow

### Step 1: Check for Pending Realestate URLs

```bash
cd /Users/bytedance/dev/property && cat pending_realestate.json 2>/dev/null || echo "[]"
```

Parse the JSON array of URLs. If empty or file doesn't exist, skip to Step 3.

### Step 2: Scrape Realestate.com.au (Playwright)

For each URL in `pending_realestate.json`:

1. Follow the `/property:scrape-realestate` workflow:
   - `mcp__playwright__browser_navigate` to URL
   - `mcp__playwright__browser_snapshot` to extract data
   - Click "Show more" on features if present
   - `mcp__playwright__browser_evaluate` to get filtered image URLs
   - `mcp__playwright__browser_close`
   - Download images with Python
   - Write metadata.json

2. After ALL URLs are scraped, delete the pending file:
```bash
rm -f /Users/bytedance/dev/property/pending_realestate.json
```

### Step 3: Find Unanalyzed Properties

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.output import list_unanalyzed
paths = list_unanalyzed()
print(f'UNANALYZED_COUNT:{len(paths)}')
for p in paths:
    print(f'PATH:{p}')
"
```

### Step 4: Spawn Parallel Analyzers

For each unanalyzed property path, spawn a background analyzer:

```
Agent (run_in_background: true):
  subagent_type: property-analyzer
  prompt: Analyze the property at <path>
```

Spawn ALL analyzers in the same message for parallel execution.

### Step 5: Wait and Collect Results

Wait for all background agents to complete. Track:
- Property address
- Score
- Any errors

### Step 6: Generate Summary

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.summary
```

### Step 7: Report Results

Present as ranked table:

| Score | Address | Price | Source |
|-------|---------|-------|--------|
| 85 | 123 Main St, Mascot | $950K | domain |
| 78 | 456 Park Ave, Hurstville | $1.1M | realestate |

## Example Session

**Terminal:**
```bash
$ ./preload.sh --days 7
=== Property Preloader ===
Looking back 7 days...

=== Fetching emails ===
Found 5 domain.com.au URLs
  (Skipping 3 realestate.com.au - use /property:run-hybrid)

=== Scraping 5 properties ===
[1/5] ✓ Saved: output/mascot/2020631440/
...

✓ Scraped 5 domain.com.au properties
✓ Saved 3 realestate.com.au URLs to pending_realestate.json

=== Next Step ===
Run in Claude Code:
  /property:process-preloaded
```

**Claude Code:**
```
> /property:process-preloaded

=== Phase 1: Scraping Realestate.com.au ===
Found 3 pending URLs in pending_realestate.json

[1/3] https://www.realestate.com.au/property-...
  Navigating... extracting... downloading images...
  ✓ Saved: output/rockdale/150071168/

[2/3] https://www.realestate.com.au/property-...
  ✓ Saved: output/zetland/150234567/

[3/3] https://www.realestate.com.au/property-...
  ✓ Saved: output/waterloo/150345678/

Cleared pending_realestate.json

=== Phase 2: Analyzing All Properties ===
Found 8 unanalyzed properties. Spawning analyzers...

  ✓ mascot/2020631440: 78/100
  ✓ hurstville/2020594744: 74/100
  ✓ rockdale/150071168: 72/100
  ...

=== Results ===

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 78 | 123 Main St, Mascot | $950K | 2 | 2 |
| 74 | 456 Park Ave, Hurstville | $780K | 2 | 2 |
| 72 | 789 King St, Rockdale | $820K | 2 | 1 |
...
```

## Benefits

- **Maximum efficiency**: Python does all it can, Claude only does what requires AI
- **Single command**: One command in Claude Code handles everything
- **Resumable**: If interrupted, re-run and it continues from where it left off
- **Cost effective**: Minimizes Claude API usage
