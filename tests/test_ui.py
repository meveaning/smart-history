"""Tests for UI functionality."""

import pytest
from smart_history.ui import InteractiveUI
from smart_history.favorites import FavoritesManager
from smart_history.core import HistoryEntry


def test_interactive_ui_initialization():
    """Test InteractiveUI initialization."""
    ui = InteractiveUI(favorites_mode=False)
    assert ui.favorites_mode == False
    assert ui.favorites_manager is not None
    assert ui.reader is not None

    ui_fav = InteractiveUI(favorites_mode=True)
    assert ui_fav.favorites_mode == True


def test_apply_filter():
    """Test filter application."""
    ui = InteractiveUI(favorites_mode=False)

    # Mock history
    ui.history = [
        HistoryEntry(command="git status"),
        HistoryEntry(command="ls -la"),
        HistoryEntry(command="git commit"),
        HistoryEntry(command="docker ps"),
    ]

    # Test empty filter
    ui._apply_filter("")
    assert len(ui.filtered_history) == 4

    # Test git filter
    ui._apply_filter("git")
    assert len(ui.filtered_history) == 2
    assert all("git" in entry.command.lower() for entry in ui.filtered_history)

    # Test case-insensitive filter
    ui._apply_filter("GIT")
    assert len(ui.filtered_history) == 2

    # Test no matches
    ui._apply_filter("nonexistent")
    assert len(ui.filtered_history) == 0


def test_favorites_manager_basics():
    """Test FavoritesManager basic operations."""
    import tempfile
    import json
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmpdir:
        manager = FavoritesManager(config_dir=tmpdir)

        # Initially empty
        assert manager.get_favorites() == []

        # Add favorite
        manager.add_favorite("git status")
        assert len(manager.get_favorites()) == 1
        assert "git status" in manager.get_favorites()

        # Check if favorite
        assert manager.is_favorite("git status") == True
        assert manager.is_favorite("ls -la") == False

        # Add another with tags
        manager.add_favorite("docker ps", tags=["docker", "monitoring"])
        assert len(manager.get_favorites()) == 2

        # Remove favorite
        manager.remove_favorite("git status")
        assert len(manager.get_favorites()) == 1
        assert "git status" not in manager.get_favorites()

        # Clear all
        manager.clear_favorites()
        assert len(manager.get_favorites()) == 0


def test_favorites_manager_persistence():
    """Test FavoritesManager persistence."""
    import tempfile
    import json
    from pathlib import Path

    with tempfile.TemporaryDirectory() as tmpdir:
        # First manager instance
        manager1 = FavoritesManager(config_dir=tmpdir)
        manager1.add_favorite("git status")
        manager1.add_favorite("ls -la", tags=["file", "list"])

        # Second manager instance should load same data
        manager2 = FavoritesManager(config_dir=tmpdir)
        favorites = manager2.get_favorites()
        assert len(favorites) == 2
        assert "git status" in favorites
        assert "ls -la" in favorites

        # Check tags were preserved
        entries = manager2.get_favorite_entries()
        ls_entry = next(e for e in entries if e.command == "ls -la")
        assert "file" in ls_entry.tags
        assert "list" in ls_entry.tags