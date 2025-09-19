# Lemmon - Media File Indexer CLI

A command-line tool for indexing media files on disk and querying them using regex patterns.

## Features

- **Multi-threaded indexing** of media files for fast performance
- **SQLite database** storage in `$HOME/.lemmon/`
- **Incremental indexing** to avoid re-indexing existing files
- **Regex-based querying** with case-insensitive search
- **Duplicate detection** based on file names
- **Comprehensive logging** with timestamped files

## Supported Media Formats

- .mkv, .mp4, .avi, .mpg, .mpeg, .mov, .wmv

## Installation

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```
## Usage

### Using the Wrapper Script (Recommended)

```bash
# Make the script executable (first time only)
chmod +x lemmon.sh

# Index files in current directory
./lemmon.sh index

# Index files in specific directory
./lemmon.sh index /path/to/media/files

# Query for files using regex
./lemmon.sh query "Law and Order"

# Find duplicate files
./lemmon.sh duplicates

# Show database statistics
./lemmon.sh stats

# Show help
./lemmon.sh --help
```

### System-wide Installation

```bash
# Install to system-wide location (requires sudo)
sudo ./install.sh

# Or install to user directory
./install.sh

# Then use from anywhere
lemmon index /path/to/media
lemmon query "movie name"
```

### Direct Python Module Usage

```bash
# Using Python module directly
python3 -m lemmon.cli index /path/to/media
python3 -m lemmon.cli query "Law and Order"
```

## Development

This project follows functional programming principles with minimal dependencies, using only Python standard library components.
