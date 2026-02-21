"""Favorite commands management."""

import json
import os
from pathlib import Path
from typing import List, Set
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class FavoriteEntry:
    """Represents a favorite command entry."""
    command: str
    added_at: str
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class FavoritesManager:
    """Manages favorite commands."""

    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = Path.home() / '.smart_history'

        self.config_dir = Path(config_dir)
        self.favorites_file = self.config_dir / 'favorites.json'

        # Ensure config directory exists
        self.config_dir.mkdir(exist_ok=True)

        # Load favorites
        self._favorites: List[FavoriteEntry] = []
        self._load_favorites()

    def _load_favorites(self):
        """Load favorites from file."""
        if not self.favorites_file.exists():
            self._favorites = []
            return

        try:
            with open(self.favorites_file, 'r') as f:
                data = json.load(f)

            self._favorites = []
            for item in data:
                entry = FavoriteEntry(
                    command=item['command'],
                    added_at=item.get('added_at', ''),
                    tags=item.get('tags', [])
                )
                self._favorites.append(entry)
        except Exception as e:
            print(f"Error loading favorites: {e}")
            self._favorites = []

    def _save_favorites(self):
        """Save favorites to file."""
        try:
            data = []
            for entry in self._favorites:
                data.append({
                    'command': entry.command,
                    'added_at': entry.added_at,
                    'tags': entry.tags
                })

            with open(self.favorites_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving favorites: {e}")

    def get_favorites(self) -> List[str]:
        """Get list of favorite commands (just the command strings)."""
        return [entry.command for entry in self._favorites]

    def get_favorite_entries(self) -> List[FavoriteEntry]:
        """Get list of favorite entries with metadata."""
        return self._favorites.copy()

    def add_favorite(self, command: str, tags: List[str] = None):
        """Add a command to favorites."""
        if tags is None:
            tags = []

        # Check if already favorited
        for entry in self._favorites:
            if entry.command == command:
                # Update tags if needed
                if tags:
                    entry.tags = list(set(entry.tags + tags))
                self._save_favorites()
                return

        # Add new favorite
        entry = FavoriteEntry(
            command=command,
            added_at=datetime.now().isoformat(),
            tags=tags
        )
        self._favorites.append(entry)
        self._save_favorites()

    def remove_favorite(self, command: str):
        """Remove a command from favorites."""
        self._favorites = [entry for entry in self._favorites if entry.command != command]
        self._save_favorites()

    def is_favorite(self, command: str) -> bool:
        """Check if a command is in favorites."""
        return any(entry.command == command for entry in self._favorites)

    def clear_favorites(self):
        """Clear all favorites."""
        self._favorites = []
        self._save_favorites()

    def search_favorites(self, keyword: str) -> List[str]:
        """Search favorites by keyword."""
        keyword_lower = keyword.lower()
        return [
            entry.command for entry in self._favorites
            if keyword_lower in entry.command.lower()
        ]

    def add_tag(self, command: str, tag: str):
        """Add a tag to a favorite command."""
        for entry in self._favorites:
            if entry.command == command:
                if tag not in entry.tags:
                    entry.tags.append(tag)
                self._save_favorites()
                return

    def remove_tag(self, command: str, tag: str):
        """Remove a tag from a favorite command."""
        for entry in self._favorites:
            if entry.command == command:
                if tag in entry.tags:
                    entry.tags.remove(tag)
                self._save_favorites()
                return