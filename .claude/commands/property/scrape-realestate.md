---
description: Scrape a realestate.com.au property using Playwright MCP (bypasses bot detection)
---

# Scrape Realestate.com.au Property

Uses Playwright MCP to scrape realestate.com.au properties, bypassing Kasada bot protection.

## Arguments

$ARGUMENTS

**Required:** realestate.com.au URL (e.g., `https://www.realestate.com.au/property-apartment-nsw-mascot-150522792`)

## Workflow

### Step 1: Navigate to Property Page

```
mcp__playwright__browser_navigate
url: <the property URL>
```

### Step 2: Take Snapshot and Extract Data

```
mcp__playwright__browser_snapshot
```

Parse the accessibility snapshot to extract:

| Field | Where to Find |
|-------|---------------|
| **Address** | `heading [level=1]` containing street address |
| **Price** | Look for "Contact Agent" or price text near top |
| **Bedrooms** | `listitem` with "X bedrooms" |
| **Bathrooms** | `listitem` with "X bathrooms" |
| **Parking** | `listitem` with "X car spaces" |
| **Type** | After bedroom/bathroom list (e.g., "Apartment") |
| **Description** | Large `paragraph` in description section |
| **Features** | In "Property features" section |
| **Agent** | `link` elements with agent names |
| **Agency** | `link` to agency profile |
| **Inspections** | Section with "inspections" heading - extract dates/times |
| **Property ID** | In URL or "Property ID:" text |

### Step 3: Expand Features (if collapsed)

If there's a "Show X more" button in the Property features section, click it:

```
mcp__playwright__browser_click
ref: <ref of Show more button>
element: Show more features button
```

Then take another snapshot to capture all features.

### Step 4: Extract Image URLs

Use JavaScript evaluation to get filtered property images:

```
mcp__playwright__browser_evaluate
function: () => {
  const images = [];
  const seenHashes = new Set();

  document.querySelectorAll('img').forEach(img => {
    const src = img.src || img.getAttribute('data-src');
    if (!src) return;

    // Skip non-reastatic images
    if (!src.includes('reastatic.net')) return;

    // Skip SVGs, agent photos, and logos
    if (src.includes('.svg')) return;
    if (src.includes('-crop,gravity')) return;
    if (src.includes('/logo.')) return;

    // Check alt text for exclusions
    const imgAlt = (img.alt || '').toLowerCase();
    if (imgAlt.includes('agency') || imgAlt.includes('agent') ||
        imgAlt.includes('sponsor') || imgAlt.includes('logo')) return;

    // Dedupe by hash
    const hashMatch = src.match(/\/([a-f0-9]{64})\//);
    if (hashMatch) {
      if (seenHashes.has(hashMatch[1])) return;
      seenHashes.add(hashMatch[1]);
    }

    // Get high-res version
    let highRes = src.replace(/\/\d+x\d+(-[^\/]+)?\//, '/800x600/');

    // Only include property photos (image.jpg) and floorplans
    if (highRes.includes('/image.jpg') || highRes.includes('/floorplan')) {
      images.push(highRes);
    }
  });

  return images;
}
```

### Step 5: Close Browser

```
mcp__playwright__browser_close
```

### Step 6: Create Output Directory

```bash
mkdir -p output/<Suburb>/<property-id>/images
```

### Step 7: Download Images with Python

```python
.venv/bin/python3 << 'EOF'
import requests
import os

image_urls = [
    # paste extracted URLs here
]

output_dir = "output/<Suburb>/<property-id>/images"
headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'}

for i, url in enumerate(image_urls):
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            with open(f'{output_dir}/image_{i}.jpg', 'wb') as f:
                f.write(resp.content)
            print(f"Downloaded: image_{i}.jpg ({len(resp.content)} bytes)")
    except Exception as e:
        print(f"Error: {e}")
EOF
```

### Step 8: Save Metadata

Write `output/<Suburb>/<property-id>/metadata.json`:

```json
{
  "id": "150522792",
  "source": "realestate",
  "url": "https://www.realestate.com.au/property-...",
  "fetch_date": "2026-03-08T...",
  "address": {
    "full": "34/330 King Street, Mascot, NSW 2020",
    "street": "34/330 King Street",
    "suburb": "Mascot",
    "postcode": "2020",
    "state": "NSW"
  },
  "price": {
    "display": "Contact Agent",
    "min": null,
    "max": null
  },
  "attributes": {
    "bedrooms": 2,
    "bathrooms": 2,
    "parking": 2,
    "property_type": "Apartment",
    "internal_area_sqm": null,
    "strata_quarterly": null
  },
  "features": ["air conditioning", "balcony", ...],
  "description": "...",
  "agent": {
    "name": "Agent Name",
    "agency": "Agency Name",
    "phone": null
  },
  "images": ["images/image_0.jpg", ...],
  "inspections": [],
  "analysis": {
    "score": null,
    "analyzed_date": null
  }
}
```

### Step 9: Report Results

Report to user:
- Property address and basic details (beds, baths, price)
- Number of images downloaded
- Output path where data was saved
- Suggest next step: `/property:analyze output/<Suburb>/<property-id>`

## Example

```
/property:scrape-realestate https://www.realestate.com.au/property-apartment-nsw-mascot-150071168
```

Result:
```
Scraped: 106/669 Gardeners Road, Mascot NSW 2020
- 3 bed, 2 bath, 2 car
- Price: $1,100,000
- Agent: Justin Ruan @ JR Landing Green Square
- Images: 7 downloaded
Saved to: output/Mascot/150071168/
```

## Notes

- Uses Playwright MCP which runs a real browser to bypass Kasada bot protection
- Slower than domain.com.au scraper but reliable for realestate.com.au
- Image URLs are extracted from HTML and downloaded via Python for better quality
- The image filtering excludes agent photos, logos, and related property images
