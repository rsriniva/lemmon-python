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

## Testing

Run the complete test suite using the test runner script:

```bash
# Run all tests
./run_tests.sh

# Run tests with verbose output
./run_tests.sh -v

# Run tests with coverage report
./run_tests.sh -c

# Run tests quietly (minimal output)
./run_tests.sh -q

# Show help
./run_tests.sh --help
```

### Test Coverage

The test suite includes 50 comprehensive tests covering:
- Configuration settings
- File scanning and media detection
- Database operations
- Multi-threaded indexing
- Query functionality and regex search
- Duplicate detection
- Logging system
- CLI interface and command handling

All tests pass successfully and provide comprehensive coverage of the codebase.

## Development

This project follows functional programming principles with minimal dependencies, using only Python standard library components.
