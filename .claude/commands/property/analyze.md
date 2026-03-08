---
description: Analyze a scraped property with Claude vision against preferences
---

# Analyze Property

Analyzes a scraped property using Claude's judgment. Reads actual images, evaluates against preferences, and provides nuanced assessments.

## Arguments

$ARGUMENTS

**Required:** Path to property directory (e.g., `output/hurstville/2020631440`)

## How to Analyze

### 1. Load the Data

Read the property's `metadata.json`:
```
output/<suburb>/<property-id>/metadata.json
```

Read the user's preferences:
```
preferences.md
```

### 2. View All Images

Read each image in `output/<suburb>/<property-id>/images/` to visually inspect:
- Living areas (size, layout, natural light)
- Kitchen (size, island bench, dishwasher, storage)
- Bedrooms (size, could second bedroom be a study?)
- Bathrooms (condition, bathtub vs shower)
- Balcony/outdoor space
- Building exterior (style, age, density)
- Any red flags or standout features

### 3. Score Using Judgment

Provide a score out of 100 based on holistic assessment, not formulas.

**Scoring guide:**
- **85-100**: Exceptional match - hits most preferences, minimal compromises
- **70-84**: Good match - solid fundamentals, some missing preferences
- **55-69**: Okay - liveable but notable gaps vs preferences
- **40-54**: Below average - significant compromises needed
- **Below 40**: Poor match - doesn't align with preferences

### 4. Write Assessment

Structure your analysis:

```markdown
## [Address]

### My Score: **XX/100** — [One-line summary]

---

### The Good
[What matches preferences, what stands out positively]

### The Concerns
[What's missing vs preferences, red flags in images]

### Location Context
[Suburb: transport, amenities, growth potential]

### Price Reality Check
[Is the price reasonable?]

### Bottom Line
[Who is this property good for?]
```

### 5. Save Report

Save to `output/<suburb>/<property-id>/report.md` and update `metadata.json` with score.

## Key Preferences to Evaluate

**High Priority:**
- Study or WFH space
- Second bathroom
- Air conditioning
- Proximity to station
- Large internal area (>90 sqm)

**Check in Images:**
- Is there actually a dishwasher?
- AC units - split system or ducted?
- Real size of rooms vs wide-angle lens distortion
- Building age and style
