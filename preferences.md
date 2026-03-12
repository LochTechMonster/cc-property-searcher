# Property Search Preferences

This file configures the property email analyzer. Claude reads these preferences when scoring properties.

---

## My Preferences

These are subjective guidelines - Claude will interpret them and adjust based on context.

### Must-Haves (High Priority)

| Feature | Notes |
|---------|-------|
| **Air Conditioning** | Essential. If missing, check if it can be installed (strata rules, cost) |
| **Second Bathroom** | Highly desirable - convenience factor |
| **Proximity to Station** | < 8 min walk acceptable, < 5 min ideal |

### Strong Preferences

| Feature | Notes |
|---------|-------|
| **Study / Home Office** | Valuable - adds flexibility for WFH. A large master bedroom could be an alternative |
| **Large Internal Area** | Prefer > 90 sqm, but consider layout quality over raw numbers |
| **Large Kitchen** | Open plan or spacious. Island bench is a plus |
| **Balcony** | Outdoor space is valuable |

### Nice-to-Haves

| Feature | Notes |
|---------|-------|
| Third Bedroom | Bonus - flexibility for guests, office, or future needs |
| Townhouse | Acceptable for more space, but unlikely under $1M |
| Butler's Pantry | Adds kitchen functionality and storage |
| North Aspect | Natural light preference |
| Low Strata | Prefer < $1,400/quarter, but consider what's included |

### Context-Dependent

| Feature | Notes |
|---------|-------|
| Multi-level | Can be positive (more space) or negative (accessibility) |
| Ground Floor | Usually negative (privacy, noise) unless has courtyard |

### Location Factors

| Factor | Notes |
|--------|-------|
| Train to Circular Quay | Shorter is better - consider express vs all-stops lines |
| Suburb Growth Potential | Consider upcoming infrastructure, gentrification trends |
| Rental Yield | Consider if property could be rented temporarily |

---

## Configuration

```yaml
gmail:
  enabled: true
  method: "imap"
  imap_server: "imap.gmail.com"
  # Credentials loaded from credentials.yaml (see credentials.yaml.example)
  labels:
    - "INBOX"
  senders:
    - "no-reply@realestate.com.au"
    - "noreply@domain.com.au"
    - "alerts@domain.com.au"
    - "HomeAlert@replies.domain.com.au"
    - "email@campaign.realestate.com.au"

scraping:
  request_delay: 1.5          # Seconds between requests
  use_playwright: "fallback"  # "never" | "fallback" | "always"
  image_limit: 20             # Max images to download per property

analysis:
  min_score_for_summary: 60   # Minimum score to include in summary
```

---

## Scoring Guide

When Claude analyzes a property, it produces TWO scores:

### Criteria Score (0-100)
Objective assessment against the preferences checklist above.

| Score | Meaning |
|-------|---------|
| **85-100** | Exceptional match - hits most preferences, minimal compromises |
| **70-84** | Good match - solid fundamentals, some gaps |
| **55-69** | Okay - liveable but notable compromises |
| **40-54** | Below average - significant issues |
| **< 40** | Poor match - doesn't align with preferences |

### Vibe Score (1-10)
Subjective assessment of intangibles that the checklist doesn't capture:

| Factor | What to Consider |
|--------|------------------|
| **"Would I live here?"** | Gut feel - does it feel like a home you'd enjoy? |
| **Value for money** | Priced well vs overpriced for what you get |
| **Presentation quality** | Well-maintained vs tired, dated, needs work |
| **Layout efficiency** | Smart use of space vs awkward dead zones |
| **Natural light / outlook** | Bright and airy vs dark and boxed in |
| **Livability intangibles** | Flow between rooms, storage, practical daily use |
| **Upside potential** | Could minor work (paint, floors) unlock value? |

### Flags
Tag properties with warning or bonus flags:

| Flag | Meaning |
|------|---------|
| `⚠️ RENO NEEDED` | Bathroom/kitchen looks dated, tired, or unmaintained |
| `⚠️ RED FLAGS` | Misleading photos, hidden issues, suspicious listing |
| `⚠️ NOISE RISK` | Near railway, main road, flight path |
| `⚠️ LIMITED PHOTOS` | Not enough images to properly assess |
| `✨ UNDERPRICED` | Appears to be good value vs comparables |
| `✨ MOVE-IN READY` | Immaculate presentation, nothing to do |
| `✨ UPSIDE POTENTIAL` | Minor improvements could add significant value |

### Final Score Formula
```
Final Score = Criteria Score + (Vibe Score - 5)
```
A vibe score of 5 is neutral. Higher adds points, lower subtracts.

Example: Criteria 75, Vibe 8 → Final = 75 + (8-5) = **78**

