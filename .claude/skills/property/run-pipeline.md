---
name: run-pipeline
description: Run the full property analysis pipeline
user-invocable: true
---

# Run Pipeline

Runs the complete workflow: fetch emails → scrape → analyze.

## Usage

```bash
python -m scripts.pipeline --days 7 --min-score 60
```

## Arguments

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

## Configuration

In `preferences.md`:

```yaml
scraping:
  request_delay: 1.5  # Seconds between scrapes
  use_playwright: "fallback"
  image_limit: 20

analysis:
  min_score_for_summary: 60
```

## Output

Prints ranked properties:
```
Top Properties (Score >= 60)
=====================================

1. [85/100] 123 Example St, Marrickville
   URL: https://www.domain.com.au/...
   Report: output/marrickville/12345678/report.md

2. [78/100] 45 Test Ave, Newtown
   ...
```

## Progress Tracking

The pipeline:
- Saves `seen.json` after each successful scrape
- Continues if individual properties fail
- Can be re-run safely (skips already-processed)

## After Running

- Check `output/summary.md` for overview
- Review individual `report.md` files
- Ask me to read specific property reports
