---
description: Fetch property URLs from Gmail alerts
---

# Fetch Property Emails

Fetches property alert emails from Gmail and extracts property listing URLs.

## Arguments

$ARGUMENTS

Parse arguments:
- Number → `--days N` or `--max-emails N`
- Default: 7 days, no email limit

## Usage

```bash
python -m scripts.email_reader --days 7
python -m scripts.email_reader --max-emails 5
python -m scripts.email_reader --days 1 --max-emails 10
```

## Script Arguments

- `--days N` / `-d N` - Number of days to look back (default: 7)
- `--max-emails N` / `-n N` - Maximum number of emails to process (default: all)
- `--skip-seen` - Skip properties already in seen.json
- `--verbose` / `-v` - Print debug output during processing
- `--config FILE` - Path to preferences.md config file

## What it does

1. Connects to Gmail using IMAP with app password
2. Searches the configured label for emails from configured senders
3. Extracts all links from email HTML content
4. Identifies tracking URLs and follows redirects to actual property URLs
5. Deduplicates by property ID
6. Filters out already-seen properties (optional)

## After Running

Report:
1. Number of new property URLs found
2. List each property with source (domain/realestate) and ID
3. Suggest next step: `/property:scrape <url>` or `/property:run-pipeline`
