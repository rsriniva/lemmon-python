"""
Command-line interface for Lemmon CLI tool.

Handles command parsing and user interaction.
"""

import argparse
import sys
from pathlib import Path
from .indexer import index_directory
from .query import search_files_by_regex, find_duplicate_files, get_index_stats
from .logger import setup_logger, log_indexing_start, log_indexing_complete, log_error
from .database import create_tables


def cmd_index(args):
    """Handle the index command."""
    directory_path = args.directory or "."
    
    # Set up logging
    logger, log_path = setup_logger()
    
    try:
        # Log start of indexing
        logger.info(f"Starting indexing of directory: {directory_path}")
        
        # Perform indexing
        indexed_count, errors, elapsed_time = index_directory(
            directory_path, 
            max_workers=args.workers
        )
        
        # Log completion
        log_indexing_complete(logger, indexed_count, errors, elapsed_time)
        
        # Display results
        print(f"Indexed {indexed_count} files in {elapsed_time:.2f} seconds")
        print(f"Log file: {log_path}")
        
        if errors:
            print(f"Encountered {len(errors)} errors:")
            for error in errors[:5]:  # Show first 5 errors
                print(f"  {error}")
            if len(errors) > 5:
                print(f"  ... and {len(errors) - 5} more errors")
    
    except Exception as e:
        log_error(logger, f"Indexing failed: {e}")
        print(f"Error: {e}")
        sys.exit(1)


def cmd_query(args):
    """Handle the query command."""
    try:
        # Search for files matching the regex pattern
        # Default to word boundary enabled unless --no-word-boundary is specified
        word_boundary = not getattr(args, 'no_word_boundary', False)
        matching_files = search_files_by_regex(
            args.pattern, 
            args.case_sensitive, 
            word_boundary
        )
        
        if not matching_files:
            print(f"No files found matching pattern: {args.pattern}")
            return
        
        # Display results
        print(f"Found {len(matching_files)} files matching '{args.pattern}':")
        print("-" * 60)
        
        for file_path, file_name in matching_files:
            print(f"{file_name:<40} {file_path}")
    
    except Exception as e:
        print(f"Query error: {e}")
        sys.exit(1)


def cmd_duplicates(args):
    """Handle the duplicates command."""
    try:
        duplicates = find_duplicate_files()
        
        if not duplicates:
            print("No duplicate files found.")
            return
        
        print(f"Found {len(duplicates)} sets of duplicate files:")
        print("-" * 60)
        
        for dup in duplicates:
            print(f"\n{dup['name']} ({dup['count']} copies):")
            for file_path in dup['file_paths']:
                print(f"  {file_path}")
    
    except Exception as e:
        print(f"Duplicates error: {e}")
        sys.exit(1)


def cmd_stats(args):
    """Handle the stats command."""
    try:
        stats = get_index_stats()
        
        print("Lemmon Database Statistics:")
        print("-" * 30)
        print(f"Total files indexed: {stats['total_files']}")
        print(f"Unique file names:   {stats['unique_names']}")
        print(f"Total size:          {stats['total_size']:,} bytes")
        
        if stats['total_files'] > 0:
            avg_size = stats['total_size'] / stats['total_files']
            print(f"Average file size:   {avg_size:,.0f} bytes")
    
    except Exception as e:
        print(f"Stats error: {e}")
        sys.exit(1)


def create_parser():
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog='lemmon',
        description='A CLI tool for indexing media files on disk'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Index command
    index_parser = subparsers.add_parser('index', help='Index media files in a directory')
    index_parser.add_argument(
        'directory', 
        nargs='?', 
        help='Directory to index (default: current directory)'
    )
    index_parser.add_argument(
        '--workers', 
        type=int, 
        help='Number of worker threads (default: all CPU cores)'
    )
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Search for files using regex pattern')
    query_parser.add_argument('pattern', help='Regex pattern to search for')
    query_parser.add_argument(
        '--case-sensitive', 
        action='store_true', 
        help='Make search case-sensitive'
    )
    query_parser.add_argument(
        '--no-word-boundary', 
        action='store_true', 
        help='Disable word boundary matching (allows substring matches)'
    )
    
    # Duplicates command
    duplicates_parser = subparsers.add_parser('duplicates', help='Find duplicate files')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show database statistics')
    
    return parser


def main():
    """Main entry point for the CLI."""
    # Initialize database
    create_tables()
    
    # Create parser and parse arguments
    parser = create_parser()
    args = parser.parse_args()
    
    # Handle commands
    if args.command == 'index':
        cmd_index(args)
    elif args.command == 'query':
        cmd_query(args)
    elif args.command == 'duplicates':
        cmd_duplicates(args)
    elif args.command == 'stats':
        cmd_stats(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
