"""Tests for CLI functionality."""

import sys
from click.testing import CliRunner
from smart_history.cli import hist


def test_version():
    """Test version command."""
    runner = CliRunner()
    result = runner.invoke(hist, ['--version'])
    assert result.exit_code == 0
    assert 'version' in result.output.lower()


def test_help():
    """Test help command."""
    runner = CliRunner()
    result = runner.invoke(hist, ['--help'])
    assert result.exit_code == 0
    assert 'Enhanced command line history' in result.output


def test_search_keyword():
    """Test keyword search."""
    runner = CliRunner()
    # Mock test - just ensure command doesn't crash
    result = runner.invoke(hist, ['testkeyword'])
    # Should not crash
    assert result.exit_code == 0


def test_favorites_flag():
    """Test --favorites flag."""
    runner = CliRunner()
    result = runner.invoke(hist, ['--favorites'])
    # Should not crash, may show "No favorites found"
    assert result.exit_code == 0