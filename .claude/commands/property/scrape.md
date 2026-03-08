---
description: Scrape a property listing and download images
---

# Scrape Property

Scrapes a property listing page from realestate.com.au or domain.com.au.

## Arguments

$ARGUMENTS

**Required:** A property URL must be provided.

## Usage

```bash
python -m scripts.scraper "$ARGUMENTS"
```

## Script Arguments

- `url` - Property URL to scrape (required)
- `--output DIR` - Output directory (default: output)
- `--playwright [never|fallback|always]` - When to use Playwright browser

## What it does

1. Detects source (realestate.com.au or domain.com.au)
2. Extracts property ID from URL
3. Fetches page using requests (falls back to Playwright if needed)
4. Parses structured data (JSON-LD, embedded JavaScript data)
5. Extracts: address, price, bedrooms, bathrooms, parking, features
6. Downloads images in parallel (respects image_limit config)
7. Saves to `output/<suburb>/<property-id>/metadata.json`

## Output

Creates directory structure:
```
output/
└── hurstville/
    └── 2020631440/
        ├── metadata.json
        └── images/
            ├── image_0.jpg
            └── ...
```

## After Running

Report:
1. Property address and basic details (beds, baths, price)
2. Number of images downloaded
3. Output path where data was saved
4. Suggest next step: `/property:analyze <path>`

## Note

Realestate.com.au has bot protection that may limit data extraction. Domain.com.au works best.
