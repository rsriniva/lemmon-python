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

```bash
# Index files in current directory
lemmon index

# Index files in specific directory
lemmon index /path/to/media/files

# Query for files using regex
lemmon query "Law and Order"

# Show help
lemmon help
```

## Development

This project follows functional programming principles with minimal dependencies, using only Python standard library components.
