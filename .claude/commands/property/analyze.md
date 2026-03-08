---
description: Analyze a scraped property with Claude vision against preferences
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__analyze_property` tool to analyze a scraped property.

**Required:** A property path must be provided in `$ARGUMENTS`.

The path format is: `output/<suburb>/<property-id>`

**Examples:**
- `/property:analyze output/hurstville/2020631440`
- `/property:analyze output/marrickville/12345678`

If the path is ambiguous or partial (e.g., just a suburb name or property ID), use `mcp__property__list_properties` first to find the exact path.

After analysis, report:
1. The score and one-line verdict
2. Key strengths and concerns
3. Path to the full report
