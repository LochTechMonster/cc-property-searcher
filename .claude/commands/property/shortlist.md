---
description: Get property recommendations - review all analyzed properties and suggest top picks
---

# Property Shortlist

Reviews all analyzed properties and provides recommendations based on preferences.

## Arguments

$ARGUMENTS

## How to Generate Shortlist

### 1. Gather All Properties

List all property directories in `output/`:
```
output/<suburb>/<property-id>/
```

For each property, read:
- `metadata.json` - scores, attributes, price
- `report.md` - detailed analysis (if exists)

Also read `preferences.md` for user priorities.

### 2. Filter and Rank

**Minimum threshold**: Only include properties with score >= 60

**Ranking factors**:
- Score (primary)
- Price value (score relative to price)
- Location convenience (train time to CBD)
- Upside potential (renovation opportunity, growth suburb)

### 3. Generate Shortlist

Structure output:

```markdown
# Property Shortlist

*Generated [date] from [X] analyzed properties*

---

## Top Picks (Worth Inspecting)

### 1. [Address] — Score: XX/100
**Price:** $XXXk | **Beds/Baths:** X/X

**Why it stands out:**
- [Key strength 1]
- [Key strength 2]

**Watch out for:**
- [Main concern]

---

## Honorable Mentions

| Address | Score | Price | Key Trade-off |
|---------|-------|-------|---------------|

---

## Skip These

| Address | Score | Why Skip |
|---------|-------|----------|

---

## Market Observations

- [Patterns noticed across listings]
- [Price trends]
- [What's missing vs preferences]

---

## Recommended Actions

1. [Specific next step]
```

### 4. Save Output

Save the shortlist to `output/SHORTLIST.md`.

## Comparison Criteria

**Value Assessment:**
- Score per $100k of price
- Size per $100k (sqm/$)

**Lifestyle Fit:**
- WFH needs
- Outdoor space
- Commute convenience

**Risk Factors:**
- Building age/style
- Ground floor concerns
- Missing essentials
