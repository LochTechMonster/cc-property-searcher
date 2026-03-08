---
name: shortlist
description: Review all analyzed properties and provide a shortlist with recommendations
user-invocable: true
---

# Property Shortlist

Reviews all analyzed properties and provides recommendations based on your preferences.

## Usage

```
/shortlist
```

Or ask: "which properties should I inspect?" or "give me your top picks"

## How to Generate Shortlist

### 1. Gather All Properties

List all property directories in `output/`:
```
output/<suburb>/<property-id>/
```

For each property, read:
- `metadata.json` - scores, attributes, price
- `report.md` - detailed analysis (if exists)

### 2. Filter and Rank

**Minimum threshold**: Only include properties with score >= 60 (configurable in preferences.md)

**Ranking factors**:
- Score (primary)
- Price value (score relative to price)
- Location convenience (train time to CBD)
- Upside potential (renovation opportunity, growth suburb)

### 3. Generate Shortlist

Structure your output like this:

```markdown
# Property Shortlist

*Generated [date] from [X] analyzed properties*

---

## Top Picks (Worth Inspecting)

### 1. [Address] — Score: XX/100
**Price:** $XXXk | **Size:** XX sqm | **Beds/Baths:** X/X

**Why it stands out:**
- [Key strength 1]
- [Key strength 2]

**Watch out for:**
- [Main concern]

**Verdict:** [One sentence recommendation]

---

### 2. [Next property...]

---

## Honorable Mentions

Properties that are solid but have notable compromises:

| Address | Score | Price | Key Trade-off |
|---------|-------|-------|---------------|
| ... | ... | ... | ... |

---

## Skip These

Properties below threshold or with deal-breakers:

| Address | Score | Why Skip |
|---------|-------|----------|
| ... | ... | ... |

---

## Market Observations

- [Pattern you noticed across listings]
- [Price trends]
- [What's missing in the market vs your preferences]

---

## Recommended Actions

1. [Specific next step, e.g., "Inspect the Hurstville property this weekend"]
2. [Another action]
```

### 4. Save Output

Save the shortlist to:
```
output/SHORTLIST.md
```

This file gets overwritten each time you run `/shortlist`.

## Comparison Criteria

When comparing properties, consider:

**Value Assessment:**
- Score per $100k of price
- Size per $100k (sqm/$)
- Location premium justified?

**Lifestyle Fit:**
- Which best matches WFH needs?
- Which has best outdoor space?
- Which is most convenient for commute?

**Investment Angle:**
- Rental yield potential
- Renovation upside
- Suburb growth trajectory

**Risk Factors:**
- Building age/style (strata issues?)
- Ground floor concerns
- Missing essentials that can't be added

## Example Prompts

- "Give me a shortlist of the best properties"
- "Which ones should I actually go see?"
- "Compare the top 3 properties"
- "What's the best value for money?"
- "Any properties I should skip entirely?"
