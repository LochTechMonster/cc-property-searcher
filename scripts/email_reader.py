"""Email reader for property alerts from Gmail.

Connects to Gmail via IMAP, extracts tracking URLs from property alert emails,
and resolves them to actual property listing URLs.
"""

import argparse
import re
import sys
from datetime import datetime, timedelta, timezone
from email import policy
from email.parser import BytesParser
from typing import Optional
from urllib.parse import urlparse, parse_qs, unquote

import requests
from bs4 import BeautifulSoup
from imapclient import IMAPClient

from .config import Config
from .seen import SeenProperties


# User agent for resolving redirect URLs
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# Tracking URL patterns to look for
TRACKING_PATTERNS = [
    r"ablink\.campaign\.realestate\.com\.au",
    r"[a-zA-Z0-9]+\.domain\.com\.au/uni/ss",  # Domain uses hex subdomain
    r"click\..*\.realestate\.com\.au",
    r"email\..*\.domain\.com\.au",
]

# Final property URL patterns (what tracking URLs resolve to)
PROPERTY_URL_PATTERNS = [
    r"realestate\.com\.au/property-",
    # Domain property URLs have street number/name before suburb
    # e.g., domain.com.au/123-main-street-mascot-nsw-2020-2020631440
    # Exclude suburb-only pages like domain.com.au/wentworth-point-nsw-2127-2020650397
    r"domain\.com\.au/\d+[a-z]?[-/][^/]+-\d{9,}",  # Must start with street number
]


def is_tracking_url(url: str) -> bool:
    """Check if URL is a tracking/redirect URL.

    Args:
        url: URL to check

    Returns:
        True if URL matches tracking patterns
    """
    for pattern in TRACKING_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            return True
    return False


def is_property_url(url: str) -> bool:
    """Check if URL is a direct property listing URL.

    Args:
        url: URL to check

    Returns:
        True if URL matches property listing patterns
    """
    for pattern in PROPERTY_URL_PATTERNS:
        if re.search(pattern, url, re.IGNORECASE):
            return True
    return False


def extract_property_id_from_url(url: str) -> Optional[str]:
    """Extract property ID from a property URL.

    Args:
        url: Property URL

    Returns:
        Property ID string or None
    """
    # Realestate format: ends with -NNNNNNNNNN
    match = re.search(r"-(\d{9,})(?:\?|$|#)", url)
    if match:
        return match.group(1)

    # Domain format: ends with -NNNNNNNNNN
    match = re.search(r"-(\d{9,})(?:\?|$|#)", url)
    if match:
        return match.group(1)

    return None


# Persistent URL resolution cache to avoid re-resolving tracking URLs
# Stores: tracking_url -> resolved_property_url (or None if failed)
_url_cache: dict[str, Optional[str]] = {}
_url_cache_loaded = False
_URL_CACHE_FILE = "url_cache.json"

# Shared session for connection pooling
_session: Optional[requests.Session] = None


def _load_url_cache() -> None:
    """Load URL cache from disk."""
    global _url_cache, _url_cache_loaded
    if _url_cache_loaded:
        return

    import json
    from pathlib import Path

    cache_path = Path(_URL_CACHE_FILE)
    if cache_path.exists():
        try:
            with open(cache_path, "r", encoding="utf-8") as f:
                _url_cache = json.load(f)
        except (json.JSONDecodeError, IOError):
            _url_cache = {}
    _url_cache_loaded = True


def _save_url_cache() -> None:
    """Save URL cache to disk."""
    import json

    with open(_URL_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(_url_cache, f, indent=2)


def _get_session() -> requests.Session:
    """Get or create a shared requests session for connection pooling."""
    global _session
    if _session is None:
        _session = requests.Session()
        _session.headers.update({"User-Agent": USER_AGENT})
    return _session


def resolve_tracking_url(
    url: str, max_redirects: int = 10, use_cache: bool = True
) -> Optional[str]:
    """Follow redirects to resolve tracking URL to final property URL.

    Args:
        url: Tracking URL to resolve
        max_redirects: Maximum number of redirects to follow
        use_cache: Whether to use URL resolution cache

    Returns:
        Final property URL if resolved, None otherwise
    """
    # Load persistent cache on first use
    if use_cache:
        _load_url_cache()

    # Check cache first
    if use_cache and url in _url_cache:
        return _url_cache[url]

    session = _get_session()
    current_url = url
    result: Optional[str] = None

    for _ in range(max_redirects):
        try:
            response = session.head(
                current_url,
                allow_redirects=False,
                timeout=5,  # Reduced from 10s - most resolve quickly
            )

            if response.status_code in (301, 302, 303, 307, 308):
                location = response.headers.get("Location", "")
                if not location:
                    break

                # Handle relative URLs
                if location.startswith("/"):
                    parsed = urlparse(current_url)
                    location = f"{parsed.scheme}://{parsed.netloc}{location}"

                # Domain uses app.link redirects with $original_url parameter
                # Extract the actual property URL from the redirect
                if "app.link" in location or "/app/" in location:
                    parsed = urlparse(location)
                    params = parse_qs(parsed.query)
                    if "$original_url" in params:
                        original = unquote(params["$original_url"][0])
                        if is_property_url(original):
                            result = original
                            break

                current_url = location

                # Check if we've reached a property URL
                if is_property_url(current_url):
                    result = current_url
                    break
            else:
                # No more redirects
                break

        except requests.RequestException:
            break

    # Final check if current URL is a property URL
    if result is None and is_property_url(current_url):
        result = current_url

    # Cache the result (including None for failed resolutions)
    if use_cache:
        _url_cache[url] = result

    return result


def extract_links_from_html(html_content: str) -> list[str]:
    """Extract all links from HTML email content.

    Args:
        html_content: HTML email body

    Returns:
        List of URLs found in the email
    """
    soup = BeautifulSoup(html_content, "lxml")
    links = []

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        if href and href.startswith("http"):
            links.append(href)

    return links


def extract_property_links_from_html(html_content: str) -> list[str]:
    """Extract likely property links from HTML email content.

    Filters out header/footer links (unsubscribe, ads, etc.) based on
    link text and image alt attributes to avoid unnecessary HTTP requests.

    Args:
        html_content: HTML email body

    Returns:
        List of URLs likely to be property links
    """
    soup = BeautifulSoup(html_content, "lxml")
    links = []

    # Patterns that indicate non-property links
    skip_patterns = [
        "unsubscribe",
        "update your",
        "manage your",
        "advertisement",
        "track property",
        "enter address",
        "see properties",
        "view all",
        "privacy",
        "terms",
    ]

    # Patterns that indicate property links
    property_patterns = [
        "view property",
        r"\d+/\d+",  # Unit numbers like 706/2
        r"\d+\s+\w+\s+(street|st|road|rd|avenue|ave|drive|dr|lane|ln|place|pl|crescent|cres)",
    ]

    import re

    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"]
        if not href or not href.startswith("http"):
            continue

        # Only process tracking URLs
        if not is_tracking_url(href):
            continue

        # Get link text and image alt
        text = a_tag.get_text(strip=True).lower()
        img = a_tag.find("img")
        alt = img.get("alt", "").lower() if img else ""
        combined = f"{text} {alt}"

        # Skip if matches non-property patterns
        if any(skip in combined for skip in skip_patterns):
            continue

        # Include if matches property patterns
        is_property = False
        for pattern in property_patterns:
            if re.search(pattern, combined, re.IGNORECASE):
                is_property = True
                break

        # Also include /uni/ss/ links (realestate property links)
        # but exclude generic /ss/ links (header/footer)
        if "/uni/ss/" in href:
            is_property = True

        if is_property:
            links.append(href)

    return links


def parse_email_body(raw_email: bytes) -> tuple[str, str]:
    """Parse email and extract plain text and HTML bodies.

    Args:
        raw_email: Raw email bytes

    Returns:
        Tuple of (plain_text, html_content)
    """
    msg = BytesParser(policy=policy.default).parsebytes(raw_email)

    plain_text = ""
    html_content = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                plain_text = part.get_content()
            elif content_type == "text/html":
                html_content = part.get_content()
    else:
        content_type = msg.get_content_type()
        if content_type == "text/plain":
            plain_text = msg.get_content()
        elif content_type == "text/html":
            html_content = msg.get_content()

    return plain_text, html_content


def fetch_property_emails(
    config: Optional[Config] = None,
    days: int = 7,
    from_days: int = 0,
    max_emails: Optional[int] = None,
    seen: Optional[SeenProperties] = None,
    verbose: bool = False,
    progress: bool = False,
) -> list[str]:
    """Fetch property URLs from Gmail alerts.

    Args:
        config: Configuration object (optional, will load default)
        days: Number of days to look back (end of range)
        from_days: Start of range in days ago (0 = today, 7 = a week ago)
        max_emails: Maximum number of emails to process (optional, processes all if None)
        seen: SeenProperties handler to skip duplicates (optional)
        verbose: Print debug output during processing
        progress: Print progress status line (less verbose than verbose)

    Returns:
        List of resolved property URLs (new properties not in seen list)

    Example:
        # Last 7 days (default)
        fetch_property_emails(days=7)

        # Between 7 and 14 days ago
        fetch_property_emails(days=14, from_days=7)
    """
    if config is None:
        config = Config()

    gmail_config = config.gmail

    if not gmail_config.get("enabled", True):
        return []

    email_address = gmail_config.get("email", "")
    app_password = gmail_config.get("app_password", "")
    imap_server = gmail_config.get("imap_server", "imap.gmail.com")
    labels = gmail_config.get("labels", ["property-alerts"])
    senders = gmail_config.get("senders", [])

    if not email_address or not app_password:
        raise ValueError("Gmail email and app_password must be configured")

    # Calculate date range
    # days=14, from_days=7 means: from 14 days ago to 7 days ago
    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
    end_date = datetime.now(timezone.utc) - timedelta(days=from_days) if from_days > 0 else None

    if verbose:
        print(f"[debug] Connecting to {imap_server}...")
        print(f"[debug] Labels: {labels}")
        print(f"[debug] Senders filter: {len(senders)} configured")
        print(f"[debug] Date range: {cutoff_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d') if end_date else 'now'}")

    # Connect to Gmail
    with IMAPClient(imap_server, ssl=True) as client:
        client.login(email_address, app_password)

        if verbose:
            print("[debug] Login successful")

        all_property_urls: list[str] = []
        emails_processed = 0

        # Search in each label
        for label in labels:
            try:
                client.select_folder(label, readonly=True)
            except Exception as e:
                if verbose:
                    print(f"[debug] Failed to select folder '{label}': {e}")
                continue

            # Build search criteria
            search_criteria = ["SINCE", cutoff_date.strftime("%d-%b-%Y")]
            if end_date:
                search_criteria.extend(["BEFORE", end_date.strftime("%d-%b-%Y")])

            # Search for messages
            message_ids = client.search(search_criteria)

            if verbose:
                print(f"[debug] Found {len(message_ids)} messages in '{label}'")

            if not message_ids:
                continue

            # Limit number of emails if specified
            if max_emails is not None:
                remaining = max_emails - emails_processed
                if remaining <= 0:
                    break
                message_ids = message_ids[:remaining]

            # Fetch messages
            messages = client.fetch(message_ids, ["ENVELOPE", "BODY[]"])
            total_messages = len(messages)

            for idx, (msg_id, data) in enumerate(messages.items(), 1):
                envelope = data[b"ENVELOPE"]
                raw_email = data[b"BODY[]"]

                # Progress status line
                if progress and not verbose:
                    print(f"\r        Processing email {idx}/{total_messages}...", end="", flush=True)

                # Check sender if filter configured
                if senders:
                    sender_addr = ""
                    if envelope.from_:
                        sender_obj = envelope.from_[0]
                        # Decode bytes to string if needed
                        mailbox = sender_obj.mailbox.decode() if isinstance(sender_obj.mailbox, bytes) else sender_obj.mailbox
                        host = sender_obj.host.decode() if isinstance(sender_obj.host, bytes) else sender_obj.host
                        sender_addr = f"{mailbox}@{host}"

                    if not any(s.lower() in sender_addr.lower() for s in senders):
                        if verbose:
                            print(f"[debug] Skipping email from: {sender_addr}")
                        continue

                emails_processed += 1

                # Get subject for logging
                subject = ""
                if verbose and envelope.subject:
                    subject = envelope.subject.decode("utf-8", errors="replace") if isinstance(envelope.subject, bytes) else envelope.subject
                    print(f"[debug] Processing email {emails_processed}: {subject[:50]}...")

                # Parse email body
                _, html_content = parse_email_body(raw_email)

                if not html_content:
                    if verbose:
                        print(f"[debug]   No HTML content")
                    continue

                # Extract links - use smart extraction to filter out header/footer links
                all_links = extract_links_from_html(html_content)
                property_links = extract_property_links_from_html(html_content)
                direct_links = [l for l in all_links if is_property_url(l)]

                if verbose:
                    print(f"[debug]   Links: {len(all_links)} total, {len(property_links)} likely property, {len(direct_links)} direct")

                # Find property URLs
                resolved_count = 0

                # First add any direct property URLs
                for link in direct_links:
                    all_property_urls.append(link)

                # Then resolve likely property tracking links
                for link_idx, link in enumerate(property_links, 1):
                    if progress and not verbose:
                        print(f"\r        Processing email {idx}/{total_messages}, resolving URL {link_idx}/{len(property_links)}...", end="", flush=True)
                    resolved = resolve_tracking_url(link)
                    if resolved:
                        all_property_urls.append(resolved)
                        resolved_count += 1

                if verbose and property_links:
                    print(f"[debug]   Resolved {resolved_count}/{len(property_links)} tracking URLs")

    if verbose:
        print(f"[debug] Total URLs before dedup: {len(all_property_urls)}")

    # Save URL cache after processing
    if _url_cache_loaded:
        _save_url_cache()

    if progress and not verbose:
        print(f"\r        Processed {emails_processed} emails, found {len(all_property_urls)} URLs" + " " * 20)

    # Deduplicate by property ID
    unique_urls: dict[str, str] = {}
    for url in all_property_urls:
        prop_id = extract_property_id_from_url(url)
        if prop_id and prop_id not in unique_urls:
            # Check if already seen
            if seen is None or not seen.is_seen(prop_id):
                unique_urls[prop_id] = url
            elif verbose:
                print(f"[debug] Skipping seen property: {prop_id}")

    if verbose:
        print(f"[debug] Unique properties: {len(unique_urls)}")

    return list(unique_urls.values())


def main():
    """CLI entry point for email reader."""
    parser = argparse.ArgumentParser(
        description="Fetch property URLs from Gmail alerts"
    )
    parser.add_argument(
        "--days",
        "-d",
        type=int,
        default=7,
        help="Number of days to look back (default: 7)",
    )
    parser.add_argument(
        "--max-emails",
        "-n",
        type=int,
        default=None,
        help="Maximum number of emails to process (default: all)",
    )
    parser.add_argument(
        "--config",
        "-c",
        default="preferences.md",
        help="Path to config file (default: preferences.md)",
    )
    parser.add_argument(
        "--skip-seen",
        action="store_true",
        help="Skip properties already in seen.json",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print debug output during processing",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output URLs as JSON array (for pipeline integration)",
    )

    args = parser.parse_args()

    try:
        config = Config(args.config)
        seen = SeenProperties() if args.skip_seen else None

        if not args.json:
            limit_msg = f" (max {args.max_emails} emails)" if args.max_emails else ""
            print(f"Fetching property emails from last {args.days} days{limit_msg}...")

        urls = fetch_property_emails(
            config=config,
            days=args.days,
            max_emails=args.max_emails,
            seen=seen,
            verbose=args.verbose,
        )

        if urls:
            if args.json:
                import json
                print(json.dumps(urls))
            else:
                print(f"\nFound {len(urls)} property URLs:")
                for i, url in enumerate(urls, 1):
                    prop_id = extract_property_id_from_url(url) or "unknown"
                    source = "domain" if "domain.com.au" in url else "realestate"
                    print(f"  {i}. [{source}] {prop_id}: {url}")
        else:
            if args.json:
                print("[]")
            else:
                print("\nNo new property URLs found.")

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
