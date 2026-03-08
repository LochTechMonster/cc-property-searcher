---
description: Analyze a scraped property with Claude vision against preferences
---

# Analyze Property

Analyzes a scraped property using a dedicated agent in a fresh context. The agent reads actual images, evaluates against preferences, and provides unbiased assessments.

## Arguments

$ARGUMENTS

**Required:** Path to property directory (e.g., `output/hurstville/2020631440`)

## Instructions

Use the Agent tool to spawn a `property-analyzer` agent:

```
Agent tool:
  subagent_type: property-analyzer
  prompt: "Analyze the property at {path}. Read all images, compare against preferences.md, and write a detailed report to {path}/report.md"
```

The agent runs in a fresh context, ensuring:
- No bias from previous analyses
- Full attention to this specific property
- Independent image review

## After Analysis

1. Read the generated `{path}/report.md` and summarize key findings to the user
2. Mention the score and main pros/cons
3. Suggest next steps:
   - `/property:shortlist` to compare against other properties
   - Inspect in person if score >= 70
