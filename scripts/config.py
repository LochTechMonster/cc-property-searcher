"""Configuration loader for property email analyzer.

Loads and parses preferences.md YAML config with gmail, scraping, analysis,
and preferences sections. Credentials are loaded separately from credentials.yaml.
"""

import re
from pathlib import Path
from typing import Any, Optional

import yaml


def load_credentials(filepath: str = "credentials.yaml") -> dict:
    """Load credentials from credentials.yaml.

    Args:
        filepath: Path to credentials.yaml file

    Returns:
        Dictionary with credentials (gmail.email, gmail.app_password)

    Raises:
        FileNotFoundError: If credentials.yaml doesn't exist
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(
            f"Credentials file not found: {filepath}\n"
            "Copy credentials.yaml.example to credentials.yaml and fill in your details."
        )

    content = path.read_text(encoding="utf-8")
    creds = yaml.safe_load(content)
    return creds if creds else {}


def load_config(filepath: str = "preferences.md") -> dict:
    """Load and parse preferences.md configuration.

    The preferences.md file contains YAML configuration. This function
    extracts YAML content (either from code blocks or raw yaml).

    Args:
        filepath: Path to preferences.md file

    Returns:
        Dictionary with parsed configuration

    Raises:
        FileNotFoundError: If preferences.md doesn't exist
        ValueError: If YAML parsing fails
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {filepath}")

    content = path.read_text(encoding="utf-8")

    # Try to extract YAML from code blocks first
    yaml_blocks = re.findall(r"```ya?ml\s*(.*?)```", content, re.DOTALL)
    if yaml_blocks:
        yaml_content = "\n".join(yaml_blocks)
    else:
        # Treat entirely as YAML (might be indented content)
        yaml_content = content

    # Parse YAML
    config = yaml.safe_load(yaml_content)
    if config is None:
        config = {}

    return config


def get_gmail_config(config: Optional[dict] = None, credentials: Optional[dict] = None) -> dict:
    """Get Gmail configuration section.

    Args:
        config: Pre-loaded config dict, or None to load from default path
        credentials: Pre-loaded credentials dict, or None to load from default path

    Returns:
        Gmail configuration dict with keys:
        - enabled: bool
        - method: str ("imap" or "oauth")
        - imap_server: str
        - email: str
        - app_password: str
        - labels: list[str]
        - senders: list[str]
    """
    if config is None:
        config = load_config()

    if credentials is None:
        credentials = load_credentials()

    gmail = config.get("gmail", {})
    gmail_creds = credentials.get("gmail", {})

    return {
        "enabled": gmail.get("enabled", True),
        "method": gmail.get("method", "imap"),
        "imap_server": gmail.get("imap_server", "imap.gmail.com"),
        "email": gmail_creds.get("email", gmail.get("email", "")),
        "app_password": gmail_creds.get("app_password", gmail.get("app_password", "")),
        "labels": gmail.get("labels", ["property-alerts"]),
        "senders": gmail.get("senders", []),
    }


def get_scraping_config(config: Optional[dict] = None) -> dict:
    """Get scraping configuration section.

    Args:
        config: Pre-loaded config dict, or None to load from default path

    Returns:
        Scraping configuration dict with keys:
        - request_delay: float (seconds between requests)
        - use_playwright: str ("fallback" or "always")
        - image_limit: int (max images to download)
    """
    if config is None:
        config = load_config()

    scraping = config.get("scraping", {})

    return {
        "request_delay": scraping.get("request_delay", 1.5),
        "use_playwright": scraping.get("use_playwright", "fallback"),
        "image_limit": scraping.get("image_limit", 20),
    }


def get_analysis_config(config: Optional[dict] = None) -> dict:
    """Get analysis configuration section.

    Args:
        config: Pre-loaded config dict, or None to load from default path

    Returns:
        Analysis configuration dict with keys:
        - min_score_for_summary: int (minimum score to include in summary)
    """
    if config is None:
        config = load_config()

    analysis = config.get("analysis", {})

    return {
        "min_score_for_summary": analysis.get("min_score_for_summary", 60),
    }


def get_preferences(config: Optional[dict] = None) -> dict[str, Any]:
    """Get property preferences section.

    Args:
        config: Pre-loaded config dict, or None to load from default path

    Returns:
        Preferences dictionary with feature names as keys and
        their descriptions/importance as values
    """
    if config is None:
        config = load_config()

    return config.get("preferences", {})


class Config:
    """Main configuration class with lazy loading."""

    def __init__(self, filepath: str = "preferences.md", credentials_path: str = "credentials.yaml"):
        """Initialize configuration.

        Args:
            filepath: Path to preferences.md file
            credentials_path: Path to credentials.yaml file
        """
        self.filepath = filepath
        self.credentials_path = credentials_path
        self._config: Optional[dict] = None
        self._credentials: Optional[dict] = None

    @property
    def config(self) -> dict:
        """Lazy-load and cache the configuration."""
        if self._config is None:
            self._config = load_config(self.filepath)
        return self._config

    @property
    def credentials(self) -> dict:
        """Lazy-load and cache the credentials."""
        if self._credentials is None:
            self._credentials = load_credentials(self.credentials_path)
        return self._credentials

    @property
    def gmail(self) -> dict:
        """Get Gmail configuration."""
        return get_gmail_config(self.config, self.credentials)

    @property
    def scraping(self) -> dict:
        """Get scraping configuration."""
        return get_scraping_config(self.config)

    @property
    def analysis(self) -> dict:
        """Get analysis configuration."""
        return get_analysis_config(self.config)

    @property
    def preferences(self) -> dict:
        """Get property preferences."""
        return get_preferences(self.config)

    def reload(self) -> None:
        """Force reload of configuration from disk."""
        self._config = None
        self._credentials = None
