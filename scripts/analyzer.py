"""Property analyzer for scoring properties against user preferences.

Analyzes scraped properties, generates scores based on preference matching,
and creates detailed markdown reports with image analysis prompts.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .config import Config
from .models import Property
from .output import load_metadata


# Feature keywords to look for
POSITIVE_FEATURES = {
    "study": ["study", "office", "home office", "work from home"],
    "second_bathroom": ["2 bath", "two bath", "ensuite", "second bathroom"],
    "third_bedroom": ["3 bed", "three bed", "third bedroom"],
    "butlers_pantry": ["butler", "pantry", "butlers pantry"],
    "large_kitchen": ["island", "open plan", "large kitchen", "spacious kitchen"],
    "air_conditioning": ["air conditioning", "ac", "air con", "split system", "ducted"],
    "dishwasher": ["dishwasher"],
    "balcony": ["balcony", "terrace", "outdoor"],
    "north_aspect": ["north", "northern"],
    "parking": ["parking", "garage", "car space"],
    "built_in_wardrobes": ["built-in", "built in", "wardrobe"],
    "internal_laundry": ["internal laundry", "laundry"],
    "security": ["security", "intercom", "secure"],
}

NEGATIVE_FEATURES = {
    "no_air_conditioning": ["no air conditioning", "no ac"],
    "no_dishwasher": ["no dishwasher"],
    "no_parking": ["no parking", "street parking only"],
    "ground_floor": ["ground floor"],  # Can be negative for privacy/noise
}


def calculate_preference_score(prop: Property, preferences: dict) -> tuple[int, dict]:
    """Calculate a preference match score for a property.

    Args:
        prop: Property object to score
        preferences: User preferences from config

    Returns:
        Tuple of (score 0-100, matches dict with details)
    """
    score = 50  # Start at neutral
    matches = {}

    # Combine all text for searching
    all_text = " ".join(
        [
            prop.description.lower(),
            " ".join(prop.features),
            prop.address.full.lower() if prop.address.full else "",
        ]
    )

    # Important features that should penalize if missing
    important_missing_penalty = {
        "study": 5,
        "second_bathroom": 3,
        "air_conditioning": 8,
        "dishwasher": 3,
        "balcony": 3,
    }

    # Check positive features
    for feature_name, keywords in POSITIVE_FEATURES.items():
        found = False
        for keyword in keywords:
            if keyword in all_text:
                found = True
                break

        if found:
            # Determine importance from preferences
            pref_info = preferences.get(feature_name, "")
            if isinstance(pref_info, dict):
                importance = pref_info.get("importance", "medium")
            else:
                importance = "medium"

            # Score boost based on importance
            if importance == "high":
                score += 8
            elif importance == "medium":
                score += 4
            else:
                score += 2

            matches[feature_name] = {"status": "found", "importance": importance}
        else:
            # Penalize missing important features
            penalty = important_missing_penalty.get(feature_name, 0)
            if penalty > 0:
                score -= penalty
                matches[feature_name] = {"status": "missing", "penalty": -penalty}
            else:
                matches[feature_name] = {"status": "not_found", "importance": "unknown"}

    # Check attributes
    if prop.attributes.bedrooms:
        if prop.attributes.bedrooms >= 3:
            score += 8
            matches["bedrooms"] = {"status": f"{prop.attributes.bedrooms} beds", "boost": 8}
        elif prop.attributes.bedrooms >= 2:
            score += 4
            matches["bedrooms"] = {"status": f"{prop.attributes.bedrooms} beds", "boost": 4}

    if prop.attributes.bathrooms:
        if prop.attributes.bathrooms >= 2:
            score += 8
            matches["bathrooms"] = {"status": f"{prop.attributes.bathrooms} baths", "boost": 8}

    if prop.attributes.parking:
        if prop.attributes.parking >= 1:
            score += 5
            matches["parking"] = {"status": f"{prop.attributes.parking} car", "boost": 5}

    if prop.attributes.internal_area_sqm:
        if prop.attributes.internal_area_sqm >= 90:
            score += 10
            matches["size"] = {"status": f"{prop.attributes.internal_area_sqm} sqm", "boost": 10}
        elif prop.attributes.internal_area_sqm >= 70:
            score += 5
            matches["size"] = {"status": f"{prop.attributes.internal_area_sqm} sqm", "boost": 5}

    # Check negative features (decrease score)
    for feature_name, keywords in NEGATIVE_FEATURES.items():
        for keyword in keywords:
            if keyword in all_text:
                score -= 5
                matches[feature_name] = {"status": "negative", "penalty": -5}
                break

    # Clamp score to 0-100
    score = max(0, min(100, score))

    return score, matches


def generate_image_analysis_prompts(prop: Property, property_dir: Path) -> list[dict]:
    """Generate prompts for Claude to analyze property images.

    Args:
        prop: Property object
        property_dir: Path to property directory

    Returns:
        List of dicts with image paths and analysis prompts
    """
    prompts = []
    images_dir = property_dir / "images"

    if not images_dir.exists():
        return prompts

    for image_path in sorted(images_dir.glob("*")):
        if image_path.suffix.lower() not in [".jpg", ".jpeg", ".png", ".webp"]:
            continue

        prompt = {
            "image": str(image_path.relative_to(property_dir)),
            "prompt": f"""Analyze this property image and identify:
1. What room/area is shown (living room, bedroom, kitchen, bathroom, etc.)
2. Key features visible:
   - Air conditioning units (split system, ducted vents)
   - Dishwasher (integrated or standalone)
   - Built-in wardrobes
   - Natural light / window orientation
   - Flooring type
   - Kitchen appliances and layout
   - Bathroom fixtures
3. Overall condition and quality
4. Any concerns or red flags
5. Approximate room dimensions if possible

Property: {prop.address.full}
Image: {image_path.name}""",
        }
        prompts.append(prompt)

    return prompts


def generate_report(
    prop: Property,
    score: int,
    matches: dict,
    image_prompts: list[dict],
    property_dir: Path,
) -> str:
    """Generate markdown report for a property.

    Args:
        prop: Property object
        score: Calculated preference score
        matches: Match details dict
        image_prompts: Image analysis prompts
        property_dir: Path to property directory

    Returns:
        Markdown report string
    """
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    report = f"""# {prop.address.full or 'Property ' + prop.id}

**Score: {score}/100** | **Analyzed**: {today}

## Quick Summary

| Beds | Baths | Parking | Price | Size |
|------|-------|---------|-------|------|
| {prop.attributes.bedrooms or '-'} | {prop.attributes.bathrooms or '-'} | {prop.attributes.parking or '-'} | {prop.price.display or '-'} | {prop.attributes.internal_area_sqm or '-'} sqm |

**Property Type**: {prop.attributes.property_type or 'Unknown'}
**Source**: {prop.source}
**URL**: {prop.url}

## Preference Match

| Preference | Status | Notes |
|------------|--------|-------|
"""

    for pref_name, match_info in matches.items():
        status = match_info.get("status", "unknown")
        if status == "found":
            status_icon = "✓"
            notes = f"Importance: {match_info.get('importance', 'medium')}"
        elif status == "not_found":
            status_icon = "✗"
            notes = "Not detected in listing"
        elif status == "negative":
            status_icon = "⚠"
            notes = f"Penalty: {match_info.get('penalty', 0)}"
        else:
            status_icon = "?"
            notes = str(status)

        report += f"| {pref_name.replace('_', ' ').title()} | {status_icon} | {notes} |\n"

    report += """
## Features Detected

"""
    if prop.features:
        for feature in prop.features[:20]:
            report += f"- {feature.title()}\n"
    else:
        report += "- No features listed\n"

    report += """
## Image Analysis

> **Note**: Run these images through Claude vision for detailed analysis.

"""

    if image_prompts:
        for i, prompt_info in enumerate(image_prompts[:10], 1):
            report += f"""### Image {i}: {prompt_info['image']}

![{prompt_info['image']}]({prompt_info['image']})

**Analysis prompt**: {prompt_info['prompt'][:200]}...

---

"""
    else:
        report += "No images available for analysis.\n"

    report += """
## Raw Listing Data

### Description
"""
    if prop.description:
        report += f"\n{prop.description[:2000]}\n"
    else:
        report += "\nNo description available.\n"

    report += """
### Agent
"""
    if prop.agent.name or prop.agent.agency:
        report += f"""
- **Agent**: {prop.agent.name or 'Unknown'}
- **Agency**: {prop.agent.agency or 'Unknown'}
- **Phone**: {prop.agent.phone or 'Not listed'}
"""
    else:
        report += "No agent information available.\n"

    return report


def analyze_property(
    property_path: str,
    config: Optional[Config] = None,
) -> tuple[int, Path]:
    """Analyze a property against preferences.

    Args:
        property_path: Path to property directory
        config: Configuration object (optional)

    Returns:
        Tuple of (score, report_path)
    """
    if config is None:
        config = Config()

    property_dir = Path(property_path)
    if not property_dir.exists():
        raise ValueError(f"Property directory not found: {property_path}")

    # Load property metadata
    prop = load_metadata(str(property_dir))
    if prop is None:
        raise ValueError(f"No metadata.json found in: {property_path}")

    # Get preferences
    preferences = config.preferences

    # Calculate score
    score, matches = calculate_preference_score(prop, preferences)

    # Generate image analysis prompts
    image_prompts = generate_image_analysis_prompts(prop, property_dir)

    # Generate report
    report = generate_report(prop, score, matches, image_prompts, property_dir)

    # Save report
    report_path = property_dir / "report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    # Update metadata with analysis info
    prop.analysis.score = score
    prop.analysis.analyzed_date = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    metadata_path = property_dir / "metadata.json"
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(prop.to_dict(), f, indent=2)

    return score, report_path


def main():
    """CLI entry point for analyzer."""
    parser = argparse.ArgumentParser(
        description="Analyze a property against preferences"
    )
    parser.add_argument(
        "property_path",
        help="Path to property directory (e.g., output/hurstville/12345678)",
    )
    parser.add_argument(
        "--config",
        "-c",
        default="preferences.md",
        help="Path to config file (default: preferences.md)",
    )

    args = parser.parse_args()

    try:
        config = Config(args.config)
        score, report_path = analyze_property(args.property_path, config)

        print(f"Property analyzed successfully!")
        print(f"  Score: {score}/100")
        print(f"  Report: {report_path}")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
