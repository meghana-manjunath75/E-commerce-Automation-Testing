"""Reusable JSON configuration reader for external test data."""

import json
from pathlib import Path
from typing import Any


class ConfigReader:
    """Loads external test configuration and test data from JSON."""

    DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "test_data.json"

    @classmethod
    def load_test_data(cls, config_path: Path | None = None) -> dict[str, Any]:
        """Load and return the JSON test data dictionary.

        Args:
            config_path: Optional override path to a JSON file.

        Returns:
            Parsed dictionary containing URLs, credentials, products, and expected values.
        """
        path = config_path or cls.DEFAULT_CONFIG_PATH
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
