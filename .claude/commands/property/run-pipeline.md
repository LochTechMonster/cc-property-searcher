---
description: Run the full pipeline - fetch emails, scrape listings, analyze all (orchestrates Claude commands)
---

# Run Pipeline

Orchestrates the complete property workflow using Claude commands:
1. Fetch property URLs from Gmail
2. Scrape each property (auto-selecting domain vs realestate method)
3. Analyze each property with vision
4. Report ranked results

## Arguments

$ARGUMENTS

Parse arguments:
- No args → Process all new properties from last 7 days
- `--days N` → Look back N days for emails
- `--skip-fetch` → Skip email fetch, just analyze existing unanalyzed properties

## Workflow

### Step 1: Fetch Property URLs from Gmail

Use the fetch-emails skill to get property URLs:

```
Skill: property:fetch-emails
args: --days 7
```

This returns a list of property URLs from Gmail alerts.

### Step 2: Load Seen Properties

Read `seen.json` to identify which properties have already been processed:

```
Read: /Users/bytedance/dev/property/seen.json
```

Filter out any URLs where the property ID is already in seen.json.

### Step 3: For Each New Property URL

Loop through each new URL and process:

#### 3a. Detect Source and Scrape

For each URL, determine the source and run the appropriate workflow:

**If URL contains `domain.com.au`:**
- Follow the full `/property:scrape-domain` workflow
- Run: `cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.scraper "<url>"`

**If URL contains `realestate.com.au`:**
- Follow the full `/property:scrape-realestate` workflow:
  1. `mcp__playwright__browser_navigate` to the URL
  2. `mcp__playwright__browser_snapshot` to extract data
  3. Click "Show more" on features if present
  4. `mcp__playwright__browser_evaluate` to extract image URLs
  5. `mcp__playwright__browser_close`
  6. Create output directory with Bash
  7. Download images with Python
  8. Write metadata.json

#### 3b. Update Seen List

After each successful scrape, update `seen.json`:

```python
import json
seen = json.load(open('seen.json'))
seen['<property_id>'] = {'url': '<url>', 'scraped': '2026-03-08'}
json.dump(seen, open('seen.json', 'w'), indent=2)
```

### Step 4: Analyze Each Scraped Property

For each property that was scraped, spawn the property-analyzer agent:

```
Agent: property-analyzer
subagent_type: property-analyzer
prompt: Analyze the property at output/<Suburb>/<ID>. Read metadata.json and all images, compare against preferences.md, identify floorplan, write report.md with score.
```

Wait for each analysis to complete before proceeding.

### Step 5: Compile Results

After all properties are processed, gather scores from each report:

```
Glob: output/*/*/report.md
```

Read each report.md to extract the score, then create a ranked summary.

### Step 6: Write Pipeline Report

Create `output/pipeline-report-YYYY-MM-DD.md`:

```markdown
# Pipeline Report - YYYY-MM-DD

**Processed:** X properties
**New this run:** Y properties

---

## Ranked by Score

| Score | Address | Price | Beds | Baths | Link |
|-------|---------|-------|------|-------|------|
| 85 | 123 Main St, Mascot | $950,000 | 2 | 2 | [View](Mascot/12345/report.md) |
| 72 | 456 King Rd, Hurstville | $1,100,000 | 3 | 2 | [View](Hurstville/67890/report.md) |

---

## Top Recommendations

### 1. 123 Main St, Mascot (Score: 85)
**Price:** $950,000 | **Config:** 2 bed, 2 bath, 1 car

**Why it scores well:**
- [Key highlights from analysis]

**Inspection:** Sat 9 Mar 10:00-10:30

---

### 2. 456 King Rd, Hurstville (Score: 72)
...
```

### Step 7: Report to User

Summarize:
- Number of properties processed
- Top 3 recommendations with scores
- Any failures encountered
- Path to full report

## Error Handling

- If a scrape fails, log the error and continue with next property
- If an analysis fails, log the error and continue
- At the end, report any failures with URLs

## Example

```
/property:run-pipeline --days 7

Fetching emails from last 7 days...
Found 5 new property URLs

[1/5] domain.com.au - 123 Main St, Mascot
      ✓ Scraped (8 images)
      ✓ Analyzed: 78/100

[2/5] realestate.com.au - 456 King Rd, Hurstville
      ✓ Scraped (12 images)
      ✓ Analyzed: 85/100

[3/5] domain.com.au - 789 Park Ave, Rockdale
      ✓ Scraped (6 images)
      ✓ Analyzed: 62/100

...

Pipeline Complete!
━━━━━━━━━━━━━━━━━━━━
Processed: 5 properties
Failures: 0

Top Picks:
1. 456 King Rd, Hurstville - 85/100 - $1,100,000
2. 123 Main St, Mascot - 78/100 - $950,000
3. 789 Park Ave, Rockdale - 62/100 - $820,000

Full report: output/pipeline-report-2026-03-08.md
```

## Notes

- Domain.com.au scrapes faster (direct Python)
- Realestate.com.au uses Playwright MCP (bypasses Kasada)
- Properties are processed sequentially to avoid rate limits
- Can safely re-run - skips properties in seen.json
- Analysis uses the property-analyzer agent for fresh context
