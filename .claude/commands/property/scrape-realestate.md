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
| **Agent** | `link` elements with agent names |
| **Agency** | `link` to agency profile |
| **Inspections** | Section with "inspections" heading |
| **Property ID** | In URL or "Property ID:" text |

### Step 3: Extract Image URLs

Use JavaScript evaluation to get image URLs:

```
mcp__playwright__browser_evaluate
function: () => {
  const images = [];
  document.querySelectorAll('img').forEach(img => {
    const src = img.src || img.getAttribute('data-src');
    if (src && src.includes('reastatic.net')) {
      let highRes = src.replace(/\/\d+x\d+\//, '/800x600/');
      if (!images.includes(highRes)) images.push(highRes);
    }
  });
  return images;
}
```

### Step 4: Close Browser

```
mcp__playwright__browser_close
```

### Step 5: Download Images with Python

Use the extracted URLs to download images:

```python
import requests
for i, url in enumerate(image_urls):
    resp = requests.get(url, headers={'User-Agent': '...'})
    with open(f'output/{suburb}/{id}/images/image_{i}.jpg', 'wb') as f:
        f.write(resp.content)
```

### Step 6: Save Metadata

Create `output/<suburb>/<property-id>/metadata.json` with:

```json
{
  "id": "150522792",
  "source": "realestate",
  "url": "https://www.realestate.com.au/...",
  "address": { "full": "...", "suburb": "...", ... },
  "price": { "display": "Contact Agent", ... },
  "attributes": { "bedrooms": 2, "bathrooms": 2, ... },
  "features": [...],
  "description": "...",
  "agent": { "name": "...", "agency": "..." },
  "images": ["images/image_0.jpg", ...],
  "inspections": [],
  "analysis": { "score": null }
}
```

### Step 7: Confirm Success

Report to user:
- Property ID and address
- Key details (beds, baths, price)
- Number of images downloaded
- Path where saved

## Example

User: `/property:scrape-realestate https://www.realestate.com.au/property-apartment-nsw-mascot-150522792`

Result:
```
Scraped: 34/330 King Street, Mascot NSW 2020
- 2 bed, 2 bath, 2 car
- Price: Contact Agent
- Agent: Fanfan (Ruby) Sui @ Successful Property Group
- Images: 1 downloaded
Saved to: output/Mascot/150522792/
```

## Notes

- This command is specifically for realestate.com.au (uses Playwright MCP to bypass Kasada)
- For domain.com.au, use `/property:scrape` which works with regular HTTP requests
- The Playwright MCP runs a real browser, so it's slower but reliable
- Image URLs are extracted from HTML and downloaded via Python for better quality
