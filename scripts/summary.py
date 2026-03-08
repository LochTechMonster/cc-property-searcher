"""Summary generator for all analyzed properties.

Scans output folders and generates a summary.md with ranked properties.
"""

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def generate_summary(
    base_dir: str = "output",
    min_score: int = 0,
) -> tuple[str, int]:
    """Generate summary.md from all analyzed properties.

    Args:
        base_dir: Base output directory
        min_score: Minimum score to include

    Returns:
        Tuple of (summary markdown string, property count)
    """
    output_path = Path(base_dir)
    if not output_path.exists():
        return "No output directory found.", 0

    # Collect all properties
    properties = []
    suburbs = defaultdict(list)

    for suburb_dir in output_path.iterdir():
        if not suburb_dir.is_dir() or suburb_dir.name.startswith("."):
            continue

        for property_dir in suburb_dir.iterdir():
            if not property_dir.is_dir():
                continue

            metadata_path = property_dir / "metadata.json"
            if not metadata_path.exists():
                continue

            with open(metadata_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            score = data.get("analysis", {}).get("score") or 0
            if score < min_score:
                continue

            prop_info = {
                "id": data.get("id"),
                "address": data.get("address", {}).get("full", "Unknown"),
                "suburb": suburb_dir.name,
                "score": score,
                "price": data.get("price", {}).get("display", "-"),
                "bedrooms": data.get("attributes", {}).get("bedrooms", "-"),
                "bathrooms": data.get("attributes", {}).get("bathrooms", "-"),
                "url": data.get("url", ""),
                "analyzed_date": data.get("analysis", {}).get("analyzed_date", ""),
            }

            properties.append(prop_info)
            suburbs[suburb_dir.name].append(prop_info)

    if not properties:
        return f"No properties found with score >= {min_score}.", 0

    # Sort by score descending
    properties.sort(key=lambda x: x["score"], reverse=True)

    # Generate markdown
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    summary = f"""# Property Summary

**Generated**: {today} | **Properties**: {len(properties)} analyzed (score >= {min_score})

## Top Properties

| Rank | Address | Score | Price | Beds | Baths | Suburb |
|------|---------|-------|-------|------|-------|--------|
"""

    for i, prop in enumerate(properties[:20], 1):
        summary += (
            f"| {i} | [{prop['address'][:40]}]({prop['url']}) | "
            f"{prop['score']} | {prop['price'][:20]} | "
            f"{prop['bedrooms']} | {prop['bathrooms']} | {prop['suburb'].title()} |\n"
        )

    if len(properties) > 20:
        summary += f"\n*... and {len(properties) - 20} more properties*\n"

    summary += "\n## By Suburb\n\n"

    # Sort suburbs by average score
    suburb_stats = []
    for suburb_name, suburb_props in suburbs.items():
        avg_score = sum(p["score"] for p in suburb_props) / len(suburb_props)
        prices = [p["price"] for p in suburb_props if p["price"] != "-"]
        suburb_stats.append({
            "name": suburb_name,
            "count": len(suburb_props),
            "avg_score": avg_score,
            "price_range": f"{prices[0]} - {prices[-1]}" if len(prices) > 1 else (prices[0] if prices else "-"),
        })

    suburb_stats.sort(key=lambda x: x["avg_score"], reverse=True)

    for stats in suburb_stats:
        summary += f"""### {stats['name'].title()} ({stats['count']} properties)

- **Average score**: {stats['avg_score']:.0f}
- **Price range**: {stats['price_range']}

"""

    # Recent activity
    summary += "## Recent Activity\n\n"

    # Group by date
    by_date = defaultdict(int)
    for prop in properties:
        if prop["analyzed_date"]:
            date = prop["analyzed_date"][:10]
            by_date[date] += 1

    for date in sorted(by_date.keys(), reverse=True)[:5]:
        summary += f"- {date}: {by_date[date]} properties analyzed\n"

    return summary, len(properties)


def save_summary(
    base_dir: str = "output",
    min_score: int = 0,
) -> Path:
    """Generate and save summary.md.

    Args:
        base_dir: Base output directory
        min_score: Minimum score to include

    Returns:
        Path to saved summary.md
    """
    summary_content, count = generate_summary(base_dir, min_score)

    summary_path = Path(base_dir) / "summary.md"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary_content)

    return summary_path


def main():
    """CLI entry point for summary generation."""
    parser = argparse.ArgumentParser(
        description="Generate summary of all analyzed properties"
    )
    parser.add_argument(
        "--min-score",
        "-m",
        type=int,
        default=0,
        help="Minimum score to include (default: 0)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="output",
        help="Output directory (default: output)",
    )

    args = parser.parse_args()

    try:
        summary_path = save_summary(args.output, args.min_score)
        summary_content, count = generate_summary(args.output, args.min_score)

        print(f"Summary generated: {summary_path}")
        print(f"Total properties: {count}")
        print()
        print(summary_content[:1000])
        if len(summary_content) > 1000:
            print("...")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
