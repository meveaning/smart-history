"""Utility functions for smart-history."""

import os
import sys
import shutil
import platform
from pathlib import Path
from typing import Optional, List, Tuple
from datetime import datetime


def get_shell_type() -> str:
    """Detect current shell type."""
    shell = os.environ.get('SHELL', '').lower()

    if 'zsh' in shell:
        return 'zsh'
    elif 'bash' in shell:
        return 'bash'
    elif 'fish' in shell:
        return 'fish'
    else:
        # Try to detect from parent process
        try:
            import psutil
            parent = psutil.Process(os.getppid())
            parent_name = parent.name().lower()
            if 'zsh' in parent_name:
                return 'zsh'
            elif 'bash' in parent_name:
                return 'bash'
            elif 'fish' in parent_name:
                return 'fish'
        except:
            pass

        # Default to bash
        return 'bash'


def get_history_file_path(shell_type: Optional[str] = None) -> Optional[Path]:
    """Get path to shell history file."""
    if shell_type is None:
        shell_type = get_shell_type()

    home = Path.home()

    if shell_type == 'zsh':
        # Check HISTFILE environment variable
        histfile = os.environ.get('HISTFILE')
        if histfile:
            return Path(histfile).expanduser()
        # Default zsh history location
        return home / '.zsh_history'
    elif shell_type == 'bash':
        return home / '.bash_history'
    elif shell_type == 'fish':
        return home / '.local/share/fish/fish_history'
    else:
        return None


def ensure_dir(path: Path) -> bool:
    """Ensure directory exists, create if not."""
    try:
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception:
        return False


def truncate_string(text: str, max_length: int, ellipsis: str = "...") -> str:
    """Truncate string to maximum length with ellipsis."""
    if len(text) <= max_length:
        return text

    if max_length <= len(ellipsis):
        return ellipsis[:max_length]

    return text[:max_length - len(ellipsis)] + ellipsis


def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """Parse timestamp string to datetime object."""
    try:
        # Try Unix timestamp
        timestamp = int(timestamp_str)
        return datetime.fromtimestamp(timestamp)
    except ValueError:
        pass

    # Try ISO format
    try:
        return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
    except ValueError:
        pass

    # Try common formats
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y/%m/%d %H:%M:%S',
        '%d/%m/%Y %H:%M:%S',
        '%m/%d/%Y %H:%M:%S',
    ]

    for fmt in formats:
        try:
            return datetime.strptime(timestamp_str, fmt)
        except ValueError:
            continue

    return None


def get_terminal_size() -> Tuple[int, int]:
    """Get terminal size (columns, rows)."""
    try:
        size = shutil.get_terminal_size()
        return size.columns, size.lines
    except Exception:
        # Default fallback
        return 80, 24


def is_clipboard_available() -> bool:
    """Check if clipboard is available."""
    try:
        import pyperclip
        # Try a simple test
        pyperclip.copy('test')
        return True
    except Exception:
        return False


def get_platform() -> str:
    """Get platform name."""
    system = platform.system().lower()
    if system == 'darwin':
        return 'macos'
    elif system == 'windows':
        return 'windows'
    elif system == 'linux':
        return 'linux'
    else:
        return system


def add_alias_to_shell(shell_type: str, alias: str = "h") -> bool:
    """Add alias to shell configuration file."""
    home = Path.home()
    alias_line = f"alias {alias}='hist'\n"

    if shell_type == 'bash':
        rc_file = home / '.bashrc'
        if not rc_file.exists():
            rc_file = home / '.bash_profile'
    elif shell_type == 'zsh':
        rc_file = home / '.zshrc'
    else:
        return False

    try:
        # Check if alias already exists
        if rc_file.exists():
            with open(rc_file, 'r') as f:
                content = f.read()
                if f"alias {alias}=" in content:
                    return True  # Already exists

        # Add alias
        with open(rc_file, 'a') as f:
            f.write(f"\n# Smart History alias\n{alias_line}")
        return True
    except Exception:
        return False


def remove_alias_from_shell(shell_type: str, alias: str = "h") -> bool:
    """Remove alias from shell configuration file."""
    home = Path.home()

    if shell_type == 'bash':
        rc_file = home / '.bashrc'
        if not rc_file.exists():
            rc_file = home / '.bash_profile'
    elif shell_type == 'zsh':
        rc_file = home / '.zshrc'
    else:
        return False

    try:
        if not rc_file.exists():
            return True

        with open(rc_file, 'r') as f:
            lines = f.readlines()

        # Filter out alias lines
        new_lines = []
        in_smart_history_section = False
        for i, line in enumerate(lines):
            if line.strip() == '# Smart History alias':
                in_smart_history_section = True
                continue
            elif in_smart_history_section and line.strip().startswith(f'alias {alias}='):
                in_smart_history_section = False
                continue
            elif in_smart_history_section and not line.strip():
                # Skip empty line after alias
                in_smart_history_section = False
                continue
            else:
                new_lines.append(line)

        with open(rc_file, 'w') as f:
            f.writelines(new_lines)

        return True
    except Exception:
        return False