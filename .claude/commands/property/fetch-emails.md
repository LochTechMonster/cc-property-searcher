---
description: Fetch property URLs from Gmail alerts
---

# Fetch Property Emails

Fetches property alert emails from Gmail and extracts property listing URLs.

## Arguments

$ARGUMENTS

Parse arguments:
- Number → `--days N`
- Default: 7 days

## Usage

```bash
python -m scripts.email_reader --days 7
```

## Script Arguments

- `--days N` - Number of days to look back (default: 7)
- `--skip-seen` - Skip properties already in seen.json
- `--config FILE` - Path to preferences.md config file

## What it does

1. Connects to Gmail using IMAP with app password
2. Searches the `property-alerts` label for emails from configured senders
3. Extracts all links from email HTML content
4. Identifies tracking URLs (e.g., `ablink.campaign.realestate.com.au`)
5. Follows redirects to resolve to final property URLs
6. Deduplicates by property ID
7. Filters out already-seen properties (optional)

## After Running

Report:
1. Number of new property URLs found
2. List each property with source (domain/realestate) and ID
3. Suggest next step: `/property:scrape <url>` or `/property:run-pipeline`
