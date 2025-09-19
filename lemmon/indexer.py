"""
Core indexing functionality for Lemmon CLI tool.

Handles multi-threaded file indexing and database operations.
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import chain
from .database import get_connection, close_connection
from .file_scanner import scan_directory, get_file_info
from .config import DEFAULT_MAX_WORKERS


def file_already_indexed(conn, file_path):
    """Check if a file is already indexed in the database."""
    cursor = conn.execute(
        "SELECT 1 FROM files WHERE file_path = ?", 
        (file_path,)
    )
    return cursor.fetchone() is not None


def index_single_file(conn, file_path):
    """Index a single file into the database."""
    try:
        file_info = get_file_info(file_path)
        
        # Insert file information into database
        conn.execute("""
            INSERT OR REPLACE INTO files 
            (file_path, file_name, file_size, last_modified, indexed_at)
            VALUES (?, ?, ?, ?, julianday('now'))
        """, (
            file_info['file_path'],
            file_info['file_name'], 
            file_info['file_size'],
            file_info['last_modified']
        ))
        
        return True, file_info['file_name']
    except Exception as e:
        return False, str(e)


def index_files_batch(file_paths, max_workers=None):
    """Index a batch of files using multi-threading."""
    if max_workers is None:
        max_workers = DEFAULT_MAX_WORKERS or os.cpu_count()
    
    indexed_count = 0
    errors = []
    
    # Create a separate database connection for each thread
    def index_with_connection(file_path):
        conn = get_connection()
        try:
            success, result = index_single_file(conn, file_path)
            conn.commit()
            return success, result, file_path
        except Exception as e:
            conn.rollback()
            return False, str(e), file_path
        finally:
            close_connection(conn)
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all file indexing tasks
        future_to_file = {
            executor.submit(index_with_connection, file_path): file_path 
            for file_path in file_paths
        }
        
        # Process completed tasks
        for future in as_completed(future_to_file):
            success, result, file_path = future.result()
            
            if success:
                indexed_count += 1
            else:
                errors.append(f"{file_path}: {result}")
    
    return indexed_count, errors


def index_directory(directory_path, max_workers=None):
    """Index all media files in a directory recursively."""
    start_time = time.time()
    
    # Scan directory for media files
    media_files = scan_directory(directory_path)
    
    if not media_files:
        return 0, [], time.time() - start_time
    
    # Convert Path objects to strings
    file_paths = [str(f) for f in media_files]
    
    # Index files using multi-threading
    indexed_count, errors = index_files_batch(file_paths, max_workers)
    
    elapsed_time = time.time() - start_time
    
    return indexed_count, errors, elapsed_time
