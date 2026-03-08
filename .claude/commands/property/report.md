---
description: Get the analysis report for a specific property
---

# Get Property Report

Retrieves and displays the analysis report for a property.

## Arguments

$ARGUMENTS

**Required:** Property ID or path.

Accepts:
- Property ID: `2020631440`
- Full path: `output/hurstville/2020631440`
- Suburb name (will list properties in that suburb first)

## How to Find Report

1. If ID provided, search `output/*/ID/report.md`
2. If path provided, read `path/report.md`
3. If ambiguous, run `python -m scripts.summary` first to find the correct path

## Display

Read and display the full `report.md` content to the user.

If report doesn't exist, suggest running `/property:analyze <path>` first.
