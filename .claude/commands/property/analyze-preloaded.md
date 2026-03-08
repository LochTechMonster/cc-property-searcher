---
description: Quick analysis only - skip realestate scraping, just analyze what's already scraped
---

# Analyze Only (Quick)

Analyzes properties already in `output/` without scraping anything new. Use this when:
- You only care about domain.com.au properties
- You want quick recommendations now
- You'll scrape realestate.com.au later

## Usage

```
/property:analyze-preloaded
```

## Arguments

$ARGUMENTS

- No args → Analyze all unanalyzed properties
- `--limit N` → Only analyze first N properties

## Workflow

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

If count is 0, report "All properties already analyzed!" and stop.

### Step 2: Spawn Parallel Analyzers

For each unanalyzed property path, spawn a background analyzer:

```
Agent (run_in_background: true):
  subagent_type: property-analyzer
  prompt: Analyze the property at <path>
```

Spawn ALL analyzers in parallel (one Agent tool call per property, all in the same message).

### Step 3: Wait and Collect Results

Wait for all background agents to complete. Track:
- Property address
- Score
- Key highlights

### Step 4: Generate Summary

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.summary
```

### Step 5: Report Results

Present as ranked table:

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 85 | 123 Main St, Mascot | $950K | 2 | 2 |
| 72 | 456 Park Ave, Hurstville | $780K | 2 | 2 |

## Comparison with Other Commands

| Command | Scrapes REA? | Analyzes? | Use When |
|---------|--------------|-----------|----------|
| `/property:analyze-preloaded` | No | Yes | Quick results, domain-only |
| `/property:process-preloaded` | Yes | Yes | Full processing after preload |
| `/property:run-domain` | N/A | Yes | All-in-one domain pipeline |

## Example

```
> /property:analyze-preloaded

Found 5 unanalyzed properties. Spawning analyzers...

  ✓ mascot/2020631440: 78/100
  ✓ hurstville/2020594744: 74/100
  ✓ rockdale/2020663750: 72/100
  ✓ zetland/2020538146: 68/100
  ✓ waterloo/2020577199: 72/100

# Results - 2026-03-08

| Score | Address | Price | Beds | Baths |
|-------|---------|-------|------|-------|
| 78 | 1001/39 Kent Rd, Mascot | Contact Agent | 2 | 2 |
| 74 | 608/1b Pearl St, Hurstville | $780-830K | 2 | 2 |
| 72 | High Level/395 Princes Hwy | $735K | 2 | 2 |
| 72 | 196/806 Bourke St, Waterloo | Sale | 2 | 2 |
| 68 | 60/3 Defries Ave, Zetland | Contact Agent | 2 | 2 |

Summary saved to output/summary.md
```
