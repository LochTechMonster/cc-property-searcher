"""Full pipeline for property email analysis.

Chains email fetching, property scraping, and analysis into one workflow.
"""

import argparse
import sys
import time
from typing import Optional

from .analyzer import analyze_property
from .config import Config
from .email_reader import extract_property_id_from_url, fetch_property_emails
from .scraper import detect_source, scrape_and_save
from .seen import SeenProperties


def run_pipeline(
    config: Optional[Config] = None,
    days: int = 7,
    min_score: int = 0,
    skip_seen: bool = True,
) -> list[dict]:
    """Run the full property analysis pipeline.

    Args:
        config: Configuration object (optional)
        days: Number of days to look back for emails
        min_score: Minimum score to include in results
        skip_seen: Whether to skip already-seen properties

    Returns:
        List of processed property results
    """
    if config is None:
        config = Config()

    scraping_config = config.scraping
    request_delay = scraping_config.get("request_delay", 1.5)

    # Initialize seen tracker
    seen = SeenProperties() if skip_seen else None

    results = []

    # Step 1: Fetch property URLs from emails
    print("Step 1: Fetching property URLs from Gmail...")
    try:
        urls = fetch_property_emails(config=config, days=days, seen=seen)
        print(f"  Found {len(urls)} new property URLs")
    except Exception as e:
        print(f"  Error fetching emails: {e}")
        urls = []

    if not urls:
        print("  No new properties to process")
        return results

    # Step 2: Scrape each property
    print(f"\nStep 2: Scraping {len(urls)} properties...")
    scraped_properties = []

    for i, url in enumerate(urls, 1):
        prop_id = extract_property_id_from_url(url) or "unknown"
        source = detect_source(url) or "unknown"

        print(f"  [{i}/{len(urls)}] Scraping {source}:{prop_id}...")

        try:
            prop = scrape_and_save(url, config=config)
            scraped_properties.append(prop)

            # Mark as seen
            if seen:
                seen.add(prop.id, url, prop.source)
                seen.save()

            print(f"    ✓ Saved to output/{prop.address.suburb or 'unknown'}/{prop.id}/")

        except Exception as e:
            print(f"    ✗ Error: {e}")
            continue

        # Rate limiting
        if i < len(urls):
            time.sleep(request_delay)

    print(f"  Successfully scraped {len(scraped_properties)} properties")

    # Step 3: Analyze each property
    print(f"\nStep 3: Analyzing {len(scraped_properties)} properties...")

    for i, prop in enumerate(scraped_properties, 1):
        suburb = prop.address.suburb or "unknown"
        property_path = f"output/{suburb.lower().replace(' ', '-')}/{prop.id}"

        print(f"  [{i}/{len(scraped_properties)}] Analyzing {prop.id}...")

        try:
            score, report_path = analyze_property(property_path, config=config)

            result = {
                "id": prop.id,
                "url": prop.url,
                "address": prop.address.full,
                "suburb": suburb,
                "score": score,
                "report_path": str(report_path),
            }

            if score >= min_score:
                results.append(result)
                print(f"    ✓ Score: {score}/100")
            else:
                print(f"    - Score: {score}/100 (below min_score {min_score})")

        except Exception as e:
            print(f"    ✗ Error: {e}")
            continue

    # Sort results by score
    results.sort(key=lambda x: x["score"], reverse=True)

    return results


def run_domain_pipeline(
    config: Optional[Config] = None,
    days: int = 7,
    skip_seen: bool = True,
    verbose: bool = False,
) -> tuple[list[str], list[str]]:
    """Run domain.com.au-only scraping pipeline (no analysis).

    This is the fast scrape-only pipeline. Analysis is done separately
    by Claude's property-analyzer agent for vision capabilities.

    Args:
        config: Configuration object (optional)
        days: Number of days to look back for emails
        skip_seen: Whether to skip already-seen properties
        verbose: Print verbose output

    Returns:
        Tuple of (scraped_paths, realestate_urls_skipped)
    """
    if config is None:
        config = Config()

    scraping_config = config.scraping
    request_delay = scraping_config.get("request_delay", 1.5)

    # Initialize seen tracker
    seen = SeenProperties() if skip_seen else None

    # Step 1: Fetch property URLs from emails
    print("=== Fetching emails ===")
    try:
        urls = fetch_property_emails(config=config, days=days, seen=seen, verbose=verbose)
    except Exception as e:
        print(f"Error fetching emails: {e}")
        urls = []

    # Separate by source
    domain_urls = [u for u in urls if "domain.com.au" in u]
    realestate_urls = [u for u in urls if "realestate.com.au" in u]

    print(f"Found {len(domain_urls)} domain.com.au URLs")
    if realestate_urls:
        print(f"  (Skipping {len(realestate_urls)} realestate.com.au - use /property:run-hybrid)")

    if not domain_urls:
        return [], realestate_urls

    # Step 2: Scrape domain.com.au properties
    print(f"\n=== Scraping {len(domain_urls)} properties ===")
    scraped_paths = []

    for i, url in enumerate(domain_urls, 1):
        print(f"[{i}/{len(domain_urls)}] {url[:60]}...")

        try:
            prop = scrape_and_save(url, config=config)
            suburb = prop.address.suburb or "unknown"
            property_path = f"output/{suburb.lower().replace(' ', '-')}/{prop.id}"
            scraped_paths.append(property_path)

            # Mark as seen
            if seen:
                seen.add(prop.id, url, prop.source)
                seen.save()

            print(f"  ✓ Saved: {property_path}/")

        except Exception as e:
            print(f"  ✗ Error: {e}")

        # Rate limiting
        if i < len(domain_urls):
            time.sleep(request_delay)

    print("\n=== Done ===")
    return scraped_paths, realestate_urls


def main_domain():
    """CLI entry point for domain-only pipeline."""
    parser = argparse.ArgumentParser(
        description="Run domain.com.au-only scraping pipeline"
    )
    parser.add_argument(
        "--days",
        "-d",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)",
    )
    parser.add_argument(
        "--config",
        "-c",
        default="preferences.md",
        help="Path to config file (default: preferences.md)",
    )
    parser.add_argument(
        "--no-skip-seen",
        action="store_true",
        help="Process all properties, even if seen before",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print verbose output",
    )
    parser.add_argument(
        "--list-unanalyzed",
        action="store_true",
        help="List unanalyzed properties after scraping",
    )

    args = parser.parse_args()

    try:
        config = Config(args.config)
        scraped_paths, realestate_urls = run_domain_pipeline(
            config=config,
            days=args.days,
            skip_seen=not args.no_skip_seen,
            verbose=args.verbose,
        )

        print(f"\nScraped {len(scraped_paths)} domain.com.au properties")

        if args.list_unanalyzed:
            from .output import list_unanalyzed

            unanalyzed = list_unanalyzed()
            print(f"\nUnanalyzed properties: {len(unanalyzed)}")
            for path in unanalyzed:
                print(f"  {path}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """CLI entry point for pipeline."""
    parser = argparse.ArgumentParser(
        description="Run the full property analysis pipeline"
    )
    parser.add_argument(
        "--days",
        "-d",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)",
    )
    parser.add_argument(
        "--min-score",
        "-m",
        type=int,
        default=0,
        help="Minimum score to display (default: 0)",
    )
    parser.add_argument(
        "--config",
        "-c",
        default="preferences.md",
        help="Path to config file (default: preferences.md)",
    )
    parser.add_argument(
        "--no-skip-seen",
        action="store_true",
        help="Process all properties, even if seen before",
    )

    args = parser.parse_args()

    try:
        config = Config(args.config)
        results = run_pipeline(
            config=config,
            days=args.days,
            min_score=args.min_score,
            skip_seen=not args.no_skip_seen,
        )

        if results:
            print(f"\n{'='*60}")
            print(f"Top Properties (Score >= {args.min_score})")
            print(f"{'='*60}\n")

            for i, result in enumerate(results[:10], 1):
                print(f"{i}. [{result['score']}/100] {result['address']}")
                print(f"   Suburb: {result['suburb']}")
                print(f"   URL: {result['url']}")
                print(f"   Report: {result['report_path']}")
                print()

            if len(results) > 10:
                print(f"... and {len(results) - 10} more properties")
        else:
            print("\nNo properties matched the criteria.")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
