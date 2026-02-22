"""Core functionality for reading and parsing shell history."""

import os
import re
import time
from pathlib import Path
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import subprocess
import sys


@dataclass
class HistoryEntry:
    """Represents a single history entry."""
    command: str
    timestamp: Optional[datetime] = None
    working_dir: Optional[str] = None
    exit_code: Optional[int] = None
    session_id: Optional[str] = None

    def __str__(self) -> str:
        return self.command


class HistoryReader:
    """Reads and parses shell history files."""

    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.history_file = None
        self.shell_type = None
        self._detect_shell_and_history()

    def _detect_shell_and_history(self):
        """Detect current shell and history file path."""
        shell = os.environ.get('SHELL', '')
        if 'zsh' in shell:
            self.shell_type = 'zsh'
            self.history_file = Path.home() / '.zsh_history'
        elif 'bash' in shell:
            self.shell_type = 'bash'
            self.history_file = Path.home() / '.bash_history'
        else:
            # Default to bash
            self.shell_type = 'bash'
            self.history_file = Path.home() / '.bash_history'

        # Check if history file exists
        if not self.history_file.exists():
            # Try to find alternative history file
            if self.shell_type == 'zsh':
                # zsh might use HISTFILE env
                histfile = os.environ.get('HISTFILE')
                if histfile:
                    self.history_file = Path(histfile).expanduser()

    def _read_memory_history(self) -> List[HistoryEntry]:
        """Try to read history from shell memory (more up-to-date)."""
        entries = []
        try:
            if self.shell_type == 'zsh':
                # zsh: fc -l 1 lists all history entries with numbers
                result = subprocess.run(
                    ['zsh', '-c', 'fc -l 1'],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        # Format: "number command"
                        # e.g., "1   echo hello"
                        parts = line.strip().split(None, 1)
                        if len(parts) >= 2:
                            entries.append(HistoryEntry(command=parts[1]))
            elif self.shell_type == 'bash':
                # bash: history command
                result = subprocess.run(
                    ['bash', '-c', 'history'],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        # Format: "number command"
                        parts = line.strip().split(None, 1)
                        if len(parts) >= 2:
                            entries.append(HistoryEntry(command=parts[1]))
        except Exception as e:
            # Silently fall back to file history
            pass

        # Memory history is oldest first, reverse to make newest first
        entries.reverse()
        return entries

    def read_history(self) -> List[HistoryEntry]:
        """Read and parse shell history, preferring memory history if available."""
        # Force write current shell history to file before reading
        try:
            if self.shell_type == 'zsh':
                subprocess.run(['zsh', '-c', 'fc -W'], capture_output=True, timeout=1)
            elif self.shell_type == 'bash':
                subprocess.run(['bash', '-c', 'history -w'], capture_output=True, timeout=1)
        except Exception:
            pass  # Ignore errors, fall back to existing history file

        # First try memory history (most up-to-date)
        memory_entries = self._read_memory_history()
        if memory_entries:
            # Deduplicate memory history
            return self.deduplicate_history(memory_entries)

        # Fall back to file history
        if not self.history_file or not self.history_file.exists():
            return []

        entries = []
        try:
            with open(self.history_file, 'rb') as f:
                content = f.read()

            # Handle different encodings
            try:
                text = content.decode('utf-8')
            except UnicodeDecodeError:
                text = content.decode('latin-1')

            if self.shell_type == 'zsh':
                entries = self._parse_zsh_history(text)
            else:
                entries = self._parse_bash_history(text)

        except Exception as e:
            print(f"Error reading history file: {e}")

        # Reverse to show most recent first
        entries.reverse()
        # Deduplicate
        entries = self.deduplicate_history(entries)
        return entries

    def _parse_zsh_history(self, content: str) -> List[HistoryEntry]:
        """Parse zsh extended history format."""
        entries = []
        lines = content.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # zsh extended history format: ": timestamp:duration;command"
            if line.startswith(':'):
                # Parse timestamp and command
                parts = line.split(';', 1)
                if len(parts) == 2:
                    timestamp_part = parts[0]
                    command = parts[1]

                    # Extract timestamp (e.g., ": 1678886400:0")
                    timestamp_match = re.search(r': (\d+):', timestamp_part)
                    if timestamp_match:
                        timestamp = int(timestamp_match.group(1))
                        dt = datetime.fromtimestamp(timestamp)
                    else:
                        dt = None

                    entries.append(HistoryEntry(
                        command=command,
                        timestamp=dt
                    ))
            else:
                # Simple format without timestamp
                entries.append(HistoryEntry(command=line))

        return entries

    def _parse_bash_history(self, content: str) -> List[HistoryEntry]:
        """Parse bash history format."""
        entries = []
        lines = content.split('\n')

        for line in lines:
            line = line.strip()
            if line:
                entries.append(HistoryEntry(command=line))

        return entries

    def deduplicate_history(self, history: List[HistoryEntry]) -> List[HistoryEntry]:
        """Remove duplicate commands from history, keeping the most recent entry."""
        seen = {}
        # Process in order to keep the first occurrence (most recent when history is newest-first)
        for entry in history:
            cmd = entry.command
            if cmd not in seen:
                seen[cmd] = entry
        # Return in same order (most recent first)
        return list(seen.values())

    def search_keyword(self, keyword: str, history: List[HistoryEntry]) -> List[HistoryEntry]:
        """Search history for commands containing keyword (case-insensitive)."""
        keyword_lower = keyword.lower()
        results = [entry for entry in history if keyword_lower in entry.command.lower()]
        return self.deduplicate_history(results)

    def search_regex(self, pattern: str, history: List[HistoryEntry]) -> List[HistoryEntry]:
        """Search history using regex pattern."""
        try:
            regex = re.compile(pattern)
            results = [entry for entry in history if regex.search(entry.command)]
            return self.deduplicate_history(results)
        except re.error:
            # Invalid regex, fall back to keyword search
            return self.search_keyword(pattern, history)


class HistoryMonitor:
    """Monitors history file for changes."""

    def __init__(self, callback=None):
        self.callback = callback
        self.reader = HistoryReader()
        self.last_mtime = 0
        self.last_size = 0

    def check_for_updates(self) -> bool:
        """Check if history file has been updated."""
        if not self.reader.history_file or not self.reader.history_file.exists():
            return False

        try:
            stat = self.reader.history_file.stat()
            if stat.st_mtime > self.last_mtime or stat.st_size != self.last_size:
                self.last_mtime = stat.st_mtime
                self.last_size = stat.st_size
                if self.callback:
                    self.callback()
                return True
        except Exception:
            pass

        return False

    def start_monitoring(self, interval: float = 1.0):
        """Start monitoring history file (blocking)."""
        try:
            import time
            while True:
                self.check_for_updates()
                time.sleep(interval)
        except KeyboardInterrupt:
            pass