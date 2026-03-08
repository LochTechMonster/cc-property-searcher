---
name: property
description: Main property analysis workflow - fetch emails, scrape listings, analyze with Claude vision
user-invocable: true
---

# Property Analysis Workflow

This skill helps you analyze property listings from email alerts using Claude's judgment and vision capabilities.

## Available Commands

- `/fetch-emails` - Fetch property URLs from Gmail alerts
- `/scrape-property <url>` - Scrape a specific property listing
- `/analyze-property <path>` - **Claude-driven analysis** with image review
- `/run-pipeline` - Run the full pipeline (fetch → scrape → analyze)
- `/list-properties` - List all saved properties with scores
- `/shortlist` - **Get recommendations** - review all properties and suggest top picks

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

## Quick Commands

**Scrape and analyze a new property:**
```
/scrape-property https://www.domain.com.au/...
```
Then:
```
/analyze-property output/<suburb>/<id>
```

**Review existing properties:**
```
/list-properties
```
Then ask me to analyze any specific one.

## Output Structure

Properties are saved to `output/<suburb>/<property-id>/` with:
- `metadata.json` - Scraped property data
- `report.md` - Claude's detailed analysis
- `images/` - Downloaded images for visual review

## What I Can Do

1. **Fetch new properties** - Get latest listings from Gmail
2. **Scrape a URL** - Download property data and images
3. **Analyze with vision** - Read images, score against preferences
4. **Generate shortlist** - Review all properties, rank them, suggest top picks
5. **Compare properties** - Help you decide between options
6. **Answer specific questions** - "Does it have a dishwasher?", "How big is the balcony?"

What would you like to do?
