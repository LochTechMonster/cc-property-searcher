---
description: Get property recommendations - review all analyzed properties and suggest top picks
---

## Arguments

$ARGUMENTS

## Instructions

Generate a shortlist of recommended properties by:

1. **Gather data**: Use `mcp__property__list_properties` with `min_score: 60` to get analyzed properties

2. **Read reports**: For each property in the list, use `mcp__property__get_property_report` to get full analysis

3. **Read preferences**: Read `preferences.md` to understand user priorities

4. **Generate shortlist** with this structure:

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

## Recommended Actions

1. [Specific next step]
```

5. **Save output**: Write the shortlist to `output/SHORTLIST.md`
