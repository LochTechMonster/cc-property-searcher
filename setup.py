#!/usr/bin/env python3
"""Interactive setup wizard for Property Email Analyzer.

Guides users through:
1. Gmail IMAP credentials setup
2. Property preference quiz
3. Configuration file generation
"""

import os
import sys
from pathlib import Path


def clear_screen():
    """Clear terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title: str):
    """Print a styled header."""
    width = 60
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width + "\n")


def print_section(title: str):
    """Print a section header."""
    print(f"\n--- {title} ---\n")


def prompt(question: str, default: str = "") -> str:
    """Prompt for input with optional default."""
    if default:
        result = input(f"{question} [{default}]: ").strip()
        return result if result else default
    return input(f"{question}: ").strip()


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """Prompt for yes/no answer."""
    suffix = "[Y/n]" if default else "[y/N]"
    answer = input(f"{question} {suffix}: ").strip().lower()
    if not answer:
        return default
    return answer in ("y", "yes")


def prompt_choice(question: str, options: list[str], default: int = 0) -> int:
    """Prompt for a choice from options."""
    print(question)
    for i, opt in enumerate(options):
        marker = ">" if i == default else " "
        print(f"  {marker} {i + 1}. {opt}")

    while True:
        answer = input(f"Enter choice [1-{len(options)}] (default: {default + 1}): ").strip()
        if not answer:
            return default
        try:
            choice = int(answer) - 1
            if 0 <= choice < len(options):
                return choice
        except ValueError:
            pass
        print(f"Please enter a number between 1 and {len(options)}")


def prompt_number(question: str, default: int, min_val: int = 0, max_val: int = 100) -> int:
    """Prompt for a number within range."""
    while True:
        answer = input(f"{question} [{default}]: ").strip()
        if not answer:
            return default
        try:
            num = int(answer)
            if min_val <= num <= max_val:
                return num
            print(f"Please enter a number between {min_val} and {max_val}")
        except ValueError:
            print("Please enter a valid number")


def setup_credentials() -> dict:
    """Guide user through Gmail IMAP setup."""
    print_header("Gmail IMAP Setup")

    print("To fetch property alerts, we need access to your Gmail account.")
    print("You'll need to:")
    print("  1. Use a Gmail account (or create one for property alerts)")
    print("  2. Enable 2-factor authentication")
    print("  3. Create an App Password at:")
    print("     https://myaccount.google.com/apppasswords")
    print()
    print("The app password is a 16-character code like 'abcd efgh ijkl mnop'")
    print("(spaces don't matter)")
    print()

    email = prompt("Gmail address")
    while not email or "@" not in email:
        print("Please enter a valid email address")
        email = prompt("Gmail address")

    print()
    app_password = prompt("App password (16 characters, spaces ok)")
    # Remove spaces from app password
    app_password = app_password.replace(" ", "")
    while len(app_password) != 16:
        print(f"App password should be 16 characters (you entered {len(app_password)})")
        app_password = prompt("App password").replace(" ", "")

    return {"email": email, "app_password": app_password}


def setup_email_filters() -> dict:
    """Configure email label and sender filters."""
    print_section("Email Filters")

    print("Which Gmail label contains your property alerts?")
    print("(Use 'INBOX' if you haven't set up filters)")
    label = prompt("Gmail label", "INBOX")

    print()
    print("Which property sites are you using?")
    use_realestate = prompt_yes_no("realestate.com.au alerts?", True)
    use_domain = prompt_yes_no("domain.com.au alerts?", True)

    senders = []
    if use_realestate:
        senders.extend([
            "no-reply@realestate.com.au",
            "email@campaign.realestate.com.au",
        ])
    if use_domain:
        senders.extend([
            "noreply@domain.com.au",
            "alerts@domain.com.au",
            "HomeAlert@replies.domain.com.au",
        ])

    return {"labels": [label], "senders": senders}


def quiz_preferences() -> dict:
    """Interactive quiz to determine property preferences."""
    print_header("Property Preferences Quiz")

    print("Let's figure out what you're looking for in a property.")
    print("Answer these questions to customize your scoring criteria.\n")

    prefs = {
        "must_haves": [],
        "strong_preferences": [],
        "nice_to_haves": [],
        "context_dependent": [],
        "location": {},
    }

    # --- Must Haves ---
    print_section("Must-Haves (Deal Breakers)")

    if prompt_yes_no("Is air conditioning essential?", True):
        prefs["must_haves"].append({
            "feature": "Air Conditioning",
            "notes": "Essential. If missing, check if it can be installed (strata rules, cost)"
        })

    if prompt_yes_no("Do you need a second bathroom?", True):
        prefs["must_haves"].append({
            "feature": "Second Bathroom",
            "notes": "Highly desirable - convenience factor"
        })

    print()
    station_time = prompt_choice(
        "How close to a train station?",
        ["< 5 min walk (essential)", "< 8 min walk (acceptable)", "< 15 min walk", "Doesn't matter"],
        1
    )
    if station_time < 3:
        notes_map = {
            0: "Must be < 5 min walk",
            1: "< 8 min walk acceptable, < 5 min ideal",
            2: "< 15 min walk acceptable"
        }
        prefs["must_haves"].append({
            "feature": "Proximity to Station",
            "notes": notes_map[station_time]
        })

    # --- Strong Preferences ---
    print_section("Strong Preferences")

    if prompt_yes_no("Do you work from home / need a study?", True):
        prefs["strong_preferences"].append({
            "feature": "Study / Home Office",
            "notes": "Valuable - adds flexibility for WFH. A large master bedroom could be an alternative"
        })

    print()
    size_pref = prompt_choice(
        "Minimum internal size preference?",
        ["> 100 sqm", "> 90 sqm", "> 80 sqm", "No strong preference"],
        1
    )
    if size_pref < 3:
        size_map = {0: "> 100 sqm", 1: "> 90 sqm", 2: "> 80 sqm"}
        prefs["strong_preferences"].append({
            "feature": "Large Internal Area",
            "notes": f"Prefer {size_map[size_pref]}, but consider layout quality over raw numbers"
        })

    if prompt_yes_no("Is a good-sized kitchen important?", True):
        prefs["strong_preferences"].append({
            "feature": "Large Kitchen",
            "notes": "Open plan or spacious. Island bench is a plus"
        })

    if prompt_yes_no("Do you want a balcony/outdoor space?", True):
        prefs["strong_preferences"].append({
            "feature": "Balcony",
            "notes": "Outdoor space is valuable"
        })

    # --- Nice to Haves ---
    print_section("Nice-to-Haves")

    if prompt_yes_no("Would a third bedroom be a bonus?", False):
        prefs["nice_to_haves"].append({
            "feature": "Third Bedroom",
            "notes": "Bonus - flexibility for guests, office, or future needs"
        })

    if prompt_yes_no("Would you consider a townhouse?", False):
        prefs["nice_to_haves"].append({
            "feature": "Townhouse",
            "notes": "Acceptable for more space, but check price range"
        })

    if prompt_yes_no("Is north-facing aspect important for light?", True):
        prefs["nice_to_haves"].append({
            "feature": "North Aspect",
            "notes": "Natural light preference"
        })

    print()
    strata_pref = prompt_choice(
        "Strata fee preference (per quarter)?",
        ["< $1,000", "< $1,400", "< $2,000", "No strong preference"],
        1
    )
    if strata_pref < 3:
        strata_map = {0: "< $1,000/quarter", 1: "< $1,400/quarter", 2: "< $2,000/quarter"}
        prefs["nice_to_haves"].append({
            "feature": "Low Strata",
            "notes": f"Prefer {strata_map[strata_pref]}, but consider what's included"
        })

    # --- Context Dependent ---
    print_section("Context-Dependent Factors")

    multi_level = prompt_choice(
        "How do you feel about multi-level apartments/townhouses?",
        ["Positive (more space)", "Negative (accessibility concerns)", "Depends on layout"],
        2
    )
    prefs["context_dependent"].append({
        "feature": "Multi-level",
        "notes": ["Positive - more space and separation",
                  "Negative - accessibility/stairs concern",
                  "Can be positive (more space) or negative (accessibility)"][multi_level]
    })

    ground_floor = prompt_choice(
        "How about ground floor apartments?",
        ["Prefer (easy access, courtyard)", "Avoid (privacy, noise)", "Depends on the property"],
        1
    )
    prefs["context_dependent"].append({
        "feature": "Ground Floor",
        "notes": ["Preferred - easy access, often has courtyard",
                  "Usually negative (privacy, noise) unless has courtyard",
                  "Depends - consider privacy, courtyard, noise"][ground_floor]
    })

    # --- Location ---
    print_section("Location Priorities")

    print("What's your target commute destination? (for scoring commute times)")
    commute_dest = prompt("Destination", "Circular Quay")
    prefs["location"]["commute_destination"] = commute_dest

    if prompt_yes_no("Consider suburb growth potential in scoring?", True):
        prefs["location"]["consider_growth"] = True

    if prompt_yes_no("Consider rental yield (investment potential)?", False):
        prefs["location"]["consider_rental"] = True

    return prefs


def generate_preferences_md(prefs: dict, email_config: dict) -> str:
    """Generate preferences.md content from quiz answers."""

    def format_table(items: list[dict]) -> str:
        if not items:
            return "| (none specified) | - |\n"
        lines = []
        for item in items:
            lines.append(f"| **{item['feature']}** | {item['notes']} |")
        return "\n".join(lines) + "\n"

    # Build location factors
    location_factors = []
    if "commute_destination" in prefs["location"]:
        dest = prefs["location"]["commute_destination"]
        location_factors.append({
            "feature": f"Train to {dest}",
            "notes": "Shorter is better - consider express vs all-stops lines"
        })
    if prefs["location"].get("consider_growth"):
        location_factors.append({
            "feature": "Suburb Growth Potential",
            "notes": "Consider upcoming infrastructure, gentrification trends"
        })
    if prefs["location"].get("consider_rental"):
        location_factors.append({
            "feature": "Rental Yield",
            "notes": "Consider if property could be rented temporarily"
        })

    content = f'''# Property Search Preferences

This file configures the property email analyzer. Claude reads these preferences when scoring properties.

---

## My Preferences

These are subjective guidelines - Claude will interpret them and adjust based on context.

### Must-Haves (High Priority)

| Feature | Notes |
|---------|-------|
{format_table(prefs["must_haves"])}
### Strong Preferences

| Feature | Notes |
|---------|-------|
{format_table(prefs["strong_preferences"])}
### Nice-to-Haves

| Feature | Notes |
|---------|-------|
{format_table(prefs["nice_to_haves"])}
### Context-Dependent

| Feature | Notes |
|---------|-------|
{format_table(prefs["context_dependent"])}
### Location Factors

| Factor | Notes |
|--------|-------|
{format_table(location_factors)}
---

## Configuration

```yaml
gmail:
  enabled: true
  method: "imap"
  imap_server: "imap.gmail.com"
  # Credentials loaded from credentials.yaml (see credentials.yaml.example)
  labels:
    - "{email_config['labels'][0]}"
  senders:
'''

    for sender in email_config["senders"]:
        content += f'    - "{sender}"\n'

    content += '''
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
'''

    return content


def generate_credentials_yaml(creds: dict) -> str:
    """Generate credentials.yaml content."""
    return f'''# Gmail IMAP credentials (DO NOT COMMIT)
gmail:
  email: "{creds['email']}"
  app_password: "{creds['app_password']}"
'''


def check_dependencies():
    """Check if dependencies are installed."""
    print_section("Checking Dependencies")

    venv_path = Path(".venv")
    if not venv_path.exists():
        print("Virtual environment not found. Creating...")
        os.system(f"{sys.executable} -m venv .venv")

    # Check for required packages
    python = ".venv/bin/python" if os.name != "nt" else ".venv\\Scripts\\python.exe"
    pip = ".venv/bin/pip" if os.name != "nt" else ".venv\\Scripts\\pip.exe"

    if not Path(python).exists():
        print("ERROR: Failed to create virtual environment")
        return False

    print("Installing dependencies...")
    result = os.system(f"{pip} install -q -r requirements.txt 2>/dev/null")
    if result != 0:
        print("WARNING: Some dependencies may not have installed correctly")
        print(f"Run: {pip} install -r requirements.txt")
    else:
        print("Dependencies installed successfully")

    return True


def test_connection(creds: dict) -> bool:
    """Test IMAP connection with provided credentials."""
    print_section("Testing Connection")
    print("Connecting to Gmail IMAP...")

    try:
        from imapclient import IMAPClient

        with IMAPClient("imap.gmail.com", ssl=True) as client:
            client.login(creds["email"], creds["app_password"])
            print("✓ Successfully connected to Gmail!")

            # Check for folders
            folders = client.list_folders()
            folder_names = [f[2] for f in folders]
            print(f"✓ Found {len(folder_names)} folders")

            return True

    except Exception as e:
        print(f"✗ Connection failed: {e}")
        print()
        print("Common issues:")
        print("  - App password incorrect (should be 16 chars, no spaces)")
        print("  - 2-factor authentication not enabled")
        print("  - App password not created for 'Mail'")
        return False


def main():
    """Run the setup wizard."""
    clear_screen()

    print_header("Property Email Analyzer Setup")
    print("This wizard will help you configure the property analyzer.")
    print("You can re-run this anytime to update your preferences.")
    print()

    if not prompt_yes_no("Ready to begin?", True):
        print("\nSetup cancelled. Run again when ready.")
        return

    # Check/install dependencies
    check_dependencies()

    # Step 1: Gmail credentials
    creds = setup_credentials()

    # Step 2: Email filters
    email_config = setup_email_filters()

    # Step 3: Test connection
    print()
    if prompt_yes_no("Test Gmail connection now?", True):
        # Need to save credentials first for the test
        creds_content = generate_credentials_yaml(creds)
        Path("credentials.yaml").write_text(creds_content)

        if not test_connection(creds):
            if not prompt_yes_no("Continue anyway?", False):
                print("\nFix credentials and run setup again.")
                return
    else:
        # Save credentials
        creds_content = generate_credentials_yaml(creds)
        Path("credentials.yaml").write_text(creds_content)

    # Step 4: Preferences quiz
    print()
    if prompt_yes_no("Take the preferences quiz? (recommended)", True):
        prefs = quiz_preferences()
    else:
        # Default preferences
        prefs = {
            "must_haves": [
                {"feature": "Air Conditioning", "notes": "Essential"},
                {"feature": "Second Bathroom", "notes": "Highly desirable"},
                {"feature": "Proximity to Station", "notes": "< 10 min walk"},
            ],
            "strong_preferences": [
                {"feature": "Study / Home Office", "notes": "Valuable for WFH"},
                {"feature": "Large Kitchen", "notes": "Open plan preferred"},
            ],
            "nice_to_haves": [
                {"feature": "Balcony", "notes": "Outdoor space"},
                {"feature": "North Aspect", "notes": "Natural light"},
            ],
            "context_dependent": [
                {"feature": "Ground Floor", "notes": "Depends on courtyard/privacy"},
            ],
            "location": {"commute_destination": "CBD"},
        }

    # Generate and save preferences.md
    prefs_content = generate_preferences_md(prefs, email_config)
    Path("preferences.md").write_text(prefs_content)

    # Summary
    clear_screen()
    print_header("Setup Complete!")

    print("Files created/updated:")
    print("  ✓ credentials.yaml     - Your Gmail credentials (gitignored)")
    print("  ✓ preferences.md       - Your property preferences")
    print()
    print("Next steps:")
    print("  1. Set up Gmail filters to label property alert emails")
    print("  2. Run the preloader to fetch properties:")
    print("     ./preload.sh")
    print()
    print("  3. In Claude Code, analyze with:")
    print("     /property:process-preloaded")
    print()
    print("To update preferences later, run this setup again or edit preferences.md directly.")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled.")
        sys.exit(1)
