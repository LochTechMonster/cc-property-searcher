---
name: analyze-property
description: Analyze a scraped property with Claude-driven scoring based on images and preferences
user-invocable: true
---

# Analyze Property

Analyzes a scraped property using Claude's judgment rather than rigid algorithms. Reads actual images, evaluates against your preferences, and provides nuanced assessments.

## Usage

```
/analyze-property output/hurstville/2020631440
```

Or just ask: "analyze the hurstville property"

## How to Analyze

When analyzing a property, follow these steps:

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

Structure your analysis like this:

```markdown
## [Address]

### My Score: **XX/100** — [One-line summary]

---

### The Good
[What matches preferences, what stands out positively]
[Reference specific images when relevant]

### The Concerns
[What's missing vs preferences]
[Red flags spotted in images]
[Things to verify with agent]

### Location Context
[Suburb considerations: transport, amenities, growth potential]

### Price Reality Check
[Is the price reasonable for what you get?]

### Bottom Line
[Who is this property good for? Not ideal for?]
```

### 5. Save Report

Save the assessment to:
```
output/<suburb>/<property-id>/report.md
```

Update `metadata.json` with the new score.

## Key Preferences to Evaluate

From preferences.md, pay special attention to:

**High Priority:**
- Study or WFH space (check if 2nd bedroom could work)
- Second bathroom
- Air conditioning (look for units in images)
- Proximity to station
- Large internal area (>90 sqm preferred)

**Medium Priority:**
- Large kitchen with island
- Balcony/outdoor space
- Dishwasher (check kitchen images carefully)
- North aspect / natural light
- Low strata fees

**Check in Images:**
- Is there actually a dishwasher? (often not visible in listings)
- AC units - split system or ducted?
- Real size of rooms vs wide-angle lens distortion
- Building age and style
- Quality of finishes

## Example Prompts

- "Analyze the property at output/marrickville/12345678"
- "Score the hurstville apartment based on my preferences"
- "Review the images for that domain property and tell me what you think"
- "Is there a dishwasher in that wolli creek apartment?"
