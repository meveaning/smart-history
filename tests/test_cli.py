"""Tests for CLI functionality."""

import sys
from click.testing import CliRunner
from smart_history.cli import cli


def test_cli_version():
    """Test version command."""
    runner = CliRunner()
    result = runner.invoke(cli, ['--version'])
    assert result.exit_code == 0
    assert 'version' in result.output.lower()


def test_cli_help():
    """Test help command."""
    runner = CliRunner()
    result = runner.invoke(cli, ['--help'])
    assert result.exit_code == 0
    assert 'Enhanced command line history' in result.output


def test_search_command():
    """Test search command."""
    runner = CliRunner()
    result = runner.invoke(cli, ['search', '--help'])
    assert result.exit_code == 0
    assert 'Search history' in result.output


def test_favorites_command():
    """Test favorites command."""
    runner = CliRunner()
    result = runner.invoke(cli, ['favorites', '--help'])
    assert result.exit_code == 0
    assert 'Manage favorite commands' in result.output


def test_hist_command():
    """Test main hist command."""
    runner = CliRunner()
    result = runner.invoke(cli, ['hist', '--help'])
    assert result.exit_code == 0
    assert 'Main entry point' in result.output