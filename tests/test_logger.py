"""
Unit tests for logger module.
"""

import unittest
import tempfile
import os
import logging
from pathlib import Path
from lemmon.logger import (
    setup_logger, log_indexing_start, log_indexing_progress, 
    log_indexing_complete, log_error
)


class TestLogger(unittest.TestCase):
    """Test logging functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Store original tmp directory
        self.original_tmp = os.environ.get('TMPDIR', '/tmp')
        
        # Create temporary directory for testing
        self.test_tmp = tempfile.mkdtemp()
        os.environ['TMPDIR'] = self.test_tmp
    
    def tearDown(self):
        """Clean up test environment."""
        # Restore original tmp directory
        os.environ['TMPDIR'] = self.original_tmp
        
        # Clean up test directory
        import shutil
        shutil.rmtree(self.test_tmp)
    
    def test_setup_logger(self):
        """Test logger setup."""
        logger, log_path = setup_logger("test_logger")
        
        # Logger should be created
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, "test_logger")
        
        # Log path should be in /tmp directory (not test_tmp since we're using /tmp in the code)
        self.assertTrue(log_path.startswith('/tmp'))
        self.assertTrue(log_path.endswith('.log'))
        
        # Log file should be created
        self.assertTrue(Path(log_path).exists())
    
    def test_log_indexing_start(self):
        """Test indexing start logging."""
        logger, log_path = setup_logger("test_start")
        
        log_indexing_start(logger, "/test/path", 100)
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Starting indexing of 100 files in: /test/path", log_content)
    
    def test_log_indexing_progress(self):
        """Test indexing progress logging."""
        logger, log_path = setup_logger("test_progress")
        
        log_indexing_progress(logger, 50, 100)
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Indexed 50/100 files (50.0%)", log_content)
    
    def test_log_indexing_complete(self):
        """Test indexing completion logging."""
        logger, log_path = setup_logger("test_complete")
        
        errors = ["Error 1", "Error 2"]
        log_indexing_complete(logger, 95, errors, 10.5)
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Indexing completed: 95 files indexed in 10.50 seconds", log_content)
            self.assertIn("Encountered 2 errors during indexing:", log_content)
            self.assertIn("Error 1", log_content)
            self.assertIn("Error 2", log_content)
    
    def test_log_indexing_complete_no_errors(self):
        """Test indexing completion logging with no errors."""
        logger, log_path = setup_logger("test_complete_no_errors")
        
        log_indexing_complete(logger, 100, [], 5.0)
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Indexing completed: 100 files indexed in 5.00 seconds", log_content)
            self.assertNotIn("Encountered", log_content)
    
    def test_log_error_with_exception(self):
        """Test error logging with exception."""
        logger, log_path = setup_logger("test_error")
        
        try:
            raise ValueError("Test error")
        except ValueError as e:
            log_error(logger, "Test message", e)
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Test message: Test error", log_content)
    
    def test_log_error_without_exception(self):
        """Test error logging without exception."""
        logger, log_path = setup_logger("test_error_no_exc")
        
        log_error(logger, "Simple error message")
        
        # Check log content
        with open(log_path, 'r') as f:
            log_content = f.read()
            self.assertIn("Simple error message", log_content)
