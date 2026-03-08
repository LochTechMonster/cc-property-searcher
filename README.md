# Property Email Analyzer

A tool that fetches property alerts from Gmail, scrapes listing details, and uses Claude's vision capabilities to provide nuanced property analysis.

## Features

- **Email Fetching**: Connects to Gmail via IMAP and extracts property URLs from alert emails (Domain, REA)
- **Property Scraping**: Downloads listing details and images from domain.com.au and realestate.com.au
- **Claude-Driven Analysis**: Uses Claude's vision to inspect images and provide judgment-based scoring
- **Floorplan Detection**: Automatically identifies and embeds floorplans in reports

## Quick Start

```bash
# Clone and setup
cd property
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure preferences
cp preferences.example.md preferences.md
# Edit preferences.md with your search criteria and Gmail credentials

# Run with Claude Code
claude
```

## Usage

### With Claude Code (Recommended)

The easiest way to use this tool is through Claude Code's slash commands:

```bash
# Start Claude Code in the project directory
cd /path/to/property
claude

# Then use slash commands:
/property:run-domain           # Fast: domain.com.au only
/property:run-hybrid           # Full: both sites
/property:run-pipeline         # Step-by-step with visibility
```

### Pipeline Commands

| Command | Description | Speed |
|---------|-------------|-------|
| `/property:run-domain` | Domain.com.au only (Python scraping + Claude analysis) | Fast |
| `/property:run-hybrid` | Both sites (Python + Playwright for realestate.com.au) | Medium |
| `/property:run-pipeline` | Full orchestrated workflow with detailed progress | Slower |
| `/property:process-preloaded` | Process after `./preload.sh` (scrape REA + analyze all) | Fastest |

### Preload Workflow (Recommended)

For maximum efficiency, run Python scraping yourself, then have Claude finish:

```bash
# Step 1: Run in terminal (scrapes domain.com.au, saves realestate URLs)
./preload.sh --days 7

# Step 2: Run in Claude Code (scrapes realestate.com.au, analyzes all)
/property:process-preloaded
```

This separates:
- **Python** (fast): Email fetching, domain.com.au scraping
- **Claude** (AI required): Realestate.com.au scraping (Playwright), vision analysis

### Individual Commands

| Command | Description |
|---------|-------------|
| `/property:fetch-emails` | Fetch property URLs from Gmail alerts |
| `/property:scrape <url>` | Scrape a specific listing (auto-detects site) |
| `/property:scrape-domain <url>` | Scrape domain.com.au listing |
| `/property:scrape-realestate <url>` | Scrape realestate.com.au (Playwright) |
| `/property:analyze <path>` | Analyze a scraped property with Claude vision |
| `/property:list` | List all saved properties with scores |
| `/property:report <id>` | View analysis report for a property |
| `/property:shortlist` | Get top recommendations |

### Python CLI (Without Claude Code)

You can also run the Python scripts directly:

```bash
# Activate virtual environment
source .venv/bin/activate

# Fetch emails from last 7 days
python -m scripts.email_reader --days 7

# Scrape a specific property
python -m scripts.scraper "https://www.domain.com.au/..."

# Run domain-only pipeline (scrape only, no analysis)
python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config
config = Config()
scraped, skipped = run_domain_pipeline(config=config, days=7)
"

# Generate summary of all properties
python -m scripts.summary

# List unanalyzed properties
python -c "
from scripts.output import list_unanalyzed
for path in list_unanalyzed():
    print(path)
"
```

Note: The Python CLI can scrape properties but cannot analyze them (analysis requires Claude's vision capabilities).

## How Analysis Works

Unlike rigid scoring algorithms, this tool uses Claude's judgment:

1. **Read property data** - beds, baths, price, features
2. **View all images** - verify claims, spot details algorithms miss
3. **Identify floorplan** - rename and embed in report
4. **Compare to preferences** - evaluate against your priorities
5. **Provide nuanced score** - with detailed reasoning, not a formula

This catches things like:
- Second bedroom too small to be a usable study
- Wide-angle lens distortion making rooms look bigger
- Claims in listing not matching what's visible in photos
- Galley kitchen vs open plan despite similar descriptions

## Output Structure

```
output/
├── summary.md              # Ranked list of all properties
└── <suburb>/
    └── <property-id>/
        ├── metadata.json   # Scraped data
        ├── report.md       # Claude's analysis
        └── images/
            ├── floorplan.jpg  # Identified floorplan (if exists)
            ├── image_0.jpg
            └── ...
```

## Configuration

Edit `preferences.md` to set:

### Property Preferences
- **Must-Haves**: AC, second bathroom, station proximity
- **Strong Preferences**: Study, large area, kitchen size
- **Nice-to-Haves**: Third bedroom, north aspect, low strata

### Gmail Settings
```yaml
gmail:
  enabled: true
  email: your.email@gmail.com
  app_password: xxxx-xxxx-xxxx-xxxx  # Gmail app password
  imap_server: imap.gmail.com
  labels:
    - property-alerts
  senders:
    - noreply@domain.com.au
    - noreply@realestate.com.au
```

### Scraping Settings
```yaml
scraping:
  image_limit: 20
  request_delay: 1.5
```

## Scoring Guide

| Score | Meaning |
|-------|---------|
| 85-100 | Exceptional match - hits most preferences |
| 70-84 | Good match - solid fundamentals |
| 55-69 | Okay - liveable but notable gaps |
| 40-54 | Below average - significant issues |
| < 40 | Poor match - doesn't align |

## Architecture

```
scripts/
├── email_reader.py   # Gmail IMAP fetching
├── scraper.py        # Property page scraping
├── pipeline.py       # Orchestration (run_domain_pipeline, run_pipeline)
├── output.py         # File operations (list_unanalyzed, save_images)
├── summary.py        # Summary generation
├── config.py         # Configuration loading
├── models.py         # Data models (Property, Address, etc.)
└── seen.py           # Duplicate tracking

.claude/
├── agents/
│   └── property-analyzer.md   # Vision analysis agent
└── commands/property/
    ├── run-domain.md          # Fast domain.com.au pipeline
    ├── run-hybrid.md          # Full hybrid pipeline
    ├── run-pipeline.md        # Orchestrated pipeline
    ├── scrape-domain.md       # Domain scraping
    ├── scrape-realestate.md   # Realestate scraping (Playwright)
    └── ...
```

## Requirements

- Python 3.11+
- Gmail account with [app password](https://support.google.com/accounts/answer/185833)
- Claude Code (for analysis features)
- Playwright MCP server (for realestate.com.au scraping)

## Troubleshooting

### "No new property URLs found"
- Check Gmail label exists and has emails
- Verify app password is correct
- Try `--verbose` flag for debug output

### Realestate.com.au scraping fails
- Requires Playwright MCP server running
- Check `/mcp` in Claude Code to verify connection
- Site has bot protection - Playwright bypasses this

### Analysis not running
- Analysis requires Claude Code (uses vision capabilities)
- Python CLI can only scrape, not analyze
- Check property has images in `images/` folder
