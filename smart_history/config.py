"""Configuration management for smart-history."""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, asdict, field


@dataclass
class Config:
    """Configuration for smart-history."""
    # General settings
    default_shell: str = "auto"  # auto, bash, zsh
    history_file: Optional[str] = None
    page_size: int = 20

    # UI settings
    show_timestamps: bool = True
    show_exit_codes: bool = False
    color_scheme: str = "default"  # default, dark, light

    # Search settings
    case_sensitive: bool = False
    fuzzy_search: bool = False

    # Shortcuts
    alias: str = "h"
    copy_on_select: bool = True

    # Advanced
    auto_sync: bool = False
    max_history_size: int = 10000

    # h!前缀触发配置
    prefix_trigger_enabled: bool = True
    prefix_execute_directly: bool = False  # 直接执行还是只输出
    prefix_search_mode: str = "favorites"  # favorites, history, both

    # Internal
    config_version: int = 1


class ConfigManager:
    """Manages configuration loading and saving."""

    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path.home() / '.smart_history'

        self.config_dir = Path(config_dir)
        self.config_file = self.config_dir / 'config.json'

        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)

        # Load or create default config
        self.config = self._load_config()

    def _load_config(self) -> Config:
        """Load configuration from file or create default."""
        if not self.config_file.exists():
            return self._create_default_config()

        try:
            with open(self.config_file, 'r') as f:
                data = json.load(f)

            # Merge with default config to ensure all fields exist
            default = self._create_default_config()
            default_dict = asdict(default)

            # Update with loaded data
            for key, value in data.items():
                if key in default_dict:
                    default_dict[key] = value

            # Create config object
            return Config(**default_dict)
        except Exception as e:
            print(f"Error loading config: {e}")
            return self._create_default_config()

    def _create_default_config(self) -> Config:
        """Create default configuration."""
        return Config()

    def save_config(self):
        """Save configuration to file."""
        try:
            data = asdict(self.config)
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return getattr(self.config, key, default)

    def set(self, key: str, value: Any):
        """Set a configuration value."""
        if hasattr(self.config, key):
            setattr(self.config, key, value)
            self.save_config()
        else:
            raise AttributeError(f"Invalid config key: {key}")

    def update(self, **kwargs):
        """Update multiple configuration values."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
            else:
                raise AttributeError(f"Invalid config key: {key}")
        self.save_config()

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration as dictionary."""
        return asdict(self.config)


# Global config instance
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """Get or create global config manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_config() -> Config:
    """Get current configuration."""
    return get_config_manager().config


def reload_config():
    """Reload configuration from file."""
    global _config_manager
    _config_manager = ConfigManager()