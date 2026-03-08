---
description: Scrape a property listing - routes to site-specific command
---

# Scrape Property

Routes to the appropriate scraper based on the URL or user choice.

## Arguments

$ARGUMENTS

**Required:** A property URL OR just the site name to prompt for URL.

## Auto-Detection

If a URL is provided, automatically route based on domain:
- `domain.com.au` → Run `/property:scrape-domain`
- `realestate.com.au` → Run `/property:scrape-realestate`

## Site-Specific Commands

For full control, use the dedicated commands directly:

| Command | Site | Method |
|---------|------|--------|
| `/property:scrape-domain <url>` | domain.com.au | Python scraper (fast) |
| `/property:scrape-realestate <url>` | realestate.com.au | Playwright MCP (bypasses bot protection) |

## Examples

```
# Auto-detect from URL
/property:scrape https://www.domain.com.au/123-main-st-2000-12345678
/property:scrape https://www.realestate.com.au/property-apartment-nsw-mascot-150071168

# Explicit site selection
/property:scrape-domain https://www.domain.com.au/...
/property:scrape-realestate https://www.realestate.com.au/...
```

## Workflow

1. **Parse URL** from arguments
2. **Detect site** from URL domain
3. **Route to appropriate command**:
   - If `domain.com.au`: Use Skill tool to invoke `property:scrape-domain`
   - If `realestate.com.au`: Use Skill tool to invoke `property:scrape-realestate`
4. **Report results** as per the sub-command

## Notes

- Domain.com.au is faster (direct Python scraping)
- Realestate.com.au requires Playwright to bypass Kasada bot protection
- Both produce the same output format in `output/<suburb>/<id>/`
