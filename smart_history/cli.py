"""Command line interface for smart-history."""

import click
import subprocess
import pyperclip
from typing import Optional, List

from .core import HistoryReader
from .ui import InteractiveUI
from .favorites import FavoritesManager
from .config import Config, get_config










@click.command(context_settings={"ignore_unknown_options": True, "allow_extra_args": True})
@click.version_option()
@click.argument('keywords', nargs=-1)
@click.option('--regex', '-r', is_flag=True, help='Use regex pattern matching')
@click.option('--favorites', '-f', is_flag=True, help='Search favorites only')
@click.option('--limit', '-l', type=int, default=100, help='Limit number of results (default: 100)')
@click.option('--all', '-a', 'show_all', is_flag=True, help='Show all results (no limit)')
@click.option('--interactive', '-i', is_flag=True, help='Enter interactive mode')
@click.option('--execute', '-e', 'execute_keyword', type=str, help='Search and execute favorites matching keyword (alternative to ! prefix)')
def hist(keywords, regex, favorites, limit, show_all, interactive, execute_keyword):
    """Enhanced command line history management tool.

    Without arguments: enters interactive mode.
    With keywords: searches history for matching commands.
    Use --favorites to search favorites instead of full history.
    Use --interactive to explicitly enter interactive mode.
    Use --all to show all results (no limit).
    Default limit is 100 results.
    """
    # 检查是否使用-e/--execute选项
    if execute_keyword is not None:
        config = get_config()
        if not getattr(config, 'prefix_trigger_enabled', True):
            click.echo("!前缀触发功能已禁用，使用 hist config set prefix_trigger_enabled true 启用")
            return 1

        # 调用前缀触发UI
        from .ui import PrefixTriggerUI
        ui = PrefixTriggerUI(initial_filter=execute_keyword)
        selected_command = ui.run()

        if selected_command:
            if getattr(config, 'prefix_execute_directly', True):
                click.echo(f"执行: {selected_command}")
                try:
                    pyperclip.copy(selected_command)
                except Exception as e:
                    click.echo(f"⚠️ 无法复制到剪贴板: {e}")
                subprocess.run(selected_command, shell=True)
                return 0
            else:
                click.echo(selected_command)
                try:
                    pyperclip.copy(selected_command)
                    click.echo("📋 命令已复制到剪贴板")
                except Exception as e:
                    click.echo(f"⚠️ 无法复制到剪贴板: {e}")
                return 0
        else:
            click.echo("取消选择或没有匹配的命令")
            return 1

    # 检查是否触发!前缀模式
    if keywords and keywords[0].startswith('!'):
        # 检查前缀触发功能是否启用
        config = get_config()
        if not getattr(config, 'prefix_trigger_enabled', True):
            # 功能禁用，回退到普通搜索
            pass  # 继续执行下面的普通搜索逻辑
        else:
            # 移除"!"前缀，获取搜索词
            if len(keywords[0]) > 1:
                search_term = keywords[0][1:]
            else:
                search_term = ""

            # 合并所有关键词（支持带空格的关键词）
            if len(keywords) > 1:
                search_term = ' '.join([search_term] + list(keywords[1:]))

            # 调用前缀触发UI
            from .ui import PrefixTriggerUI
            ui = PrefixTriggerUI(initial_filter=search_term)
            selected_command = ui.run()

            if selected_command:
                if getattr(config, 'prefix_execute_directly', True):
                    click.echo(f"执行: {selected_command}")
                    try:
                        pyperclip.copy(selected_command)
                    except Exception as e:
                        click.echo(f"⚠️ 无法复制到剪贴板: {e}")
                    subprocess.run(selected_command, shell=True)
                    return 0
                else:
                    click.echo(selected_command)
                    try:
                        pyperclip.copy(selected_command)
                        click.echo("📋 命令已复制到剪贴板")
                    except Exception as e:
                        click.echo(f"⚠️ 无法复制到剪贴板: {e}")
                    return 0
            else:
                click.echo("取消选择或没有匹配的命令")
                return 1

    # Explicit interactive mode
    if interactive:
        ui = InteractiveUI()
        ui.run()
        return

    # Search favorites
    if favorites:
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

        # Deduplicate favorites results
        seen = set()
        dedup_favs = []
        for fav in favs:
            if fav not in seen:
                seen.add(fav)
                dedup_favs.append(fav)
        favs = dedup_favs

        if not favs:
            click.echo("No favorites found.")
            return

        if show_all:
            display_favs = favs
        else:
            display_favs = favs[:limit]

        for i, fav in enumerate(display_favs, 1):
            click.echo(f"{i:4d}. {fav}")
        return

    # Quick search or interactive mode
    if not keywords:
        # No keywords, no favorites flag - enter interactive mode
        ui = InteractiveUI()
        ui.run()
    else:
        # Quick search
        keyword = ' '.join(keywords)
        reader = HistoryReader()
        history = reader.read_history()

        if regex:
            results = reader.search_regex(keyword, history)
        else:
            results = reader.search_keyword(keyword, history)

        if not results:
            click.echo("No matching commands found.")
            return

        if show_all:
            display_results = results
        else:
            display_results = results[:limit]

        for i, cmd in enumerate(display_results, 1):
            click.echo(f"{i:4d}. {cmd}")


def main():
    """Main entry point."""
    hist()


if __name__ == '__main__':
    main()