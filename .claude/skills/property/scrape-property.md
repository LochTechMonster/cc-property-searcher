---
name: scrape-property
description: Scrape a property listing page and download images
user-invocable: true
---

# Scrape Property

Scrapes a property listing page from realestate.com.au or domain.com.au.

## Usage

```bash
python -m scripts.scraper "https://www.domain.com.au/..."
```

## Arguments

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

## Test URLs

Domain:
```
https://www.domain.com.au/608-1b-pearl-street-hurstville-nsw-2220-2020631440
```

Realestate:
```
https://www.realestate.com.au/property-apartment-nsw-wolli+creek-149442912
```

## Output

Creates directory structure:
```
output/
└── hurstville/
    └── 2020631440/
        ├── metadata.json
        └── images/
            ├── image_0.jpg
            ├── image_1.jpg
            └── ...
```

## Note

Realestate.com.au has bot protection that may limit data extraction. Domain.com.au works best.
