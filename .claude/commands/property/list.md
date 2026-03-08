---
description: List all saved properties with optional filters
---

## Arguments

$ARGUMENTS

## Instructions

Use the `mcp__property__list_properties` tool to list saved properties.

**Parameters:**
- `suburb`: Filter by suburb name (optional)
- `min_score`: Minimum score filter (default: 0)

Parse `$ARGUMENTS`:
- If it's a suburb name (text), use as `suburb` filter
- If it's a number, use as `min_score` filter
- Can combine both: `/property:list hurstville 70`

**Examples:**
- `/property:list` → all properties
- `/property:list hurstville` → only Hurstville properties
- `/property:list 70` → only score >= 70
- `/property:list marrickville 60` → Marrickville, score >= 60

Present results as a table with:
- Address
- Score
- Price
- Beds/Baths
- Path to report
