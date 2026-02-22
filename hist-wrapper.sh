#!/bin/bash
# Smart History wrapper script - makes 'hist' command available globally

# Change to the project directory
cd "/Users/wqz/Documents/work/tools/smart-history" || cd "$(dirname "$0")" || {
    echo "Error: Cannot change to smart-history directory"
    exit 1
}

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found at $(pwd)/venv"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -e ."
    exit 1
fi

# Run the smart-history CLI
python -m smart_history.cli "$@"