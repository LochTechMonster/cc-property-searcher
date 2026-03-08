#!/bin/bash
# Preload properties for Claude analysis
# Run this in terminal, then use /property:process-preloaded in Claude Code

set -e
cd "$(dirname "$0")"

# Parse arguments
DAYS=7
VERBOSE=""
while [[ $# -gt 0 ]]; do
    case $1 in
        --days|-d) DAYS="$2"; shift 2 ;;
        --verbose|-v) VERBOSE="True"; shift ;;
        --help|-h)
            echo "Usage: ./preload.sh [--days N] [--verbose]"
            echo ""
            echo "Fetches emails and scrapes domain.com.au properties."
            echo "Saves realestate.com.au URLs for Claude to scrape with Playwright."
            echo ""
            echo "After running, use /property:process-preloaded in Claude Code."
            echo ""
            echo "Options:"
            echo "  --days N, -d N    Days to look back (default: 7)"
            echo "  --verbose, -v     Show detailed output"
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

echo "=== Property Preloader ==="
echo "Looking back $DAYS days..."
echo ""

# Run the domain pipeline and save realestate URLs
$PYTHON -c "
import json
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config

verbose = ${VERBOSE:-False}
scraped, realestate_urls = run_domain_pipeline(Config(), days=$DAYS, verbose=verbose)

print()
print(f'✓ Scraped {len(scraped)} domain.com.au properties')

# Save realestate URLs for Claude to process
if realestate_urls:
    with open('pending_realestate.json', 'w') as f:
        json.dump(realestate_urls, f, indent=2)
    print(f'✓ Saved {len(realestate_urls)} realestate.com.au URLs to pending_realestate.json')
else:
    # Clear the file if no URLs
    import os
    if os.path.exists('pending_realestate.json'):
        os.remove('pending_realestate.json')
    print('  No realestate.com.au URLs found')
"

echo ""
echo "=== Properties Ready for Analysis ==="
$PYTHON -c "
from scripts.output import list_unanalyzed

paths = list_unanalyzed()
if not paths:
    print('All scraped properties already analyzed!')
else:
    print(f'{len(paths)} properties need Claude analysis:')
    for p in sorted(paths)[-10:]:
        print(f'  {p}')
    if len(paths) > 10:
        print(f'  ... and {len(paths)-10} more')
"

echo ""
echo "=== Next Step ==="
echo "Run in Claude Code:"
echo "  /property:process-preloaded"
echo ""
echo "This will:"
echo "  1. Scrape any pending realestate.com.au URLs (Playwright)"
echo "  2. Analyze all unanalyzed properties (Claude vision)"
