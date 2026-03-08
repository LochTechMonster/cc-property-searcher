"""Property scraper for realestate.com.au and domain.com.au.

Scrapes property pages to extract details and download images.
Uses requests + BeautifulSoup with Playwright fallback for JS-rendered content.
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from .config import Config
from .models import Address, Agent, Attributes, Inspection, Price, Property
from .output import create_property_dir, save_images, save_metadata


# User agent for requests
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def detect_source(url: str) -> Optional[str]:
    """Detect the property source from URL.

    Args:
        url: Property URL

    Returns:
        "realestate" or "domain", or None if unknown
    """
    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    if "realestate.com.au" in hostname:
        return "realestate"
    elif "domain.com.au" in hostname:
        return "domain"
    return None


def extract_property_id(url: str, source: str) -> Optional[str]:
    """Extract property ID from URL.

    Args:
        url: Property URL
        source: Source site ("realestate" or "domain")

    Returns:
        Property ID string, or None if extraction fails
    """
    if source == "realestate":
        # Format: .../property-type-state-suburb-ID or just ID at end
        match = re.search(r"-(\d{9,})(?:\?|$)", url)
        if match:
            return match.group(1)
        # Fallback: last numeric segment
        match = re.search(r"/(\d{9,})(?:\?|$)", url)
        if match:
            return match.group(1)

    elif source == "domain":
        # Format: .../<address-slug>-<ID>
        match = re.search(r"-(\d{9,})(?:\?|$)", url)
        if match:
            return match.group(1)

    return None


def parse_address(full_address: str) -> Address:
    """Parse full address into components.

    Args:
        full_address: Full address string

    Returns:
        Address object with parsed components
    """
    address = Address(full=full_address)

    # Try to extract Australian address components
    # Format: Street Address, Suburb STATE Postcode
    match = re.match(
        r"^(.+?),\s*([A-Za-z\s]+?)\s+(NSW|VIC|QLD|WA|SA|TAS|ACT|NT)\s+(\d{4})$",
        full_address.strip(),
        re.IGNORECASE,
    )
    if match:
        address.street = match.group(1).strip()
        address.suburb = match.group(2).strip()
        address.state = match.group(3).upper()
        address.postcode = match.group(4)
    else:
        # Try simpler patterns
        # Just suburb at end
        suburb_match = re.search(
            r",\s*([A-Za-z\s]+?)\s+(NSW|VIC|QLD|WA|SA|TAS|ACT|NT)",
            full_address,
            re.IGNORECASE,
        )
        if suburb_match:
            address.suburb = suburb_match.group(1).strip()
            address.state = suburb_match.group(2).upper()

    return address


def extract_json_ld(soup: BeautifulSoup) -> Optional[dict]:
    """Extract JSON-LD structured data from page.

    Args:
        soup: BeautifulSoup parsed HTML

    Returns:
        JSON-LD data dict if found, None otherwise
    """
    scripts = soup.find_all("script", type="application/ld+json")
    for script in scripts:
        try:
            if script.string:
                data = json.loads(script.string)
                # Handle array of items
                if isinstance(data, list):
                    for item in data:
                        if item.get("@type") in [
                            "RealEstateListing",
                            "Product",
                            "Residence",
                            "Apartment",
                            "SingleFamilyResidence",
                        ]:
                            return item
                elif data.get("@type") in [
                    "RealEstateListing",
                    "Product",
                    "Residence",
                    "Apartment",
                    "SingleFamilyResidence",
                ]:
                    return data
        except json.JSONDecodeError:
            continue
    return None


def scrape_realestate(url: str, html: str) -> Property:
    """Scrape property data from realestate.com.au page.

    Args:
        url: Property URL
        html: HTML content of page

    Returns:
        Property object with scraped data
    """
    soup = BeautifulSoup(html, "lxml")
    property_id = extract_property_id(url, "realestate") or ""

    prop = Property(
        id=property_id,
        source="realestate",
        url=url,
        fetch_date=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    )

    # Check if we got actual page content or a bot check page
    is_bot_blocked = len(html) < 2000 and ("KPSDK" in html or "challenge" in html.lower())

    # If bot blocked, try to extract basic info from URL
    if is_bot_blocked:
        # URL format: /property-{type}-{state}-{suburb}-{id}
        url_match = re.search(
            r"/property-([^-]+)-([^-]+)-([^-]+)-(\d+)",
            url.replace("+", " ")
        )
        if url_match:
            prop.attributes.property_type = url_match.group(1)
            prop.address.state = url_match.group(2).upper()
            prop.address.suburb = url_match.group(3).replace("+", " ").title()
            prop.address.full = f"{prop.address.suburb}, {prop.address.state}"
        return prop

    # Try JSON-LD first
    json_ld = extract_json_ld(soup)
    if json_ld:
        # Extract from structured data
        if "name" in json_ld:
            prop.address = parse_address(json_ld.get("name", ""))
        elif "address" in json_ld:
            addr = json_ld["address"]
            if isinstance(addr, str):
                prop.address = parse_address(addr)
            elif isinstance(addr, dict):
                full = f"{addr.get('streetAddress', '')}, {addr.get('addressLocality', '')} {addr.get('addressRegion', '')} {addr.get('postalCode', '')}"
                prop.address = Address(
                    full=full.strip(),
                    street=addr.get("streetAddress"),
                    suburb=addr.get("addressLocality"),
                    state=addr.get("addressRegion"),
                    postcode=addr.get("postalCode"),
                )

        if "offers" in json_ld:
            offers = json_ld["offers"]
            if isinstance(offers, dict):
                price_str = offers.get("price", "")
                prop.price = Price(display=str(price_str))
                if isinstance(price_str, (int, float)):
                    prop.price.min = int(price_str)
                    prop.price.max = int(price_str)

        prop.description = json_ld.get("description", "")

        # Images from JSON-LD
        if "image" in json_ld:
            images = json_ld["image"]
            if isinstance(images, str):
                prop.images = [images]
            elif isinstance(images, list):
                prop.images = [img if isinstance(img, str) else img.get("url", "") for img in images]

    # Fallback: Extract from HTML elements
    if not prop.address.full:
        # Try common selectors
        addr_elem = soup.select_one('[data-testid="address"]') or soup.select_one("h1")
        if addr_elem:
            prop.address = parse_address(addr_elem.get_text(strip=True))

    if not prop.price.display:
        price_elem = soup.select_one('[data-testid="listing-details__summary-title"]')
        if price_elem:
            prop.price = Price(display=price_elem.get_text(strip=True))

    # Extract property features
    features_section = soup.select('[data-testid="property-features-feature"]')
    for feat in features_section:
        text = feat.get_text(strip=True).lower()
        if text and text not in prop.features:
            prop.features.append(text)

    # Extract bedrooms, bathrooms, parking
    summary_items = soup.select('[data-testid="property-features-text-container"]')
    for item in summary_items:
        text = item.get_text(strip=True).lower()
        if "bed" in text:
            match = re.search(r"(\d+)", text)
            if match:
                prop.attributes.bedrooms = int(match.group(1))
        elif "bath" in text:
            match = re.search(r"(\d+)", text)
            if match:
                prop.attributes.bathrooms = int(match.group(1))
        elif "car" in text or "parking" in text:
            match = re.search(r"(\d+)", text)
            if match:
                prop.attributes.parking = int(match.group(1))

    # Extract images from gallery if not found in JSON-LD
    if not prop.images:
        img_elements = soup.select('[data-testid="gallery"] img, .gallery img, picture img')
        for img in img_elements[:30]:  # Limit to 30 images
            src = img.get("src") or img.get("data-src")
            if src and "http" in src:
                prop.images.append(src)

    # More image sources
    if not prop.images:
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src")
            if src and "property" in src.lower() and "http" in src:
                prop.images.append(src)

    # Extract description if not already set from JSON-LD
    if not prop.description:
        desc_elem = soup.select_one(
            '[data-testid="listing-details__description"], '
            '.property-description, '
            '[class*="description"]'
        )
        if desc_elem:
            prop.description = desc_elem.get_text(strip=True)

    # Extract inspection times
    inspection_elems = soup.select(
        '[data-testid*="inspection"], '
        '[class*="inspection"], '
        '[class*="open-home"]'
    )
    seen_inspections = set()
    for elem in inspection_elems:
        text = elem.get_text(strip=True)
        # Filter out UI noise - look for actual date/time patterns
        if text and len(text) > 5 and len(text) < 100:
            # Skip generic UI text
            skip_phrases = [
                "organise", "schedule", "request", "inspection times",
                "by appointment", "private inspection", "online inspection"
            ]
            if any(phrase in text.lower() for phrase in skip_phrases):
                continue
            # Deduplicate
            if text in seen_inspections:
                continue
            seen_inspections.add(text)
            prop.inspections.append(Inspection(
                date="",  # Would need date parsing
                display=text,
            ))

    return prop


def extract_domain_digital_data(soup: BeautifulSoup) -> Optional[dict]:
    """Extract digitalData JavaScript object from Domain page.

    Domain embeds a rich digitalData object with property details.

    Args:
        soup: BeautifulSoup parsed HTML

    Returns:
        Property data dict if found, None otherwise
    """
    for script in soup.find_all("script"):
        if script.string and "var digitalData" in script.string:
            # Extract the JSON object
            match = re.search(r"var digitalData\s*=\s*(\{.*?\});", script.string, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group(1))
                except json.JSONDecodeError:
                    pass
    return None


def scrape_domain(url: str, html: str) -> Property:
    """Scrape property data from domain.com.au page.

    Args:
        url: Property URL
        html: HTML content of page

    Returns:
        Property object with scraped data
    """
    soup = BeautifulSoup(html, "lxml")
    property_id = extract_property_id(url, "domain") or ""

    prop = Property(
        id=property_id,
        source="domain",
        url=url,
        fetch_date=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    )

    # Try to extract digitalData first (most reliable for Domain)
    digital_data = extract_domain_digital_data(soup)
    if digital_data:
        page_info = digital_data.get("page", {}).get("pageInfo", {})
        property_info = page_info.get("property", {})

        if property_info:
            # Address
            addr_str = property_info.get("address", "")
            prop.address = parse_address(addr_str)
            prop.address.suburb = property_info.get("suburb")
            prop.address.state = property_info.get("state")
            prop.address.postcode = property_info.get("postcode")

            # Price
            price_str = property_info.get("price", "")
            prop.price = Price(display=price_str)
            # Try to extract min/max from price string
            prices = re.findall(r'\$?([\d,]+)', price_str.replace(",", ""))
            if len(prices) >= 2:
                prop.price.min = int(prices[0])
                prop.price.max = int(prices[1])
            elif len(prices) == 1:
                prop.price.min = int(prices[0])
                prop.price.max = int(prices[0])

            # Attributes
            prop.attributes.bedrooms = property_info.get("bedrooms")
            prop.attributes.bathrooms = property_info.get("bathrooms")
            prop.attributes.parking = property_info.get("parking")
            prop.attributes.property_type = property_info.get("primaryPropertyType")

            # Area
            land_area = property_info.get("landArea")
            if land_area:
                prop.attributes.internal_area_sqm = float(land_area)

            # Features from structured features
            structured_features = property_info.get("structuredFeatures", [])
            for feat in structured_features:
                name = feat.get("name", "").lower()
                if name and name not in prop.features:
                    prop.features.append(name)

            # Also parse the comma-separated features string
            features_str = property_info.get("propertyFeatures", "")
            for feat in features_str.split(","):
                feat = feat.strip().lower()
                if feat and feat not in prop.features:
                    prop.features.append(feat)

            # Images
            images = property_info.get("images", [])
            if images:
                prop.images = images[:30]

            # Agent info
            agent_names = property_info.get("agentNames", "")
            agency = property_info.get("agency", "")
            if agent_names or agency:
                prop.agent.name = agent_names.split(",")[0].strip() if agent_names else None
                prop.agent.agency = agency

    # Extract description from page (not in digitalData)
    if not prop.description:
        # Try common description selectors
        desc_elem = soup.select_one(
            '[data-testid="listing-details__description"], '
            '.listing-details__description, '
            '[class*="description"] p'
        )
        if desc_elem:
            prop.description = desc_elem.get_text(strip=True)

    # Extract from JSON-LD if still no description
    if not prop.description:
        json_ld = extract_json_ld(soup)
        if json_ld and "description" in json_ld:
            prop.description = json_ld.get("description", "")

    # Extract inspection times
    inspection_elems = soup.select(
        '[data-testid*="inspection"], '
        '[class*="inspection-time"], '
        '[class*="open-for-inspection"]'
    )
    seen_inspections = set()
    for elem in inspection_elems:
        text = elem.get_text(strip=True)
        # Filter out UI noise - look for actual date/time patterns
        if text and len(text) > 5 and len(text) < 100:
            # Skip generic UI text
            skip_phrases = [
                "organise", "schedule", "request", "inspection times",
                "by appointment", "private inspection", "online inspection"
            ]
            if any(phrase in text.lower() for phrase in skip_phrases):
                continue
            # Deduplicate
            if text in seen_inspections:
                continue
            seen_inspections.add(text)
            prop.inspections.append(Inspection(
                date="",  # Would need date parsing
                display=text,
            ))

    # Fallback: Try JSON-LD if digitalData didn't have everything
    if not prop.address.full:
        json_ld = extract_json_ld(soup)
        if json_ld:
            if "name" in json_ld:
                prop.address = parse_address(json_ld.get("name", ""))
            if "description" in json_ld:
                prop.description = json_ld.get("description", "")

    # Final fallback: Extract address from h1 or title
    if not prop.address.full:
        addr_elem = soup.select_one("h1")
        if addr_elem:
            prop.address = parse_address(addr_elem.get_text(strip=True))

    if not prop.address.suburb:
        title_elem = soup.select_one("title")
        if title_elem:
            title_text = title_elem.get_text(strip=True)
            if "|" in title_text:
                addr_text = title_text.split("|")[0].strip()
                prop.address = parse_address(addr_text)

    # Extract images from page if not found
    if not prop.images:
        img_containers = soup.select('[data-testid="gallery-image"] img, .gallery img')
        for img in img_containers[:30]:
            src = img.get("src") or img.get("data-src")
            if src and "http" in src:
                prop.images.append(src)

    # Alternative image extraction
    if not prop.images:
        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src")
            if src and "listing" in src.lower() and "http" in src:
                prop.images.append(src)

    return prop


def fetch_with_requests(url: str) -> str:
    """Fetch page HTML using requests.

    Args:
        url: URL to fetch

    Returns:
        HTML content string

    Raises:
        requests.RequestException: On fetch failure
    """
    response = requests.get(
        url,
        headers={"User-Agent": USER_AGENT},
        timeout=30,
    )
    response.raise_for_status()
    return response.text


def fetch_with_playwright(url: str) -> str:
    """Fetch page HTML using Playwright headless browser.

    Args:
        url: URL to fetch

    Returns:
        HTML content string
    """
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_extra_http_headers({"User-Agent": USER_AGENT})
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        # Wait a bit for any dynamic content
        page.wait_for_timeout(2000)
        html = page.content()
        browser.close()
        return html


def scrape_property(url: str, use_playwright: str = "fallback") -> Property:
    """Scrape a property page.

    Args:
        url: Property URL (realestate.com.au or domain.com.au)
        use_playwright: When to use Playwright ("never", "fallback", "always")

    Returns:
        Property object with scraped data

    Raises:
        ValueError: If URL source is unknown
    """
    source = detect_source(url)
    if not source:
        raise ValueError(f"Unknown property source: {url}")

    html = None

    # Try requests first unless playwright=always
    if use_playwright != "always":
        try:
            html = fetch_with_requests(url)
            # Quick validation that we got actual content
            if len(html) < 1000:
                html = None
        except requests.RequestException:
            html = None

    # Use Playwright if needed
    if html is None and use_playwright != "never":
        html = fetch_with_playwright(url)

    if html is None:
        raise ValueError(f"Failed to fetch page: {url}")

    # Parse based on source
    if source == "realestate":
        return scrape_realestate(url, html)
    else:
        return scrape_domain(url, html)


def scrape_and_save(url: str, base_dir: str = "output", config: Optional[Config] = None) -> Property:
    """Scrape a property and save to output directory.

    Args:
        url: Property URL
        base_dir: Base output directory
        config: Configuration object (optional)

    Returns:
        Property object with saved images
    """
    if config is None:
        config = Config()

    scraping_config = config.scraping
    use_playwright = scraping_config.get("use_playwright", "fallback")
    image_limit = scraping_config.get("image_limit", 20)

    # Scrape the property
    prop = scrape_property(url, use_playwright)

    # Create output directory
    suburb = prop.address.suburb or "unknown"
    property_dir = create_property_dir(suburb, prop.id, base_dir)

    # Download images
    if prop.images:
        saved_images = save_images(prop.images, property_dir, limit=image_limit)
        prop.images = saved_images

    # Save metadata
    save_metadata(prop, base_dir)

    return prop


def main():
    """CLI entry point for scraper."""
    parser = argparse.ArgumentParser(
        description="Scrape a property page and download images"
    )
    parser.add_argument("url", help="Property URL to scrape")
    parser.add_argument(
        "--output", "-o", default="output", help="Output directory (default: output)"
    )
    parser.add_argument(
        "--playwright",
        choices=["never", "fallback", "always"],
        default="fallback",
        help="When to use Playwright (default: fallback)",
    )

    args = parser.parse_args()

    try:
        print(f"Scraping: {args.url}")
        prop = scrape_and_save(args.url, base_dir=args.output)

        print(f"\nProperty scraped successfully!")
        print(f"  ID: {prop.id}")
        print(f"  Source: {prop.source}")
        print(f"  Address: {prop.address.full}")
        print(f"  Suburb: {prop.address.suburb}")
        print(f"  Price: {prop.price.display}")
        print(f"  Bedrooms: {prop.attributes.bedrooms}")
        print(f"  Bathrooms: {prop.attributes.bathrooms}")
        print(f"  Images: {len(prop.images)}")
        print(f"\nSaved to: {args.output}/{prop.address.suburb or 'unknown'}/{prop.id}/")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
