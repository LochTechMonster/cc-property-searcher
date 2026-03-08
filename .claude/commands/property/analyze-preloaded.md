---
description: Analyze pre-scraped properties - run Python first, then Claude vision analysis
---

# Analyze Preloaded Properties

Two-phase workflow: You run Python CLI to scrape, then invoke this command for Claude to analyze.

## Phase 1: You Run Python (Terminal)

Run these commands in your terminal before invoking Claude:

```bash
cd /Users/bytedance/dev/property
source .venv/bin/activate

# Fetch and scrape domain.com.au properties (fast)
python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config
scraped, skipped = run_domain_pipeline(Config(), days=7)
print(f'Scraped: {len(scraped)}, Skipped realestate: {len(skipped)}')
"

# List what needs analysis
python -c "
from scripts.output import list_unanalyzed
paths = list_unanalyzed()
print(f'{len(paths)} properties need analysis:')
for p in paths: print(f'  {p}')
"
```

## Phase 2: Invoke This Command

Once scraping is done, come back to Claude and run:

```
/property:analyze-preloaded
```

## Arguments

$ARGUMENTS

- No args → Analyze all unanalyzed properties
- `--limit N` → Only analyze first N properties
- `--path <path>` → Analyze specific property

## Workflow (Claude)

### Step 1: Find Unanalyzed Properties

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -c "
from scripts.output import list_unanalyzed
paths = list_unanalyzed()
print(f'UNANALYZED_COUNT:{len(paths)}')
for p in paths:
    print(f'PATH:{p}')
"
```

Parse the output to get list of paths.

### Step 2: Spawn Parallel Analyzers

For each unanalyzed property path, spawn a background analyzer:

```
Agent (run_in_background: true):
  subagent_type: property-analyzer
  prompt: Analyze the property at <path>
```

Spawn ALL analyzers in parallel (one Agent tool call per property, all in the same message).

### Step 3: Wait and Collect Results

Wait for all background agents to complete. As each finishes, note:
- Property address
- Score
- Key highlights

### Step 4: Generate Summary

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.summary
```

### Step 5: Report to User

Present results as a ranked table:

| Score | Address | Price | Key Insight |
|-------|---------|-------|-------------|
| 85 | 123 Main St, Mascot | $950K | Great size, near station |
| 72 | 456 Park Ave | $1.1M | Good layout, dated kitchen |

## Full Terminal Script

Copy-paste this entire block to preload everything:

```bash
#!/bin/bash
cd /Users/bytedance/dev/property
source .venv/bin/activate

echo "=== Fetching and Scraping ==="
python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config
scraped, skipped = run_domain_pipeline(Config(), days=7, verbose=True)
print()
print(f'✓ Scraped {len(scraped)} domain.com.au properties')
if skipped:
    print(f'⚠ Skipped {len(skipped)} realestate.com.au URLs (need Playwright)')
"

echo ""
echo "=== Properties Ready for Analysis ==="
python -c "
from scripts.output import list_unanalyzed
paths = list_unanalyzed()
print(f'{len(paths)} properties need Claude analysis:')
for p in sorted(paths)[-10:]:
    print(f'  {p}')
if len(paths) > 10:
    print(f'  ... and {len(paths)-10} more')
"

echo ""
echo "=== Next Step ==="
echo "Run in Claude Code: /property:analyze-preloaded"
```

## Example Session

**Terminal:**
```
$ ./preload.sh
=== Fetching and Scraping ===
=== Fetching emails ===
Found 8 domain.com.au URLs
  (Skipping 3 realestate.com.au - use /property:run-hybrid)

=== Scraping 8 properties ===
[1/8] https://www.domain.com.au/1-123-main...
  ✓ Saved: output/mascot/2020631440/
...

✓ Scraped 8 domain.com.au properties
⚠ Skipped 3 realestate.com.au URLs (need Playwright)

=== Properties Ready for Analysis ===
8 properties need Claude analysis:
  output/hurstville/2020631440
  output/mascot/2020594744
  ...

=== Next Step ===
Run in Claude Code: /property:analyze-preloaded
```

**Claude Code:**
```
> /property:analyze-preloaded

Found 8 unanalyzed properties. Spawning analyzers...

  ✓ hurstville/2020631440: 74/100
  ✓ mascot/2020594744: 68/100
  ✓ rockdale/2020663750: 72/100
  ...

# Results

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 74 | 608/1b Pearl St, Hurstville | $780-830K | 2 | 2 |
| 72 | High Level/395 Princes Hwy | $735K | 2 | 2 |
...
```

## Benefits

- **Speed**: Python scraping runs at full speed without Claude overhead
- **Cost**: Only pay for Claude tokens during analysis phase
- **Control**: You decide when to scrape vs analyze
- **Resumable**: If analysis is interrupted, just re-run - already-analyzed properties are skipped
