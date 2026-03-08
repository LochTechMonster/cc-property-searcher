---
description: Run the full pipeline - fetch emails, scrape listings, analyze all
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__run_pipeline` tool to run the complete workflow.

**Parameters:**
- `days`: Number of days to look back (default: 7)
- `min_score`: Minimum score to include in results (default: 0)

If `$ARGUMENTS` contains numbers, parse them as:
- Single number: `days` parameter
- Two numbers: `days` and `min_score`

**Examples:**
- `/property:run-pipeline` → last 7 days, all scores
- `/property:run-pipeline 14` → last 14 days
- `/property:run-pipeline 7 60` → last 7 days, only show score >= 60

After running, report:
1. Number of properties processed
2. Ranked list of top properties with scores
3. Suggest next step: `/property:shortlist` for recommendations
