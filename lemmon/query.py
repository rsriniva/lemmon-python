"""
Query functionality for Lemmon CLI tool.

Handles regex-based file searching and duplicate detection.
"""

import re
from .database import get_connection, close_connection


def search_files_by_regex(pattern, case_sensitive=False, word_boundary=True):
    """Search for files using regex pattern on file names."""
    conn = get_connection()
    
    try:
        # Add word boundaries if requested and pattern doesn't already have them
        if word_boundary and not pattern.startswith(r'\b') and not pattern.endswith(r'\b'):
            # Escape special regex characters in the pattern for word boundary search
            escaped_pattern = re.escape(pattern)
            search_pattern = r'\b' + escaped_pattern + r'\b'
        else:
            search_pattern = pattern
        
        # Compile regex pattern
        flags = 0 if case_sensitive else re.IGNORECASE
        regex = re.compile(search_pattern, flags)
        
        # Get all files from database
        cursor = conn.execute("SELECT file_path, file_name FROM files")
        all_files = cursor.fetchall()
        
        # Filter files matching the regex pattern
        matching_files = []
        for file_path, file_name in all_files:
            if regex.search(file_name):
                matching_files.append((file_path, file_name))
        
        return matching_files
    
    finally:
        close_connection(conn)


def find_duplicate_files():
    """Find files with duplicate names (case-insensitive)."""
    conn = get_connection()
    
    try:
        # Query for duplicate file names (case-insensitive)
        cursor = conn.execute("""
            SELECT LOWER(file_name) as lower_name, 
                   GROUP_CONCAT(file_path, '|') as file_paths,
                   COUNT(*) as count
            FROM files 
            GROUP BY LOWER(file_name)
            HAVING COUNT(*) > 1
            ORDER BY lower_name
        """)
        
        duplicates = []
        for row in cursor.fetchall():
            lower_name, file_paths_str, count = row
            file_paths = file_paths_str.split('|')
            duplicates.append({
                'name': lower_name,
                'count': count,
                'file_paths': file_paths
            })
        
        return duplicates
    
    finally:
        close_connection(conn)


def get_index_stats():
    """Get statistics about the indexed files."""
    conn = get_connection()
    
    try:
        # Get total file count
        cursor = conn.execute("SELECT COUNT(*) FROM files")
        total_files = cursor.fetchone()[0]
        
        # Get total size
        cursor = conn.execute("SELECT SUM(file_size) FROM files")
        total_size = cursor.fetchone()[0] or 0
        
        # Get unique file names
        cursor = conn.execute("SELECT COUNT(DISTINCT LOWER(file_name)) FROM files")
        unique_names = cursor.fetchone()[0]
        
        return {
            'total_files': total_files,
            'total_size': total_size,
            'unique_names': unique_names
        }
    
    finally:
        close_connection(conn)
