"""
Database operations for Lemmon CLI tool.

Handles SQLite database creation, connection, and basic operations
for storing and querying indexed media files.
"""

import sqlite3
import os
from pathlib import Path


def get_database_path():
    """Get the path to the Lemmon database file."""
    home_dir = Path.home()
    lemmon_dir = home_dir / ".lemmon"
    lemmon_dir.mkdir(exist_ok=True)
    return lemmon_dir / "lemmon.db"


def create_connection():
    """Create and return a connection to the SQLite database."""
    db_path = get_database_path()
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")  # Enable WAL mode for better concurrency
    return conn


def create_tables():
    """Create the necessary tables for the Lemmon database."""
    conn = create_connection()
    
    # Create the main files table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL UNIQUE,
            file_name TEXT NOT NULL,
            file_size INTEGER,
            last_modified REAL,
            indexed_at REAL DEFAULT (julianday('now'))
        )
    """)
    
    # Create index on file_name for faster queries
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_file_name 
        ON files(file_name)
    """)
    
    # Create index on file_path for faster path-based queries
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_file_path 
        ON files(file_path)
    """)
    
    conn.commit()
    conn.close()


def get_connection():
    """Get a database connection, creating tables if they don't exist."""
    create_tables()
    return create_connection()


def close_connection(conn):
    """Close a database connection."""
    if conn:
        conn.close()
