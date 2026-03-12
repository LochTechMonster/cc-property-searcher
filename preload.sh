#!/bin/bash
# Preload properties for Claude analysis
# Run this in terminal, then use /property:process-preloaded in Claude Code

set -e
cd "$(dirname "$0")"

# Parse arguments
DAYS=7
FROM_DAYS=0
VERBOSE=""
SINCE_LAST=""
while [[ $# -gt 0 ]]; do
    case $1 in
        --days|-d) DAYS="$2"; shift 2 ;;
        --from-days|-f) FROM_DAYS="$2"; shift 2 ;;
        --since-last|-s) SINCE_LAST="True"; shift ;;
        --verbose|-v) VERBOSE="True"; shift ;;
        --help|-h)
            echo "Usage: ./preload.sh [OPTIONS]"
            echo ""
            echo "Fetches emails and scrapes domain.com.au properties."
            echo "Saves realestate.com.au URLs for Claude to scrape with Playwright."
            echo ""
            echo "After running, use /property:process-preloaded in Claude Code."
            echo ""
            echo "Options:"
            echo "  --days N, -d N       Days to look back (default: 7)"
            echo "  --from-days N, -f N  Start from N days ago (for date ranges)"
            echo "  --since-last, -s     Only fetch emails since last successful fetch"
            echo "  --verbose, -v        Show detailed output"
            echo ""
            echo "Examples:"
            echo "  ./preload.sh                    # Last 7 days"
            echo "  ./preload.sh --days 14          # Last 14 days"
            echo "  ./preload.sh -d 14 -f 7         # Between 7-14 days ago"
            echo "  ./preload.sh --since-last       # Since last fetch"
            exit 0
            ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

# Use Python from venv directly (more portable than source activate)
PYTHON=".venv/bin/python"

if [ ! -f "$PYTHON" ]; then
    echo "Error: Python not found at $PYTHON"
    echo "Run: python -m venv .venv && .venv/bin/pip install -r requirements.txt"
    exit 1
fi

echo "╔════════════════════════════════════════════════════════════╗"
echo "║              Property Preloader                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Settings:"
echo "  • Days to look back: $DAYS"
echo "  • From days ago: $FROM_DAYS"
echo "  • Since last fetch: ${SINCE_LAST:-False}"
echo "  • Verbose mode: ${VERBOSE:-False}"
echo ""

# Run the domain pipeline and save realestate URLs
$PYTHON -c "
import json
import sys
from datetime import datetime

print('━' * 60)
print('Phase 1: Fetching from Gmail')
print('━' * 60)
print()

from scripts.config import Config
from scripts.seen import SeenProperties
from imapclient import IMAPClient
from datetime import datetime, timedelta, timezone
import time

config = Config()
seen = SeenProperties()

print('  [1/6] Loading configuration...')
gmail_config = config.gmail
print(f'        Email: {gmail_config.get(\"email\", \"not configured\")}')
print(f'        Labels: {gmail_config.get(\"labels\", [])}')
print()

print('  [2/6] Connecting to IMAP...', end=' ', flush=True)
start = time.time()
try:
    client = IMAPClient(gmail_config.get('imap_server', 'imap.gmail.com'), ssl=True)
    print(f'done ({time.time()-start:.1f}s)')
except Exception as e:
    print(f'FAILED')
    print(f'        Error: {e}')
    sys.exit(1)

print('  [3/6] Logging in...', end=' ', flush=True)
start = time.time()
try:
    client.login(gmail_config['email'], gmail_config['app_password'])
    print(f'done ({time.time()-start:.1f}s)')
except Exception as e:
    print(f'FAILED')
    print(f'        Error: {e}')
    sys.exit(1)

print('  [4/6] Searching emails...', end=' ', flush=True)
start = time.time()

# Handle --since-last option
since_last = ${SINCE_LAST:-False}
from_days = $FROM_DAYS
days = $DAYS

if since_last:
    last_fetch = seen.get_last_fetch_time()
    if last_fetch:
        days_since = (datetime.now(timezone.utc) - last_fetch).days + 1
        print(f'(since {last_fetch.strftime(\"%Y-%m-%d\")}) ', end='', flush=True)
        days = days_since
        from_days = 0
    else:
        print('(no previous fetch, using --days) ', end='', flush=True)

cutoff = datetime.now(timezone.utc) - timedelta(days=days)
end_date = datetime.now(timezone.utc) - timedelta(days=from_days) if from_days > 0 else None

all_message_ids = []
labels = gmail_config.get('labels', ['INBOX'])
for label in labels:
    try:
        client.select_folder(label, readonly=True)
        search_criteria = ['SINCE', cutoff.strftime('%d-%b-%Y')]
        if end_date:
            search_criteria.extend(['BEFORE', end_date.strftime('%d-%b-%Y')])
        msg_ids = client.search(search_criteria)
        all_message_ids.extend(msg_ids)
    except Exception as e:
        print(f'(label {label} failed: {e})')
print(f'done ({time.time()-start:.1f}s) - {len(all_message_ids)} messages')

client.logout()
print()

print('  [5/6] Extracting property URLs...')
print('        (Fetching emails, parsing HTML, resolving tracking URLs)')
start = time.time()
# Now use the full function which will re-connect but we know it works
from scripts.email_reader import fetch_property_emails
verbose = ${VERBOSE:-False}
try:
    urls = fetch_property_emails(config=config, days=days, from_days=from_days, seen=seen, verbose=verbose, progress=True)
    # Update last fetch time on success
    seen.set_last_fetch_time()
    seen.save()
    print(f'        ✓ Done ({time.time()-start:.1f}s)')
except Exception as e:
    print(f'        ✗ Error: {e}')
    sys.exit(1)

print()
print('  [6/6] Categorizing URLs...')

# Separate by source
domain_urls = [u for u in urls if 'domain.com.au' in u]
realestate_urls = [u for u in urls if 'realestate.com.au' in u]

print()
print(f'        • domain.com.au: {len(domain_urls)}')
print(f'        • realestate.com.au: {len(realestate_urls)}')
print()

if not domain_urls and not realestate_urls:
    print('No new properties found. Done!')
    sys.exit(0)

print('━' * 60)
print('Phase 2: Scraping domain.com.au')
print('━' * 60)
print()

if not domain_urls:
    print('  No domain.com.au URLs to scrape')
else:
    from scripts.scraper import scrape_and_save
    import time

    scraped_paths = []
    request_delay = config.scraping.get('request_delay', 1.5)

    for i, url in enumerate(domain_urls, 1):
        # Extract property ID from URL for display
        import re
        prop_id_match = re.search(r'-(\d{9,})(?:\?|$)', url)
        prop_id = prop_id_match.group(1) if prop_id_match else 'unknown'

        print(f'  [{i}/{len(domain_urls)}] Property {prop_id}')
        print(f'        URL: {url[:70]}...' if len(url) > 70 else f'        URL: {url}')

        try:
            prop = scrape_and_save(url, config=config)
            suburb = prop.address.suburb or 'unknown'
            path = f'output/{suburb.lower().replace(\" \", \"-\")}/{prop.id}'
            scraped_paths.append(path)

            # Mark as seen
            seen.add(prop.id, url, prop.source)
            seen.save()

            print(f'        ✓ {prop.address.full}')
            print(f'        ✓ {len(prop.images)} images downloaded')
            print(f'        → Saved to {path}/')
        except Exception as e:
            print(f'        ✗ Error: {e}')

        print()

        # Rate limiting
        if i < len(domain_urls):
            time.sleep(request_delay)

    print(f'  Scraped {len(scraped_paths)}/{len(domain_urls)} properties')

print()
print('━' * 60)
print('Phase 3: Saving pending realestate.com.au URLs')
print('━' * 60)
print()

if realestate_urls:
    with open('pending_realestate.json', 'w') as f:
        json.dump(realestate_urls, f, indent=2)
    print(f'  ✓ Saved {len(realestate_urls)} URLs to pending_realestate.json')
    print()
    for i, url in enumerate(realestate_urls, 1):
        prop_id_match = re.search(r'-(\d{9,})(?:\?|$)', url)
        prop_id = prop_id_match.group(1) if prop_id_match else 'unknown'
        print(f'    {i}. {prop_id}')
else:
    import os
    if os.path.exists('pending_realestate.json'):
        os.remove('pending_realestate.json')
    print('  No realestate.com.au URLs to save')

print()
"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Phase 4: Summary"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

$PYTHON -c "
from scripts.output import list_unanalyzed
import os

paths = list_unanalyzed()
pending_rea = os.path.exists('pending_realestate.json')

print('  Properties ready for analysis:')
if not paths:
    print('    All scraped properties already analyzed!')
else:
    print(f'    {len(paths)} unanalyzed properties')
    print()
    for p in sorted(paths)[-5:]:
        print(f'      • {p}')
    if len(paths) > 5:
        print(f'      ... and {len(paths)-5} more')

print()
if pending_rea:
    import json
    with open('pending_realestate.json') as f:
        rea_urls = json.load(f)
    print(f'  Pending realestate.com.au: {len(rea_urls)} URLs')
else:
    print('  Pending realestate.com.au: None')
"

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Next Step                                                 ║"
echo "╠════════════════════════════════════════════════════════════╣"
echo "║  Run in Claude Code:                                       ║"
echo "║                                                            ║"
echo "║    /property:process-preloaded   (full - scrape REA too)  ║"
echo "║    /property:analyze-preloaded   (quick - analyze only)   ║"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
