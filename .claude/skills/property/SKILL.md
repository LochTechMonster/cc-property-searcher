---
name: property
description: Main property analysis workflow - fetch emails, scrape listings, analyze with Claude vision
---

# Property Analysis Workflow

This skill helps you analyze property listings from email alerts using Claude's judgment and vision capabilities.

## Available Commands

- `/property:fetch-emails` - Fetch property URLs from Gmail alerts
- `/property:scrape <url>` - Scrape a specific property listing
- `/property:analyze <path>` - Claude-driven analysis with image review
- `/property:run-pipeline` - Run the full pipeline (fetch → scrape → analyze)
- `/property:list` - List all saved properties with scores
- `/property:report <id>` - Get a property's analysis report
- `/property:shortlist` - Get recommendations - review all and suggest top picks

## Analysis Approach

Unlike rigid scoring algorithms, property analysis here uses **Claude's judgment**:

1. **Read the property data** (beds, baths, price, features)
2. **View all downloaded images** to verify claims and spot details
3. **Compare against your preferences** in `preferences.md`
4. **Provide a nuanced score** (not a formula) with detailed reasoning

This catches things algorithms miss:
- "Has dishwasher" in features but none visible in kitchen photos
- Second bedroom too small to actually be a study
- Building looks dated despite "modern" in description
- Wide-angle lens making rooms look bigger than reality

## Quick Start

**Scrape and analyze a new property:**
```
/property:scrape https://www.domain.com.au/...
/property:analyze output/<suburb>/<id>
```

**Review existing properties:**
```
/property:list
/property:report <id>
```

**Get recommendations:**
```
/property:shortlist
```

## Output Structure

Properties are saved to `output/<suburb>/<property-id>/` with:
- `metadata.json` - Scraped property data
- `report.md` - Claude's detailed analysis
- `images/` - Downloaded images for visual review
