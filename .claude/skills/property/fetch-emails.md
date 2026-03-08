---
name: fetch-emails
description: Fetch property URLs from Gmail alerts
user-invocable: true
---

# Fetch Property Emails

Fetches property alert emails from Gmail and extracts property listing URLs.

## Usage

```bash
python -m scripts.email_reader --days 7
```

## Arguments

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

## Configuration

Configure in `preferences.md`:

```yaml
gmail:
  email: "your-email@gmail.com"
  app_password: "your-app-password"
  labels: ["property-alerts"]
  senders:
    - "no-reply@realestate.com.au"
    - "alerts@domain.com.au"
```

## Output

Prints a list of new property URLs ready for scraping:

```
Found 5 property URLs:
  1. [domain] 2020631440: https://www.domain.com.au/...
  2. [realestate] 149442912: https://www.realestate.com.au/...
```
