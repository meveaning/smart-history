"""Command line interface for smart-history."""

import click
from typing import Optional, List

from .core import HistoryReader
from .ui import InteractiveUI
from .favorites import FavoritesManager
from .config import Config


@click.group()
@click.version_option()
def cli():
    """Enhanced command line history management tool."""
    pass


@cli.command()
@click.argument('keyword', required=False)
@click.option('--regex', '-r', is_flag=True, help='Use regex pattern matching')
@click.option('--limit', '-l', type=int, default=20, help='Limit number of results')
def search(keyword: Optional[str], regex: bool, limit: int):
    """Search history for commands matching keyword."""
    reader = HistoryReader()
    history = reader.read_history()

    if keyword:
        if regex:
            results = reader.search_regex(keyword, history)
        else:
            results = reader.search_keyword(keyword, history)
    else:
        results = history

    # Display results
    for i, cmd in enumerate(results[:limit], 1):
        click.echo(f"{i:4d}. {cmd}")


@cli.command()
@click.option('--interactive', '-i', is_flag=True, help='Enter interactive mode')
def favorites(interactive: bool):
    """Manage favorite commands."""
    manager = FavoritesManager()

    if interactive:
        ui = InteractiveUI(favorites_mode=True)
        ui.run()
    else:
        favorites = manager.get_favorites()
        if not favorites:
            click.echo("No favorites yet.")
            return

        for i, fav in enumerate(favorites, 1):
            click.echo(f"{i:4d}. {fav}")


@cli.command()
@click.argument('keywords', nargs=-1)
@click.option('--regex', '-r', is_flag=True, help='Use regex pattern matching')
@click.option('--favorites', '-f', is_flag=True, help='Search favorites only')
def hist(keywords: List[str], regex: bool, favorites: bool):
    """Main entry point. With no arguments, enters interactive mode."""
    if not keywords and not favorites:
        # Interactive mode
        ui = InteractiveUI()
        ui.run()
    elif favorites:
        # Search favorites
        manager = FavoritesManager()
        favs = manager.get_favorites()
        if keywords:
            keyword = ' '.join(keywords)
            if regex:
                import re
                pattern = re.compile(keyword)
                favs = [f for f in favs if pattern.search(f)]
            else:
                favs = [f for f in favs if keyword.lower() in f.lower()]

        for i, fav in enumerate(favs, 1):
            click.echo(f"{i:4d}. {fav}")
    else:
        # Quick search
        keyword = ' '.join(keywords)
        reader = HistoryReader()
        history = reader.read_history()

        if regex:
            results = reader.search_regex(keyword, history)
        else:
            results = reader.search_keyword(keyword, history)

        for i, cmd in enumerate(results[:20], 1):
            click.echo(f"{i:4d}. {cmd}")


def main():
    """Main entry point."""
    cli()


if __name__ == '__main__':
    main()