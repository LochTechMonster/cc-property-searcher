---
description: Fetch property URLs from Gmail alerts
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__fetch_property_emails` tool to fetch property URLs from Gmail alerts.

**Parameters:**
- `days`: Number of days to look back (default: 7)
- `skip_seen`: Skip already processed properties (default: true)

If `$ARGUMENTS` contains a number, use it as the `days` parameter.

**Examples:**
- `/property:fetch-emails` → fetch last 7 days
- `/property:fetch-emails 14` → fetch last 14 days

After fetching, report:
1. Number of new property URLs found
2. List each property with source (domain/realestate) and ID
3. Suggest next step: `/property:scrape <url>` for a specific property or `/property:run-pipeline` to process all
