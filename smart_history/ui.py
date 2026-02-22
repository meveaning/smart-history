"""Interactive terminal UI for smart-history."""

import sys
from typing import List, Optional, Callable
from dataclasses import dataclass

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.styles import Style
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.application import Application
from prompt_toolkit.layout import Layout, HSplit, Window
from prompt_toolkit.widgets import SearchToolbar, TextArea
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.containers import ScrollOffsets

import pyperclip

from .core import HistoryReader, HistoryEntry
from .favorites import FavoritesManager
from .config import get_config


class HistoryCompleter(Completer):
    """Auto-completion based on history."""

    def __init__(self, history: List[HistoryEntry]):
        self.history = history

    def get_completions(self, document, complete_event):
        word = document.get_word_before_cursor()
        for entry in self.history:
            if word.lower() in entry.command.lower():
                yield Completion(
                    entry.command,
                    start_position=-len(word),
                    display=entry.command[:50] + "..." if len(entry.command) > 50 else entry.command
                )


class InteractiveUI:
    """Interactive terminal UI for browsing and searching history."""

    def __init__(self, favorites_mode: bool = False):
        self.favorites_mode = favorites_mode
        self.reader = HistoryReader()
        self.favorites_manager = FavoritesManager()

        if favorites_mode:
            self.history = [HistoryEntry(command=cmd) for cmd in self.favorites_manager.get_favorites()]
        else:
            self.history = self.reader.read_history()

        self.filtered_history: List[HistoryEntry] = []
        self.current_filter = ""
        self.selected_index = 0

        # Initialize filtered history
        self._apply_filter("")

        # Setup key bindings
        self.bindings = self._create_key_bindings()

        # Setup style
        self.style = Style.from_dict({
            'prompt': 'ansicyan bold',
            'selected': 'reverse ansigreen bold',  # 反转颜色更明显
            'normal': '',
            'favorite': 'ansimagenta bold',
            'history': '',
        })

    def _apply_filter(self, filter_text: str):
        """Apply filter to history."""
        self.current_filter = filter_text
        if not filter_text:
            self.filtered_history = self.history[:]
        else:
            self.filtered_history = [
                entry for entry in self.history
                if filter_text.lower() in entry.command.lower()
            ]

        # Reset selection
        if self.filtered_history:
            self.selected_index = min(self.selected_index, len(self.filtered_history) - 1)
        else:
            self.selected_index = 0

    def _create_key_bindings(self):
        """Create key bindings for interactive mode."""
        kb = KeyBindings()

        @kb.add('c-c')
        @kb.add('q')
        def _(event):
            """Quit on Ctrl+C or q."""
            event.app.exit()

        @kb.add('up')
        def _(event):
            """Move selection up."""
            if self.filtered_history:
                self.selected_index = max(0, self.selected_index - 1)
                self._refresh_display(event.app)

        @kb.add('down')
        def _(event):
            """Move selection down."""
            if self.filtered_history:
                self.selected_index = min(len(self.filtered_history) - 1, self.selected_index + 1)
                self._refresh_display(event.app)

        @kb.add('enter')
        def _(event):
            """Copy selected command to clipboard and exit."""
            if self.filtered_history and self.selected_index < len(self.filtered_history):
                selected = self.filtered_history[self.selected_index].command
                try:
                    pyperclip.copy(selected)
                    # Show brief message
                    message = f"Copied to clipboard: {selected[:50]}..."
                    if len(selected) <= 50:
                        message = f"Copied to clipboard: {selected}"

                    # We'll handle this differently in the display
                    # For now, just copy and exit
                    event.app.exit(result=selected)
                except Exception as e:
                    print(f"Error copying to clipboard: {e}")

        @kb.add('f')
        def _(event):
            """Toggle favorite status of selected command."""
            if self.filtered_history and self.selected_index < len(self.filtered_history):
                selected = self.filtered_history[self.selected_index].command
                if self.favorites_manager.is_favorite(selected):
                    self.favorites_manager.remove_favorite(selected)
                else:
                    self.favorites_manager.add_favorite(selected)
                self._refresh_display(event.app)

        # Handle character input for filtering
        @kb.add('<any>')
        def _(event):
            """Handle character input for filtering."""
            char = event.key_sequence[0].key
            # Ignore control characters and special keys
            if len(char) == 1 and ord(char) >= 32 and ord(char) <= 126:
                self.current_filter += char
                self._apply_filter(self.current_filter)
                self._refresh_display(event.app)

        # Handle backspace
        @kb.add('c-h')  # Ctrl+H is backspace in some terminals
        def _(event):
            """Handle backspace for filtering."""
            if self.current_filter:
                self.current_filter = self.current_filter[:-1]
                self._apply_filter(self.current_filter)
                self._refresh_display(event.app)

        # Handle delete
        @kb.add('delete')
        def _(event):
            """Handle delete for filtering."""
            if self.current_filter:
                self.current_filter = self.current_filter[:-1]
                self._apply_filter(self.current_filter)
                self._refresh_display(event.app)

        # Handle escape to clear filter
        @kb.add('escape')
        def _(event):
            """Clear filter on escape."""
            if self.current_filter:
                self.current_filter = ""
                self._apply_filter(self.current_filter)
                self._refresh_display(event.app)

        return kb

    def _refresh_display(self, app):
        """Refresh the display."""
        # In a real implementation, we would update the layout
        # For now, we'll rely on the prompt toolkit to redraw
        app.invalidate()

    def _get_display_text(self):
        """Get formatted text for display."""
        from prompt_toolkit.formatted_text import FormattedText

        fragments = []

        # No header here - it's in the separate header window
        # Just show the history entries

        # History entries
        for i, entry in enumerate(self.filtered_history[:20]):  # Show first 20
            is_selected = i == self.selected_index
            is_favorite = self.favorites_manager.is_favorite(entry.command)

            # Row number
            row_num = f"{i+1:3d}. "
            if is_selected:
                fragments.append(('class:selected', "▶ "))
                fragments.append(('class:selected', row_num))
            else:
                fragments.append(('', "  "))
                fragments.append(('', row_num))

            # Favorite indicator
            if is_favorite:
                fragments.append(('class:favorite', "★ "))
            else:
                fragments.append(('', "  "))

            # Command text
            display_cmd = entry.command
            if len(display_cmd) > 70:
                display_cmd = display_cmd[:67] + "..."

            if is_selected:
                fragments.append(('class:selected', display_cmd))
            else:
                fragments.append(('', display_cmd))

            fragments.append(('', "\n"))

        # If no commands to show
        if not self.filtered_history:
            fragments.append(('class:prompt', "\n  No commands match current filter"))

        return FormattedText(fragments)

    def run(self):
        """Run the interactive UI."""
        from prompt_toolkit.layout import Layout, HSplit, Window
        from prompt_toolkit.layout.controls import FormattedTextControl
        from prompt_toolkit.application import Application
        from prompt_toolkit.formatted_text import FormattedText

        # Create a FormattedTextControl for displaying history
        display_control = FormattedTextControl(
            text=self._get_display_text,
            focusable=True,
        )

        # Create header with status
        header_text = lambda: FormattedText([
            ('class:prompt', "★ " if self.favorites_mode else "📜 "),
            ('class:prompt bold', "Smart History" + (" - f" if self.favorites_mode else "")),
            ('class:prompt', f" | Filter: '{self.current_filter}'"),
            ('class:prompt', f" | {len(self.filtered_history)}/{len(self.history)} commands"),
        ])

        footer_text = lambda: FormattedText([
            ('class:prompt', "↑↓:Navigate • Enter:Copy • f:Toggle favorite • q:Quit"),
        ])

        # Create layout
        body = HSplit([
            Window(height=1, content=FormattedTextControl(header_text)),
            Window(content=display_control),
            Window(height=1, content=FormattedTextControl(footer_text)),
        ])

        # Create application
        app = Application(
            layout=Layout(body),
            key_bindings=self.bindings,
            style=self.style,
            full_screen=False,
            mouse_support=False,
        )

        # Run the application
        try:
            result = app.run()
            if result:
                print(f"\n📋 Copied to clipboard: {result[:80]}{'...' if len(result) > 80 else ''}")
        except KeyboardInterrupt:
            print("\n✗ Interrupted")
        except Exception as e:
            print(f"Error in interactive mode: {e}")


class PrefixTriggerUI(InteractiveUI):
    """交互式选择器，专门用于h!前缀触发功能。"""

    def __init__(self, initial_filter: str = ""):
        # 只搜索收藏命令
        super().__init__(favorites_mode=True)
        self.initial_filter = initial_filter
        self.current_filter = initial_filter
        # 直接应用过滤，避免父类空过滤的影响
        self._apply_filter(initial_filter)

    def _apply_filter(self, filter_text: str):
        """应用过滤，支持模糊匹配。"""
        self.current_filter = filter_text
        config = get_config()

        if not filter_text:
            self.filtered_history = self.history[:]
        else:
            fuzzy_enabled = getattr(config, 'fuzzy_search', False)

            if fuzzy_enabled:
                # 模糊匹配：搜索词的每个字符按顺序出现在命令中（不要求连续）
                filter_lower = filter_text.lower()
                self.filtered_history = [
                    entry for entry in self.history
                    if self._fuzzy_match(filter_lower, entry.command.lower())
                ]
            else:
                # 默认子字符串匹配
                filter_lower = filter_text.lower()
                self.filtered_history = [
                    entry for entry in self.history
                    if filter_lower in entry.command.lower()
                ]

        # Reset selection
        if self.filtered_history:
            self.selected_index = min(self.selected_index, len(self.filtered_history) - 1)
        else:
            self.selected_index = 0

    def _fuzzy_match(self, pattern: str, text: str) -> bool:
        """简单的模糊匹配：检查pattern的每个字符是否按顺序出现在text中。"""
        if not pattern:
            return True

        i = 0
        for char in text:
            if i < len(pattern) and char == pattern[i]:
                i += 1
            if i == len(pattern):
                return True
        return i == len(pattern)

    def _create_key_bindings(self):
        """重写键盘绑定，只保留导航和执行功能，移除收藏切换功能。"""
        kb = KeyBindings()

        @kb.add('c-c')
        @kb.add('q')
        def _(event):
            """Quit on Ctrl+C or q."""
            event.app.exit()

        @kb.add('up')
        def _(event):
            """Move selection up."""
            if self.filtered_history:
                self.selected_index = max(0, self.selected_index - 1)
                self._refresh_display(event.app)

        @kb.add('down')
        def _(event):
            """Move selection down."""
            if self.filtered_history:
                self.selected_index = min(len(self.filtered_history) - 1, self.selected_index + 1)
                self._refresh_display(event.app)

        @kb.add('enter')
        def _(event):
            """直接返回选中的命令字符串。"""
            if self.filtered_history and self.selected_index < len(self.filtered_history):
                selected = self.filtered_history[self.selected_index].command
                event.app.exit(result=selected)

        return kb

    def _get_display_text(self):
        """自定义显示文本，隐藏不必要的元素。"""
        from prompt_toolkit.formatted_text import FormattedText

        fragments = []

        # 显示标题
        fragments.append(('class:prompt', f"收藏命令搜索: '{self.current_filter}'\n\n"))

        # 命令列表
        for i, entry in enumerate(self.filtered_history[:20]):
            is_selected = i == self.selected_index
            row_num = f"{i+1:3d}. "

            if is_selected:
                fragments.append(('class:selected', "▶ "))
                fragments.append(('class:selected', row_num))
                fragments.append(('class:selected', entry.command))
            else:
                fragments.append(('', "  "))
                fragments.append(('', row_num))
                fragments.append(('', entry.command))

            fragments.append(('', "\n"))

        if not self.filtered_history:
            if not self.history:
                fragments.append(('class:prompt', "\n  🎯 您还没有收藏任何命令\n"))
                fragments.append(('class:prompt', "  先使用 hist 进入交互模式，按 f 键收藏常用命令\n"))
                fragments.append(('class:prompt', "  或直接添加收藏: hist -f add '你的命令'\n"))
            else:
                fragments.append(('class:prompt', f"\n  🔍 没有找到匹配 '{self.current_filter}' 的收藏命令\n"))
                fragments.append(('class:prompt', "  提示: 使用 hist config set fuzzy_search true 启用模糊匹配\n"))

        return FormattedText(fragments)

    def run(self):
        """运行UI并返回选中的命令，不打印复制消息。"""
        import sys

        # 检查是否在真实终端中
        if not sys.stdin.isatty():
            # 非终端环境：回退到简单命令行界面
            return self._run_simple()

        # 正常终端环境：使用原有的交互式界面
        return self._run_interactive()

    def _run_interactive(self):
        """原有的交互式终端界面。"""
        from prompt_toolkit.layout import Layout, HSplit, Window
        from prompt_toolkit.layout.controls import FormattedTextControl
        from prompt_toolkit.application import Application
        from prompt_toolkit.formatted_text import FormattedText

        # Create a FormattedTextControl for displaying history
        display_control = FormattedTextControl(
            text=self._get_display_text,
            focusable=True,
        )

        # Create layout without header and footer
        body = HSplit([
            Window(content=display_control),
        ])

        # Create application
        app = Application(
            layout=Layout(body),
            key_bindings=self.bindings,
            style=self.style,
            full_screen=False,
            mouse_support=False,
        )

        # Run the application
        try:
            return app.run()
        except KeyboardInterrupt:
            return None
        except Exception as e:
            print(f"Error in prefix trigger mode: {e}")
            return None

    def _run_simple(self):
        """简单命令行界面，用于非终端环境。"""
        if not self.filtered_history:
            if not self.history:
                print("\n🎯 您还没有收藏任何命令")
                print("先使用 hist 进入交互模式，按 f 键收藏常用命令")
                print("或直接添加收藏: hist -f add '你的命令'")
            else:
                print(f"\n🔍 没有找到匹配 '{self.current_filter}' 的收藏命令")
                print("提示: 使用 hist config set fuzzy_search true 启用模糊匹配")
            return None

        # 显示匹配的收藏命令
        print(f"收藏命令搜索: '{self.current_filter}'\n")
        for i, entry in enumerate(self.filtered_history, 1):
            print(f"{i:3d}. {entry.command}")

        # 如果只有一个匹配项，直接返回
        if len(self.filtered_history) == 1:
            print(f"\n📋 找到1个匹配命令:")
            return self.filtered_history[0].command

        # 多个匹配项：让用户选择
        print(f"\n📋 找到{len(self.filtered_history)}个匹配命令")
        print("输入序号选择命令（回车取消）")

        while True:
            try:
                choice = input("选择: ").strip()
                if choice == "":
                    print("取消选择")
                    return None

                idx = int(choice) - 1
                if 0 <= idx < len(self.filtered_history):
                    return self.filtered_history[idx].command
                else:
                    print(f"请输入 1-{len(self.filtered_history)} 之间的数字")
            except ValueError:
                print("请输入有效的数字")
            except KeyboardInterrupt:
                print("\n取消选择")
                return None