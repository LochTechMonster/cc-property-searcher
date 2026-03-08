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
| **Proximity to Station** | Ideally < 5 min walk |

### Strong Preferences

| Feature | Notes |
|---------|-------|
| **Study / Home Office** | Valuable - adds flexibility for WFH. A large master bedroom could be an alternative |
| **Large Internal Area** | Prefer > 90 sqm, but consider layout quality over raw numbers |
| **Large Kitchen** | Open plan or spacious. Island bench is a plus |
| **Balcony** | Outdoor space is valuable |
| **Dishwasher** | If missing, check if space/plumbing exists to add one |

### Nice-to-Haves

| Feature | Notes |
|---------|-------|
| Third Bedroom | Bonus - flexibility for guests, office, or future needs |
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

When Claude analyzes a property, scores mean:

| Score | Meaning |
|-------|---------|
| **85-100** | Exceptional match - hits most preferences, minimal compromises |
| **70-84** | Good match - solid fundamentals, some gaps |
| **55-69** | Okay - liveable but notable compromises |
| **40-54** | Below average - significant issues |
| **< 40** | Poor match - doesn't align with preferences |
