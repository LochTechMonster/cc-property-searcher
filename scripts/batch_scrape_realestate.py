#!/usr/bin/env python3
"""Batch scrape realestate.com.au URLs using Playwright."""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright


def extract_property_id(url: str) -> str | None:
    """Extract property ID from URL."""
    match = re.search(r'-(\d{9,})(?:\?|$)', url)
    return match.group(1) if match else None


def extract_suburb_from_url(url: str) -> str:
    """Extract suburb from URL."""
    match = re.search(r'property-\w+-\w+-([a-z+]+)-\d+', url)
    if match:
        return match.group(1).replace('+', '_').lower()
    return 'unknown'


def is_active_listing(page) -> bool:
    """Check if page is an active listing (not 404 or sold)."""
    url = page.url
    if '/sold/' in url or '404' in page.title().lower():
        return False
    return True


def extract_property_data(page) -> dict | None:
    """Extract property data from page using JavaScript evaluation."""
    try:
        # Wait for main content to load
        page.wait_for_selector('h1', timeout=10000)

        # Extract all data via JavaScript for reliability
        data = page.evaluate('''() => {
            const result = {};

            // Address from h1
            const h1 = document.querySelector('h1');
            if (h1) result.address = h1.innerText.trim();

            // Property type from breadcrumb
            const breadcrumbs = document.querySelectorAll('nav[aria-label="breadcrumb"] a');
            const types = ['apartment', 'unit', 'house', 'townhouse', 'villa', 'studio', 'duplex', 'terrace'];
            breadcrumbs.forEach(a => {
                const text = a.innerText.toLowerCase().trim();
                if (types.includes(text)) result.property_type = text.charAt(0).toUpperCase() + text.slice(1);
            });

            // Price - find text with $ or price indicators
            const allText = document.body.innerText;
            const priceMatch = allText.match(/\$[\d,]+(?:\s*[-–]\s*\$[\d,]+)?|\$[\d,]+[kKmM]?/);
            if (priceMatch) result.price = priceMatch[0];

            // Look for price in specific elements
            const priceEl = document.querySelector('[data-testid="listing-details__summary-title"]');
            if (priceEl) result.price = priceEl.innerText.trim();

            // Beds/baths/parking
            const propList = document.querySelector('ul[aria-label*="bedroom"], ul[class*="property"]');
            if (propList) {
                const items = propList.querySelectorAll('li');
                items.forEach(li => {
                    const aria = li.getAttribute('aria-label') || '';
                    const text = li.innerText.trim();
                    const num = parseInt(text);
                    if (!isNaN(num)) {
                        if (aria.toLowerCase().includes('bedroom')) result.bedrooms = num;
                        else if (aria.toLowerCase().includes('bathroom')) result.bathrooms = num;
                        else if (aria.toLowerCase().includes('car') || aria.toLowerCase().includes('parking')) result.parking = num;
                    }
                });
            }

            // Description - find long paragraph
            const paragraphs = document.querySelectorAll('p');
            for (const p of paragraphs) {
                const text = p.innerText.trim();
                if (text.length > 150) {
                    result.description = text.substring(0, 1000);
                    break;
                }
            }

            // Features
            const features = [];
            const featureEls = document.querySelectorAll('[data-testid="property-features"] span, [class*="PropertyFeatures"] span');
            featureEls.forEach(el => {
                const text = el.innerText.trim();
                if (text && text.length > 2 && text.length < 60 && !features.includes(text)) {
                    features.push(text);
                }
            });
            if (features.length) result.features = features.slice(0, 15);

            // Agent
            const agentLink = document.querySelector('a[href*="/agency/"]');
            if (agentLink) result.agent = agentLink.innerText.trim();

            // Images
            const imgs = document.querySelectorAll('img[src*="reastatic.net"]');
            const imageUrls = [];
            imgs.forEach(img => {
                const src = img.src;
                if ((src.includes('/800x600/') || src.includes('/640x480/') || src.includes('/1024x768/') ||
                    src.includes('/1600x1200/')) &&
                    !src.includes('agency-logo') && !src.includes('agent-profile') &&
                    !src.includes('branding') && !src.includes('avatar')) {
                    const highRes = src.replace(/\/\d+x\d+\//, '/1600x1200/');
                    if (!imageUrls.includes(highRes)) imageUrls.push(highRes);
                }
            });
            if (imageUrls.length) result.images = imageUrls.slice(0, 10);

            return result;
        }''')

        if not data or not data.get('address'):
            return None

        # Get URL and ID
        url = page.url
        prop_id = extract_property_id(url)
        if not prop_id:
            return None

        data['id'] = prop_id
        data['url'] = url.split('?')[0]
        data['source'] = 'realestate'

        # Parse suburb/state/postcode from address
        if 'address' in data:
            addr = data['address']
            addr_match = re.search(r',\s*([A-Za-z\s]+),?\s*(NSW|VIC|QLD|SA|WA|TAS|NT|ACT)\s*(\d{4})?', addr, re.IGNORECASE)
            if addr_match:
                data['suburb'] = addr_match.group(1).strip()
                data['state'] = addr_match.group(2).strip().upper()
                if addr_match.group(3):
                    data['postcode'] = addr_match.group(3)

        data['scraped_at'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        return data

    except Exception as e:
        print(f'  Error extracting data: {e}')
        return None


def download_images(images: list, output_dir: Path) -> None:
    """Download images to output directory."""
    for i, url in enumerate(images[:8]):  # Max 8 images
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                with open(output_dir / f'image_{i+1}.jpg', 'wb') as f:
                    f.write(r.content)
        except Exception:
            pass


def save_property(data: dict, base_output: Path) -> str:
    """Save property data and images."""
    suburb = data.get('suburb', 'unknown').lower().replace(' ', '_')
    prop_id = data['id']

    output_dir = base_output / suburb / prop_id
    output_dir.mkdir(parents=True, exist_ok=True)

    # Download images
    if 'images' in data:
        download_images(data['images'], output_dir)

    # Save metadata
    with open(output_dir / 'metadata.json', 'w') as f:
        json.dump(data, f, indent=2)

    return f'{suburb}/{prop_id}'


def main():
    # Load URLs
    pending_file = Path('pending_realestate.json')
    if not pending_file.exists():
        print('No pending_realestate.json found')
        return

    with open(pending_file) as f:
        urls = json.load(f)

    print(f'Found {len(urls)} URLs to process')

    # Get already scraped IDs
    output_dir = Path('output')
    scraped_ids = set()
    if output_dir.exists():
        for suburb in output_dir.iterdir():
            if suburb.is_dir():
                for prop in suburb.iterdir():
                    if prop.is_dir():
                        scraped_ids.add(prop.name)

    # Filter out already scraped
    remaining = []
    for url in urls:
        prop_id = extract_property_id(url)
        if prop_id and prop_id not in scraped_ids:
            remaining.append(url)

    print(f'Already scraped: {len(scraped_ids)}')
    print(f'Remaining to scrape: {len(remaining)}')

    if not remaining:
        print('Nothing to scrape!')
        return

    # Scrape with Playwright
    stats = {'active': 0, 'sold': 0, 'error': 0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()

        for i, url in enumerate(remaining):
            prop_id = extract_property_id(url)
            clean_url = url.split('?')[0]  # Remove tracking params
            print(f'[{i+1}/{len(remaining)}] {clean_url}')

            try:
                page.goto(clean_url, timeout=30000, wait_until='networkidle')
                page.wait_for_load_state('domcontentloaded')
                # Extra wait for React/JS to render
                page.wait_for_timeout(1000)

                if not is_active_listing(page):
                    print('  -> Sold/404, skipping')
                    stats['sold'] += 1
                    continue

                # Extract data
                data = extract_property_data(page)
                if data:
                    path = save_property(data, output_dir)
                    print(f'  -> Saved: {path}')
                    stats['active'] += 1
                else:
                    print('  -> No data extracted')
                    stats['error'] += 1

            except Exception as e:
                print(f'  -> Error: {e}')
                stats['error'] += 1

        browser.close()

    print(f'\nDone! Active: {stats["active"]}, Sold/404: {stats["sold"]}, Errors: {stats["error"]}')

    # Clean up pending file
    if stats['active'] + stats['sold'] + stats['error'] == len(remaining):
        pending_file.unlink()
        print('Removed pending_realestate.json')


if __name__ == '__main__':
    main()
