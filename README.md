# Property Email Analyzer

A tool that fetches property alerts from Gmail, scrapes listing details, and uses Claude's vision capabilities to provide nuanced property analysis.

## Features

- **Email Fetching**: Connects to Gmail via IMAP and extracts property URLs from alert emails (Domain, REA)
- **Property Scraping**: Downloads listing details and images from domain.com.au and realestate.com.au
- **Claude-Driven Analysis**: Uses Claude's vision to inspect images and provide judgment-based scoring
- **MCP Server**: Exposes tools for integration with Claude Code

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure preferences
# Edit preferences.md with your search criteria and Gmail credentials

# Run with Claude Code
claude --mcp-config mcp.json
```

## Claude Code Commands

| Command | Description |
|---------|-------------|
| `/property` | Main workflow menu |
| `/fetch-emails` | Fetch property URLs from Gmail alerts |
| `/scrape-property <url>` | Scrape a specific listing |
| `/analyze-property <path>` | Claude-driven analysis with image review |
| `/list-properties` | List saved properties with scores |
| `/run-pipeline` | Full pipeline: fetch → scrape → analyze |

## How Analysis Works

Unlike rigid scoring algorithms, this tool uses Claude's judgment:

1. **Read property data** - beds, baths, price, features
2. **View all images** - verify claims, spot details algorithms miss
3. **Compare to preferences** - evaluate against your priorities
4. **Provide nuanced score** - with detailed reasoning, not a formula

This catches things like:
- "Has dishwasher" in features but none visible in photos
- Second bedroom too small to be a usable study
- Wide-angle lens distortion making rooms look bigger

## Output Structure

```
output/
└── <suburb>/
    └── <property-id>/
        ├── metadata.json    # Scraped data
        ├── report.md        # Claude's analysis
        └── images/          # Downloaded photos
```

## Configuration

Edit `preferences.md` to set:
- **Must-Haves**: AC, second bathroom, station proximity
- **Strong Preferences**: Study, large area, kitchen size
- **Nice-to-Haves**: Third bedroom, north aspect, low strata
- **Gmail settings**: IMAP credentials and label filters

## Scoring Guide

| Score | Meaning |
|-------|---------|
| 85-100 | Exceptional match - hits most preferences |
| 70-84 | Good match - solid fundamentals |
| 55-69 | Okay - liveable but notable gaps |
| 40-54 | Below average - significant issues |
| < 40 | Poor match - doesn't align |

## Requirements

- Python 3.11+
- Gmail account with app password
- Claude Code with MCP support
