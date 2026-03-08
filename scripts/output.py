"""Output directory utilities for property email analyzer.

Creates suburb folders, saves metadata.json, and downloads/saves images.
Storage structure: output/<suburb>/<property-id>/
"""

import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional

import requests

from .models import Property


def normalize_suburb_name(suburb: str) -> str:
    """Normalize suburb name for use as folder name.

    Args:
        suburb: Raw suburb name

    Returns:
        Lowercase suburb name with spaces replaced by hyphens
    """
    # Convert to lowercase, replace spaces with hyphens
    normalized = suburb.lower().strip()
    normalized = re.sub(r"\s+", "-", normalized)
    # Remove any non-alphanumeric chars except hyphens
    normalized = re.sub(r"[^a-z0-9-]", "", normalized)
    return normalized


def get_property_dir(suburb: str, property_id: str, base_dir: str = "output") -> Path:
    """Get the directory path for a property.

    Args:
        suburb: Property suburb
        property_id: Property unique ID
        base_dir: Base output directory

    Returns:
        Path object for property directory
    """
    normalized_suburb = normalize_suburb_name(suburb)
    return Path(base_dir) / normalized_suburb / property_id


def create_property_dir(suburb: str, property_id: str, base_dir: str = "output") -> Path:
    """Create property directory structure.

    Creates: output/<suburb>/<property-id>/images/

    Args:
        suburb: Property suburb
        property_id: Property unique ID
        base_dir: Base output directory

    Returns:
        Path object for created property directory
    """
    property_dir = get_property_dir(suburb, property_id, base_dir)
    images_dir = property_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    return property_dir


def save_metadata(prop: Property, base_dir: str = "output") -> Path:
    """Save property metadata to metadata.json.

    Args:
        prop: Property object to save
        base_dir: Base output directory

    Returns:
        Path to saved metadata.json file
    """
    suburb = prop.address.suburb or "unknown"
    property_dir = create_property_dir(suburb, prop.id, base_dir)
    metadata_path = property_dir / "metadata.json"

    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(prop.to_dict(), f, indent=2)

    return metadata_path


def load_metadata(property_path: str) -> Optional[Property]:
    """Load property metadata from a property directory.

    Args:
        property_path: Path to property directory (e.g., output/marrickville/12345678)

    Returns:
        Property object if metadata.json exists, None otherwise
    """
    metadata_path = Path(property_path) / "metadata.json"

    if not metadata_path.exists():
        return None

    with open(metadata_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return Property.from_dict(data)


def download_image(url: str, save_path: Path, timeout: int = 30) -> bool:
    """Download a single image.

    Args:
        url: Image URL to download
        save_path: Path to save image
        timeout: Request timeout in seconds

    Returns:
        True if download successful, False otherwise
    """
    try:
        response = requests.get(
            url,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            },
        )
        response.raise_for_status()

        with open(save_path, "wb") as f:
            f.write(response.content)

        return True
    except (requests.RequestException, OSError):
        return False


def save_images(
    image_urls: list[str],
    property_dir: Path,
    limit: int = 20,
    max_workers: int = 5,
) -> list[str]:
    """Download and save images in parallel.

    Args:
        image_urls: List of image URLs to download
        property_dir: Property directory path
        limit: Maximum number of images to download
        max_workers: Number of parallel download threads

    Returns:
        List of relative paths to successfully downloaded images
    """
    images_dir = property_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    # Limit URLs to process
    urls_to_download = image_urls[:limit]
    saved_images: list[str] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}
        for i, url in enumerate(urls_to_download):
            # Determine file extension from URL or default to jpg
            ext = ".jpg"
            if ".png" in url.lower():
                ext = ".png"
            elif ".webp" in url.lower():
                ext = ".webp"

            save_path = images_dir / f"image_{i}{ext}"
            relative_path = f"images/image_{i}{ext}"

            future = executor.submit(download_image, url, save_path)
            futures[future] = relative_path

        for future in as_completed(futures):
            relative_path = futures[future]
            if future.result():
                saved_images.append(relative_path)

    # Sort by image number to maintain order
    saved_images.sort()
    return saved_images


def list_properties(base_dir: str = "output", min_score: int = 0) -> list[dict]:
    """List all properties in the output directory.

    Args:
        base_dir: Base output directory
        min_score: Minimum score filter (0 to include all)

    Returns:
        List of property summary dicts with keys:
        - id, suburb, address, score, price, url
    """
    output_path = Path(base_dir)
    if not output_path.exists():
        return []

    properties = []

    # Iterate through suburb directories
    for suburb_dir in output_path.iterdir():
        if not suburb_dir.is_dir() or suburb_dir.name.startswith("."):
            continue

        # Iterate through property directories
        for property_dir in suburb_dir.iterdir():
            if not property_dir.is_dir():
                continue

            metadata_path = property_dir / "metadata.json"
            if not metadata_path.exists():
                continue

            with open(metadata_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            score = data.get("analysis", {}).get("score") or 0

            if score >= min_score:
                properties.append(
                    {
                        "id": data.get("id"),
                        "suburb": suburb_dir.name,
                        "address": data.get("address", {}).get("full", ""),
                        "score": score,
                        "price": data.get("price", {}).get("display", ""),
                        "url": data.get("url", ""),
                    }
                )

    # Sort by score descending
    properties.sort(key=lambda x: x["score"], reverse=True)
    return properties


def get_property_path(property_id: str, base_dir: str = "output") -> Optional[Path]:
    """Find property directory by ID.

    Args:
        property_id: Property unique ID
        base_dir: Base output directory

    Returns:
        Path to property directory if found, None otherwise
    """
    output_path = Path(base_dir)
    if not output_path.exists():
        return None

    for suburb_dir in output_path.iterdir():
        if not suburb_dir.is_dir():
            continue

        property_dir = suburb_dir / property_id
        if property_dir.exists():
            return property_dir

    return None


def list_unanalyzed(base_dir: str = "output") -> list[str]:
    """List property directories that have metadata.json but no report.md.

    Args:
        base_dir: Base output directory

    Returns:
        List of paths to unanalyzed property directories
    """
    output_path = Path(base_dir)
    if not output_path.exists():
        return []

    unanalyzed = []

    for suburb_dir in output_path.iterdir():
        if not suburb_dir.is_dir() or suburb_dir.name.startswith("."):
            continue

        for property_dir in suburb_dir.iterdir():
            if not property_dir.is_dir():
                continue

            metadata_path = property_dir / "metadata.json"
            report_path = property_dir / "report.md"

            if metadata_path.exists() and not report_path.exists():
                unanalyzed.append(str(property_dir))

    return unanalyzed
