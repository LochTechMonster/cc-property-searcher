# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Property Email Analyzer fetches property alerts from Gmail, scrapes listing details from domain.com.au and realestate.com.au, and uses Claude's vision capabilities for nuanced property analysis.

## Commands

```bash
# Setup
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# Run Python modules
python -m scripts.email_reader --days 7
python -m scripts.scraper "https://www.domain.com.au/..."
python -m scripts.summary

# Preload workflow (recommended)
./preload.sh --days 7        # Scrapes domain.com.au, saves realestate URLs
# Then in Claude Code: /property:process-preloaded
```

## Key Slash Commands

| Command | Purpose |
|---------|---------|
| `/property:setup` | Interactive setup wizard for credentials and preferences |
| `/property:process-preloaded` | Process after ./preload.sh (scrape REA + analyze) |
| `/property:run-domain` | Fast domain.com.au-only pipeline |
| `/property:analyze <path>` | Analyze a single scraped property |
| `/property:shortlist` | Get top recommendations from analyzed properties |

## Architecture

### Two-System Design

**Python scripts** handle data operations:
- `email_reader.py`: Gmail IMAP fetching, URL resolution
- `scraper.py`: domain.com.au scraping (requests/BeautifulSoup)
- `pipeline.py`: Orchestration (`run_domain_pipeline`)
- `output.py`: File I/O, `list_unanalyzed()`
- `seen.py`: Duplicate tracking via `seen.json`

**Claude agents** handle AI tasks:
- `.claude/agents/property-analyzer.md`: Vision-based property analysis
- Realestate.com.au scraping via Playwright MCP (bot protection bypass)

### Data Flow

1. Emails → `email_reader.py` → Property URLs
2. URLs → `scraper.py` → `output/<suburb>/<id>/metadata.json` + images
3. Scraped data → `property-analyzer` agent → `report.md` with scores

### Configuration Files

| File | Purpose | Tracked |
|------|---------|---------|
| `preferences.md` | Human-readable preferences + scoring guide | Yes |
| `criteria.yaml` | Machine-readable criteria for analyzer agent | No |
| `credentials.yaml` | Gmail IMAP credentials | No |

### Scoring System

Two-part scoring in `property-analyzer.md`:
- **Criteria Score (0-100)**: Objective match against `criteria.yaml`
- **Vibe Score (1-10)**: Subjective intangibles (presentation, value, layout)
- **Final Score** = Criteria + (Vibe - 5)

### Output Structure

```
output/<suburb>/<property-id>/
├── metadata.json   # Scraped data + scores
├── report.md       # Claude's analysis
└── images/
    ├── floorplan.jpg  # Renamed if identified
    └── image_*.jpg
```

## Data Models

Core entity is `Property` in `scripts/models.py` with nested dataclasses:
- `Address`, `Price`, `Attributes`, `Agent`, `Inspection`, `Analysis`
- Serializes to/from JSON via `to_dict()` / `from_dict()`

## Site-Specific Scraping

- **domain.com.au**: Python requests (no bot protection)
- **realestate.com.au**: Requires Playwright MCP (bot protection)

The preload workflow handles this split: Python scrapes domain, saves realestate URLs to `pending_realestate.json` for Claude to process with Playwright.
