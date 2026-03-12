"""SeenProperties handler for tracking processed property IDs.

Prevents re-scraping of already processed properties.
Storage: seen.json (root directory)
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional


class SeenProperties:
    """Handler for load/save of seen.json, check/add property IDs."""

    def __init__(self, filepath: str = "seen.json"):
        """Initialize SeenProperties handler.

        Args:
            filepath: Path to seen.json file (default: seen.json in current dir)
        """
        self.filepath = Path(filepath)
        self._data: dict = {"properties": {}, "stats": {"total_processed": 0, "last_run": None}}
        self._load()

    def _load(self) -> None:
        """Load seen.json from disk if it exists."""
        if self.filepath.exists():
            with open(self.filepath, "r", encoding="utf-8") as f:
                self._data = json.load(f)

    def save(self) -> None:
        """Save current state to seen.json."""
        # Update last_run timestamp
        self._data["stats"]["last_run"] = datetime.utcnow().isoformat() + "Z"

        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def is_seen(self, property_id: str) -> bool:
        """Check if a property ID has already been processed.

        Args:
            property_id: The unique property identifier

        Returns:
            True if property has been processed before
        """
        return property_id in self._data["properties"]

    def add(self, property_id: str, url: str, source: str) -> None:
        """Add a property to the seen list.

        Args:
            property_id: The unique property identifier
            url: The property URL
            source: The source site (e.g., "realestate" or "domain")
        """
        now = datetime.utcnow().isoformat() + "Z"

        if property_id not in self._data["properties"]:
            self._data["properties"][property_id] = {
                "url": url,
                "first_seen": now,
                "last_updated": now,
                "source": source,
            }
            self._data["stats"]["total_processed"] = len(self._data["properties"])
        else:
            # Update existing entry
            self._data["properties"][property_id]["last_updated"] = now

    def get(self, property_id: str) -> Optional[dict]:
        """Get information about a seen property.

        Args:
            property_id: The unique property identifier

        Returns:
            Property info dict if seen, None otherwise
        """
        return self._data["properties"].get(property_id)

    def get_all_ids(self) -> list[str]:
        """Get all seen property IDs.

        Returns:
            List of all property IDs that have been processed
        """
        return list(self._data["properties"].keys())

    def get_stats(self) -> dict:
        """Get processing statistics.

        Returns:
            Stats dictionary with total_processed and last_run
        """
        return self._data["stats"].copy()

    def get_last_fetch_time(self) -> Optional[datetime]:
        """Get the timestamp of the last email fetch.

        Returns:
            datetime of last fetch, or None if never fetched
        """
        last_fetch = self._data["stats"].get("last_email_fetch")
        if last_fetch:
            return datetime.fromisoformat(last_fetch.replace("Z", "+00:00"))
        return None

    def set_last_fetch_time(self, dt: Optional[datetime] = None) -> None:
        """Set the timestamp of the last email fetch.

        Args:
            dt: datetime to set (default: now UTC)
        """
        if dt is None:
            dt = datetime.utcnow()
        self._data["stats"]["last_email_fetch"] = dt.isoformat() + "Z"

    def clear(self) -> None:
        """Clear all seen properties (use with caution)."""
        self._data = {"properties": {}, "stats": {"total_processed": 0, "last_run": None}}
