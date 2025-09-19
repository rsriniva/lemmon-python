"""
Unit tests for database module.
"""

import unittest
import tempfile
import os
import sqlite3
from pathlib import Path
from lemmon.database import (
    get_database_path, create_connection, create_tables, 
    get_connection, close_connection
)


class TestDatabase(unittest.TestCase):
    """Test database functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Store original home directory
        self.original_home = os.environ.get('HOME')
        
        # Create temporary directory for testing
        self.test_home = tempfile.mkdtemp()
        os.environ['HOME'] = self.test_home
    
    def tearDown(self):
        """Clean up test environment."""
        # Restore original home directory
        if self.original_home:
            os.environ['HOME'] = self.original_home
        else:
            del os.environ['HOME']
        
        # Clean up test directory
        import shutil
        shutil.rmtree(self.test_home)
    
    def test_get_database_path(self):
        """Test database path generation."""
        db_path = get_database_path()
        
        # Should be in test home directory
        self.assertTrue(str(db_path).startswith(self.test_home))
        self.assertTrue(str(db_path).endswith('.lemmon/lemmon.db'))
        
        # Directory should be created
        self.assertTrue(db_path.parent.exists())
    
    def test_create_connection(self):
        """Test database connection creation."""
        conn = create_connection()
        
        self.assertIsInstance(conn, sqlite3.Connection)
        
        # Test that WAL mode is enabled
        cursor = conn.execute("PRAGMA journal_mode")
        journal_mode = cursor.fetchone()[0]
        self.assertEqual(journal_mode.upper(), 'WAL')
        
        close_connection(conn)
    
    def test_create_tables(self):
        """Test table creation."""
        create_tables()
        
        conn = create_connection()
        cursor = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='files'
        """)
        
        self.assertIsNotNone(cursor.fetchone())
        
        # Check indexes exist
        cursor = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='index' AND name LIKE 'idx_%'
        """)
        indexes = [row[0] for row in cursor.fetchall()]
        
        self.assertIn('idx_file_name', indexes)
        self.assertIn('idx_file_path', indexes)
        
        close_connection(conn)
    
    def test_get_connection(self):
        """Test getting connection with table creation."""
        conn = get_connection()
        
        self.assertIsInstance(conn, sqlite3.Connection)
        
        # Tables should exist
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        self.assertIn('files', tables)
        
        close_connection(conn)
    
    def test_close_connection(self):
        """Test connection closing."""
        conn = create_connection()
        
        # Connection should be open (can execute queries)
        cursor = conn.execute("SELECT 1")
        self.assertIsNotNone(cursor.fetchone())
        
        close_connection(conn)
        
        # Connection should be closed (cannot execute queries)
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
    
    def test_close_none_connection(self):
        """Test closing None connection."""
        # Should not raise an error
        close_connection(None)
