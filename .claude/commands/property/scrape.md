---
description: Scrape a property listing and download images
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__scrape_property` tool to scrape a property listing.

**Required:** A property URL must be provided in `$ARGUMENTS`.

If no URL is provided, ask the user for one. Valid URLs are from:
- `domain.com.au`
- `realestate.com.au`

**Example:**
```
/property:scrape https://www.domain.com.au/608-1b-pearl-street-hurstville-nsw-2220-2020631440
```

After scraping, report:
1. Property address and basic details (beds, baths, price)
2. Number of images downloaded
3. Output path where data was saved
4. Suggest next step: `/property:analyze <path>` to analyze the property
