#!/bin/bash
#
# Lemmon CLI Tool Wrapper Script
# A CLI tool for indexing media files on disk
#
# Usage: ./lemmon.sh [command] [options]
# Example: ./lemmon.sh index /path/to/media
#          ./lemmon.sh query "movie name"
#          ./lemmon.sh duplicates
#          ./lemmon.sh stats
#

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if we're in a virtual environment or use system Python
if [ -n "$VIRTUAL_ENV" ]; then
    PYTHON_CMD="python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    echo "Error: Python not found. Please install Python 3.6 or later." >&2
    exit 1
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
REQUIRED_VERSION="3.6"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Error: Python $REQUIRED_VERSION or later is required. Found Python $PYTHON_VERSION." >&2
    exit 1
fi

# Change to the script directory to ensure relative imports work
cd "$SCRIPT_DIR"

# Execute the Lemmon CLI tool with all passed arguments
exec $PYTHON_CMD -m lemmon.cli "$@"
