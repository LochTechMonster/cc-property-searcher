---
description: Run the full pipeline - fetch emails, scrape listings, analyze all
---

# Run Pipeline

Runs the complete workflow: fetch emails → scrape → analyze.

## Arguments

$ARGUMENTS

Parse arguments:
- Single number → `--days N`
- Two numbers → `--days N --min-score M`
- Default: 7 days, min-score 0

## Usage

```bash
python -m scripts.pipeline --days 7 --min-score 60
```

## Script Arguments

- `--days N` - Number of days to look back (default: 7)
- `--min-score N` - Minimum score to display (default: 0)
- `--config FILE` - Path to preferences.md config file
- `--no-skip-seen` - Process all properties, even if seen before

## What it does

1. **Fetch emails**: Gets property URLs from Gmail alerts
2. **Filter**: Skips already-processed properties (using seen.json)
3. **Scrape**: Downloads each property page and images
4. **Rate limit**: Waits between requests (configurable)
5. **Analyze**: Scores each property against preferences
6. **Report**: Displays top properties sorted by score

## Progress Tracking

The pipeline:
- Saves `seen.json` after each successful scrape
- Continues if individual properties fail
- Can be re-run safely (skips already-processed)

## After Running

Report:
1. Number of properties processed
2. Ranked list of top properties with scores
3. Suggest next step: `/property:shortlist` for recommendations
