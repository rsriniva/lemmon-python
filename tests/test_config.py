"""
Unit tests for config module.
"""

import unittest
from lemmon.config import MEDIA_EXTENSIONS, DEFAULT_MAX_WORKERS, DEFAULT_LOG_LEVEL


class TestConfig(unittest.TestCase):
    """Test configuration settings."""
    
    def test_media_extensions(self):
        """Test that all required media extensions are present."""
        expected_extensions = {'.mkv', '.mp4', '.avi', '.mpg', '.mpeg', '.mov', '.wmv'}
        self.assertEqual(MEDIA_EXTENSIONS, expected_extensions)
    
    def test_media_extensions_case_sensitive(self):
        """Test that extensions are lowercase."""
        for ext in MEDIA_EXTENSIONS:
            self.assertTrue(ext.islower())
            self.assertTrue(ext.startswith('.'))
    
    def test_default_max_workers(self):
        """Test default max workers setting."""
        self.assertIsNone(DEFAULT_MAX_WORKERS)
    
    def test_default_log_level(self):
        """Test default log level setting."""
        self.assertEqual(DEFAULT_LOG_LEVEL, 'INFO')
