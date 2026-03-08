---
description: Scrape a domain.com.au property listing using Python scraper
---

# Scrape Domain.com.au Property

Uses the Python scraper to extract property data from domain.com.au. Fast and reliable.

## Arguments

$ARGUMENTS

**Required:** domain.com.au URL (e.g., `https://www.domain.com.au/123-main-street-sydney-nsw-2000-12345678`)

## Workflow

### Step 1: Run Python Scraper

```bash
cd /Users/bytedance/dev/property && .venv/bin/python -m scripts.scraper "$ARGUMENTS"
```

### Step 2: Verify Output

Check the output directory was created:
```bash
ls -la output/<suburb>/<property-id>/
```

### Step 3: Report Results

Report to user:
- Property address and basic details (beds, baths, price)
- Number of images downloaded
- Output path where data was saved
- Suggest next step: `/property:analyze output/<suburb>/<property-id>`

## Output Structure

```
output/
└── Sydney/
    └── 12345678/
        ├── metadata.json
        └── images/
            ├── image_0.jpg
            ├── image_1.jpg
            └── ...
```

## metadata.json Format

```json
{
  "id": "12345678",
  "source": "domain",
  "url": "https://www.domain.com.au/...",
  "fetch_date": "2026-03-08T...",
  "address": {
    "full": "123 Main Street, Sydney NSW 2000",
    "street": "123 Main Street",
    "suburb": "Sydney",
    "postcode": "2000",
    "state": "NSW"
  },
  "price": {
    "display": "$1,200,000",
    "min": 1200000,
    "max": 1200000
  },
  "attributes": {
    "bedrooms": 3,
    "bathrooms": 2,
    "parking": 1,
    "property_type": "Apartment",
    "internal_area_sqm": 95,
    "strata_quarterly": 1200
  },
  "features": ["air conditioning", "balcony", ...],
  "description": "...",
  "agent": {
    "name": "Agent Name",
    "agency": "Agency Name",
    "phone": "0400 000 000"
  },
  "images": ["images/image_0.jpg", ...],
  "inspections": [
    {"date": "2026-03-09", "start": "10:00", "end": "10:30"}
  ],
  "analysis": {
    "score": null,
    "analyzed_date": null
  }
}
```

## Example

```
/property:scrape-domain https://www.domain.com.au/1-123-railway-parade-hurstville-nsw-2220-2020631440
```

Result:
```
Scraped: 1/123 Railway Parade, Hurstville NSW 2220
- 2 bed, 2 bath, 1 car
- Price: $750,000 - $800,000
- Agent: John Smith @ Ray White Hurstville
- Images: 12 downloaded
- Inspections: Sat 9 Mar 10:00-10:30
Saved to: output/Hurstville/2020631440/
```
