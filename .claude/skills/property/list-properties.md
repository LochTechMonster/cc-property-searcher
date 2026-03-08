---
name: list-properties
description: List all saved properties with scores
user-invocable: true
---

# List Properties

Lists all analyzed properties with their scores and details.

## Usage

```bash
python -m scripts.summary --min-score 60
```

## Arguments

- `--min-score N` - Only show properties with score >= N (default: 0)
- `--output DIR` - Output directory to scan (default: output)

## What it shows

Generates and displays:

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

## Example Output

```markdown
# Property Summary

**Generated**: 2026-03-08 | **Properties**: 15 analyzed

## Top Properties

| Rank | Address | Score | Price | Beds | Baths |
|------|---------|-------|-------|------|-------|
| 1 | 123 Example St | 85 | $750k | 2 | 2 |
| 2 | 45 Test Ave | 78 | $820k | 3 | 1 |
...

## By Suburb

### Marrickville (5 properties)
- Average score: 72
- Price range: $690k - $850k
```

## Finding Properties

After listing, you can:
- Ask me to read a specific property report
- View images from a property folder
- Re-analyze properties with updated preferences
