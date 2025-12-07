"""Configuration loader for the Security Detection Engine."""

import yaml
from pathlib import Path
from typing import Any, Dict


class ConfigLoader:
    """Load and manage configuration from YAML files."""

    def __init__(self, config_path: str = "config/detection_config.yaml"):
        """
        Initialize the configuration loader.

        Args:
            config_path: Path to the configuration YAML file
        """
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            self._config = yaml.safe_load(f)

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.

        Args:
            key_path: Dot-separated path to config key (e.g., 'detection.isolation_forest.enabled')
            default: Default value if key not found

        Returns:
            Configuration value or default

        Example:
            >>> config = ConfigLoader()
            >>> config.get('detection.isolation_forest.contamination')
            0.1
        """
        keys = key_path.split('.')
        value = self._config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def get_section(self, section: str) -> Dict[str, Any]:
        """
        Get entire configuration section.

        Args:
            section: Section name

        Returns:
            Dictionary containing section configuration
        """
        return self._config.get(section, {})

    @property
    def config(self) -> Dict[str, Any]:
        """Get the entire configuration dictionary."""
        return self._config

    def reload(self) -> None:
        """Reload configuration from file."""
        self.load()
