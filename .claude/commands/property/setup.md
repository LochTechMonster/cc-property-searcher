---
name: setup
description: Interactive setup wizard - configure Gmail credentials and property preferences
---

# Property Analyzer Setup Wizard

Guide the user through setting up this project interactively.

## Phase 1: Check Dependencies

Run this to check/install Python dependencies:

```bash
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt
echo "Dependencies ready"
```

## Phase 2: Gmail Credentials

Ask the user for their Gmail credentials using AskUserQuestion. Explain:
- They need a Gmail account (can create one just for property alerts)
- Must enable 2-factor authentication
- Create an App Password at https://myaccount.google.com/apppasswords
- App password is 16 characters like "abcd efgh ijkl mnop"

Get these values:
1. Gmail address
2. App password (16 chars)

## Phase 3: Email Configuration

Ask which property sites they use:
- realestate.com.au
- domain.com.au

Ask which Gmail label contains their alerts (default: INBOX)

## Phase 4: Test Connection

Write credentials.yaml with their values, then test the connection:

```python
from imapclient import IMAPClient
import sys

email = sys.argv[1]
password = sys.argv[2]

try:
    with IMAPClient("imap.gmail.com", ssl=True) as client:
        client.login(email, password)
        print("SUCCESS")
except Exception as e:
    print(f"FAILED: {e}")
```

If it fails, help them troubleshoot.

## Phase 5: Property Preferences Quiz

Use AskUserQuestion to discover what the user is looking for. Don't assume any particular property type.

### Property Type & Basics
Ask open-ended questions to understand what they're searching for:

1. "What type of property are you looking for?"
   - Options: Apartment, Townhouse, House, Villa/Duplex, Any/Flexible

2. "How many bedrooms do you need?"
   - Options: 1, 2, 3, 4+, Flexible

3. "How many bathrooms do you need?"
   - Options: 1, 1.5+, 2+, Flexible

### Must-Have Features
Ask what features are essential (deal-breakers if missing). Use multiSelect:

"Which features are MUST-HAVES for you? (select all that apply)"
- Air conditioning
- Parking space
- Outdoor space (balcony/courtyard/garden)
- Study/home office space
- Storage/lock-up
- Pet-friendly
- Wheelchair accessible
- None of these are deal-breakers

### Strong Preferences
"Which features are STRONG PREFERENCES? (nice to have but not deal-breakers)"
- Modern kitchen
- Multiple bathrooms
- Internal laundry
- Natural light / north aspect
- Low strata fees
- Recently renovated
- Separate living/dining
- Built-in wardrobes

### Location & Commute
1. "How important is proximity to public transport?"
   - Essential (< 5 min walk)
   - Important (< 10 min walk)
   - Somewhat important (< 15 min)
   - Not important

2. "What's your main commute destination?" (free text, e.g., "Sydney CBD", "Parramatta")

3. "Any location factors to consider?" (multiSelect)
   - Quiet street preferred
   - Near schools
   - Near shops/cafes
   - Avoid main roads
   - Suburb growth potential
   - Rental yield potential

### Deal-Breakers (Things to Avoid)
"Are there things you want to AVOID?" (multiSelect)
- Ground floor apartments
- Busy roads
- Near train tracks
- High-rise buildings
- Old/unrenovated properties
- High strata fees
- Heritage listings

### Size & Budget Context
1. "Do you have a minimum size requirement?"
   - Options: No minimum, > 60 sqm, > 80 sqm, > 100 sqm, > 150 sqm

2. "Any other preferences or context Claude should know?" (free text)
   - Let them add anything not covered above

## Phase 6: Generate Files

Based on their answers, generate:

1. `credentials.yaml`:
```yaml
gmail:
  email: "their-email@gmail.com"
  app_password: "their-app-password"
```

2. `preferences.md` - Generate a customized preferences file based on their answers:
   - Must-Haves section with their deal-breakers
   - Strong Preferences section
   - Nice-to-Haves section
   - Things to Avoid section
   - Location Factors section
   - Keep the Configuration yaml block and Scoring Guide sections

Structure the preferences naturally based on what they said - don't force categories that don't apply to their search.

## Phase 7: Summary

Tell them setup is complete and show next steps:
- Run `./preload.sh` to fetch properties
- Use `/property:process-preloaded` to analyze

## Important

- Use AskUserQuestion for ALL preference questions - do not use Python input()
- Batch questions sensibly (2-4 per AskUserQuestion call)
- Use multiSelect: true for questions where multiple answers make sense
- Write files using the Write tool
- Only use Bash/Python for technical tasks (dependency install, connection test)
- Be flexible - let the user's answers drive the preferences, don't assume property type
