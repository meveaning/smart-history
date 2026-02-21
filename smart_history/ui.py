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
            'selected': 'ansigreen bold',
            'normal': '',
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

        return kb

    def _refresh_display(self, app):
        """Refresh the display."""
        # In a real implementation, we would update the layout
        # For now, we'll rely on the prompt toolkit to redraw
        app.invalidate()

    def _get_display_text(self):
        """Get formatted text for display."""
        lines = []

        # Header
        if self.favorites_mode:
            lines.append(FormattedText([('class:prompt', "Favorites Mode - ")]))
        else:
            lines.append(FormattedText([('class:prompt', "Smart History - ")]))

        lines.append(FormattedText([
            ('class:prompt', f"Filter: {self.current_filter} | "),
            ('class:prompt', f"Showing {len(self.filtered_history)}/{len(self.history)} commands")
        ]))

        lines.append(FormattedText([('', "")]))  # Empty line

        # History entries
        for i, entry in enumerate(self.filtered_history[:20]):  # Show first 20
            if i == self.selected_index:
                # Selected entry
                prefix = "> "
                style = "class:selected"
                favorite_indicator = "★ " if self.favorites_manager.is_favorite(entry.command) else "  "
            else:
                prefix = "  "
                style = "class:normal"
                favorite_indicator = "★ " if self.favorites_manager.is_favorite(entry.command) else "  "

            # Truncate long commands
            display_cmd = entry.command
            if len(display_cmd) > 80:
                display_cmd = display_cmd[:77] + "..."

            lines.append(FormattedText([
                (style, f"{prefix}{favorite_indicator}{display_cmd}")
            ]))

        # Footer
        lines.append(FormattedText([('', "")]))
        lines.append(FormattedText([
            ('class:prompt', "↑↓: Navigate | Enter: Copy | f: Favorite | q: Quit")
        ]))

        return lines

    def run(self):
        """Run the interactive UI."""
        session = PromptSession(
            message=[('class:prompt', 'hist> ')],
            completer=HistoryCompleter(self.history),
            key_bindings=self.bindings,
            style=self.style,
            complete_while_typing=True,
            refresh_interval=0.5,
        )

        try:
            while True:
                try:
                    # Get user input
                    user_input = session.prompt()

                    if user_input.strip().lower() in ('q', 'quit', 'exit'):
                        break
                    elif user_input.strip().lower() in ('fav', 'favorites'):
                        # Switch to favorites mode
                        ui = InteractiveUI(favorites_mode=True)
                        ui.run()
                        break
                    else:
                        # Apply filter
                        self._apply_filter(user_input)

                        # Create a simple display
                        print(f"\nFilter: '{user_input}' - Showing {len(self.filtered_history)} commands")
                        for i, entry in enumerate(self.filtered_history[:20], 1):
                            prefix = ">" if i-1 == self.selected_index else " "
                            fav = "★ " if self.favorites_manager.is_favorite(entry.command) else "  "
                            print(f"{prefix}{fav}{i:3d}. {entry.command[:80]}")

                        print("\nPress Enter to copy selected command, arrows to navigate, q to quit")

                except KeyboardInterrupt:
                    break
                except EOFError:
                    break

        except Exception as e:
            print(f"Error in interactive mode: {e}")