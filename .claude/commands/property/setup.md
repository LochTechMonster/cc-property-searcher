---
name: setup
description: Interactive setup wizard - configure Gmail credentials and property preferences
---

# Property Analyzer Setup

Run the interactive setup wizard to configure this project.

## Instructions

1. Run the setup script:

```bash
python setup.py
```

2. The wizard will guide you through:
   - **Gmail IMAP setup** - Enter your email and app password
   - **Email filters** - Configure which labels/senders to monitor
   - **Connection test** - Verify credentials work
   - **Preferences quiz** - Answer questions about what you want in a property

3. Files created:
   - `credentials.yaml` - Your Gmail credentials (gitignored, never committed)
   - `preferences.md` - Your customized property preferences

## After Setup

Run the preloader to fetch properties:
```bash
./preload.sh
```

Then analyze with:
```
/property:process-preloaded
```

## Re-running Setup

You can run setup again anytime to update credentials or preferences.
Alternatively, edit `preferences.md` directly for preference changes.
