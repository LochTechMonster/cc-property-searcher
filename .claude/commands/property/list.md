---
description: List all saved properties with optional filters
---

# List Properties

Lists all analyzed properties with their scores and details.

## Arguments

$ARGUMENTS

Parse arguments:
- Text → suburb filter
- Number → `--min-score N`
- Both → suburb filter + min-score

## Usage

```bash
python -m scripts.summary --min-score 60
```

## Script Arguments

- `--min-score N` - Only show properties with score >= N (default: 0)
- `--output DIR` - Output directory to scan (default: output)

## What it shows

1. **Top Properties Table**
   - Rank, address, score, price, beds, baths, suburb

2. **By Suburb**
   - Property count per suburb
   - Average score
   - Price range

3. **Recent Activity**
   - Properties analyzed by date

## Output File

Creates `output/summary.md` with the full summary.

## After Running

Present results as a table:

| Address | Score | Price | Beds/Baths | Path |
|---------|-------|-------|------------|------|

Suggest:
- `/property:report <id>` to read a specific report
- `/property:analyze <path>` to re-analyze
- `/property:shortlist` for recommendations
