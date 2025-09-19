"""
Unit tests for indexer module.
"""

import unittest
import tempfile
import os
import sqlite3
from pathlib import Path
from lemmon.indexer import (
    file_already_indexed, index_single_file, index_files_batch, index_directory
)
from lemmon.database import create_tables, get_connection, close_connection


class TestIndexer(unittest.TestCase):
    """Test indexing functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Store original home directory
        self.original_home = os.environ.get('HOME')
        
        # Create temporary directory for testing
        self.test_home = tempfile.mkdtemp()
        self.test_dir = tempfile.mkdtemp()
        os.environ['HOME'] = self.test_home
        
        # Create database and tables
        create_tables()
        
        # Create test files
        self.create_test_files()
    
    def tearDown(self):
        """Clean up test environment."""
        # Restore original home directory
        if self.original_home:
            os.environ['HOME'] = self.original_home
        else:
            del os.environ['HOME']
        
        # Clean up test directories
        import shutil
        shutil.rmtree(self.test_home)
        shutil.rmtree(self.test_dir)
    
    def create_test_files(self):
        """Create test media files."""
        # Create media files
        (Path(self.test_dir) / "movie1.mp4").touch()
        (Path(self.test_dir) / "movie2.mkv").touch()
        (Path(self.test_dir) / "subdir").mkdir()
        (Path(self.test_dir) / "subdir" / "movie3.avi").touch()
        
        # Create non-media files (should be ignored)
        (Path(self.test_dir) / "document.txt").touch()
        (Path(self.test_dir) / "readme.md").touch()
    
    def test_file_already_indexed_true(self):
        """Test file already indexed returns True."""
        conn = get_connection()
        
        # Insert a test file
        conn.execute("""
            INSERT INTO files (file_path, file_name, file_size, last_modified)
            VALUES ('/test/movie.mp4', 'movie.mp4', 1000, 1234567890)
        """)
        conn.commit()
        
        # Check if file is indexed
        result = file_already_indexed(conn, '/test/movie.mp4')
        self.assertTrue(result)
        
        close_connection(conn)
    
    def test_file_already_indexed_false(self):
        """Test file already indexed returns False."""
        conn = get_connection()
        
        # Check if non-existent file is indexed
        result = file_already_indexed(conn, '/nonexistent/movie.mp4')
        self.assertFalse(result)
        
        close_connection(conn)
    
    def test_index_single_file_success(self):
        """Test successful single file indexing."""
        conn = get_connection()
        
        test_file = Path(self.test_dir) / "movie1.mp4"
        success, result = index_single_file(conn, str(test_file))
        
        self.assertTrue(success)
        self.assertEqual(result, "movie1.mp4")
        
        # Check file was inserted into database
        cursor = conn.execute("SELECT file_name FROM files WHERE file_path = ?", (str(test_file.absolute()),))
        row = cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], "movie1.mp4")
        
        close_connection(conn)
    
    def test_index_single_file_nonexistent(self):
        """Test indexing non-existent file."""
        conn = get_connection()
        
        success, result = index_single_file(conn, "/nonexistent/file.mp4")
        
        self.assertFalse(success)
        self.assertIn("No such file or directory", result)
        
        close_connection(conn)
    
    def test_index_files_batch_success(self):
        """Test successful batch file indexing."""
        test_files = [
            str(Path(self.test_dir) / "movie1.mp4"),
            str(Path(self.test_dir) / "movie2.mkv"),
            str(Path(self.test_dir) / "subdir" / "movie3.avi")
        ]
        
        indexed_count, errors = index_files_batch(test_files, max_workers=2)
        
        self.assertEqual(indexed_count, 3)
        self.assertEqual(len(errors), 0)
        
        # Verify files were indexed
        conn = get_connection()
        cursor = conn.execute("SELECT COUNT(*) FROM files")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 3)
        close_connection(conn)
    
    def test_index_files_batch_with_errors(self):
        """Test batch indexing with some errors."""
        test_files = [
            str(Path(self.test_dir) / "movie1.mp4"),  # Valid
            "/nonexistent/file.mp4",  # Invalid
            str(Path(self.test_dir) / "movie2.mkv")   # Valid
        ]
        
        indexed_count, errors = index_files_batch(test_files, max_workers=2)
        
        self.assertEqual(indexed_count, 2)
        self.assertEqual(len(errors), 1)
        self.assertIn("nonexistent/file.mp4", errors[0])
    
    def test_index_directory_success(self):
        """Test successful directory indexing."""
        indexed_count, errors, elapsed_time = index_directory(self.test_dir, max_workers=2)
        
        # Should index 3 media files (movie1.mp4, movie2.mkv, movie3.avi)
        self.assertEqual(indexed_count, 3)
        self.assertEqual(len(errors), 0)
        self.assertGreater(elapsed_time, 0)
    
    def test_index_directory_nonexistent(self):
        """Test indexing non-existent directory."""
        with self.assertRaises(FileNotFoundError):
            index_directory("/nonexistent/directory")
    
    def test_index_directory_empty(self):
        """Test indexing empty directory."""
        empty_dir = tempfile.mkdtemp()
        try:
            indexed_count, errors, elapsed_time = index_directory(empty_dir)
            
            self.assertEqual(indexed_count, 0)
            self.assertEqual(len(errors), 0)
            self.assertGreaterEqual(elapsed_time, 0)
        finally:
            import shutil
            shutil.rmtree(empty_dir)
