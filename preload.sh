#!/bin/bash
# Preload properties for Claude analysis
# Run this in terminal, then use /property:analyze-preloaded in Claude Code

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
            echo "After running, use /property:analyze-preloaded in Claude Code."
            echo ""
            echo "Options:"
            echo "  --days N, -d N    Days to look back (default: 7)"
            echo "  --verbose, -v     Show detailed output"
            exit 0
            ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

source .venv/bin/activate

echo "=== Property Preloader ==="
echo "Looking back $DAYS days..."
echo ""

# Run the domain pipeline
python -c "
from scripts.pipeline import run_domain_pipeline
from scripts.config import Config

verbose = ${VERBOSE:-False}
scraped, skipped = run_domain_pipeline(Config(), days=$DAYS, verbose=verbose)

print()
print(f'✓ Scraped {len(scraped)} domain.com.au properties')
if skipped:
    print(f'⚠ Skipped {len(skipped)} realestate.com.au URLs')
    print('  (Use /property:run-hybrid in Claude Code for these)')
"

echo ""
echo "=== Properties Ready for Analysis ==="
python -c "
from scripts.output import list_unanalyzed

paths = list_unanalyzed()
if not paths:
    print('All properties already analyzed!')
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
echo "  /property:analyze-preloaded"
