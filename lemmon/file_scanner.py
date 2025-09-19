"""
File system scanning functionality for Lemmon CLI tool.

Handles recursive directory scanning and media file filtering.
"""

import os
from pathlib import Path
from itertools import filterfalse
from .config import MEDIA_EXTENSIONS


def is_media_file(file_path):
    """Check if a file has a supported media extension."""
    return Path(file_path).suffix.lower() in MEDIA_EXTENSIONS


def scan_directory(directory_path):
    """Scan a directory recursively and return all media files."""
    directory = Path(directory_path)
    
    if not directory.exists():
        raise FileNotFoundError(f"Directory does not exist: {directory_path}")
    
    if not directory.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {directory_path}")
    
    # Use pathlib's rglob for recursive scanning
    all_files = directory.rglob('*')
    
    # Filter to only include files (not directories) with media extensions
    media_files = filter(lambda p: p.is_file() and is_media_file(p), all_files)
    
    return list(media_files)


def get_file_info(file_path):
    """Get file information for indexing."""
    path_obj = Path(file_path)
    stat = path_obj.stat()
    
    return {
        'file_path': str(path_obj.absolute()),
        'file_name': path_obj.name,
        'file_size': stat.st_size,
        'last_modified': stat.st_mtime
    }
