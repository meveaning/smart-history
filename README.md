# Smart History

Enhanced command line history management tool.

## Features

1. **Basic History Reading** - Automatically reads bash/zsh history files, parses zsh timestamps
2. **Quick Search & Filtering** - Keyword search with real-time filtering, optional regex support
3. **Interactive Terminal Interface** - Interactive mode with keyboard navigation and clipboard copy
4. **Command Favorites** - Mark and manage favorite commands
5. **Convenient Invocation** - Short alias support and quick search from command line

## Installation

```bash
# Install from source (development)
git clone https://github.com/yourusername/smart-history.git
cd smart-history
pip install -e .

# Or install via pip (when published)
pip install smart-history
```

## Usage

### Interactive Mode
```bash
hist
```
Enter interactive mode with `hist>` prompt. Use arrow keys to navigate, type to filter, press Enter to copy to clipboard, `f` to favorite, `q` to quit.

### Quick Search
```bash
hist git  # Search for commands containing "git"
hist search "docker.*run"  # Regex search
```

### View Favorites
```bash
hist --favorites
```

### Global Alias
After installation, you can add an alias to your shell config:
```bash
alias h='hist'
```

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=smart_history
```

## License

MIT