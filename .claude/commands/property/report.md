---
description: Get the analysis report for a specific property
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__get_property_report` tool to retrieve a property's analysis report.

**Required:** A property ID must be provided in `$ARGUMENTS`.

If the user provides:
- Just a property ID (e.g., `2020631440`), use it directly
- A full path (e.g., `output/hurstville/2020631440`), extract the ID
- A suburb name, use `mcp__property__list_properties` first to find properties

**Examples:**
- `/property:report 2020631440`
- `/property:report output/hurstville/2020631440`

Display the full report content to the user.
