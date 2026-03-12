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

Use AskUserQuestion to ask about their preferences. Group into batches of 2-4 questions.

### Must-Haves
- Is air conditioning essential?
- Do you need a second bathroom?
- How close to a train station? (< 5 min / < 8 min / < 15 min / doesn't matter)

### Strong Preferences
- Do you work from home / need a study?
- Minimum internal size? (> 100 sqm / > 90 sqm / > 80 sqm / no preference)
- Is a good-sized kitchen important?
- Do you want a balcony/outdoor space?

### Nice-to-Haves
- Would a third bedroom be a bonus?
- Would you consider a townhouse?
- Is north-facing aspect important?
- Strata fee preference? (< $1000 / < $1400 / < $2000 / no preference)

### Location
- What's your commute destination? (for scoring travel times)
- Consider suburb growth potential in scoring?
- Consider rental yield (investment potential)?

## Phase 6: Generate Files

Based on their answers, generate:

1. `credentials.yaml`:
```yaml
gmail:
  email: "their-email@gmail.com"
  app_password: "their-app-password"
```

2. `preferences.md` - Use the template structure with their answers filled in for the preference tables.

## Phase 7: Summary

Tell them setup is complete and show next steps:
- Run `./preload.sh` to fetch properties
- Use `/property:process-preloaded` to analyze

## Important

- Use AskUserQuestion for ALL preference questions - do not use Python input()
- Batch questions sensibly (2-4 per AskUserQuestion call)
- Write files using the Write tool
- Only use Bash/Python for technical tasks (dependency install, connection test)
