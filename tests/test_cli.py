"""
Unit tests for CLI module.
"""

import unittest
import tempfile
import os
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock
from lemmon.cli import cmd_index, cmd_query, cmd_duplicates, cmd_stats, create_parser


class TestCLI(unittest.TestCase):
    """Test CLI functionality."""
    
    def setUp(self):
        """Set up test environment."""
        # Store original home directory
        self.original_home = os.environ.get('HOME')
        
        # Create temporary directory for testing
        self.test_home = tempfile.mkdtemp()
        os.environ['HOME'] = self.test_home
        
        # Create test directory with media files
        self.test_dir = tempfile.mkdtemp()
        (Path(self.test_dir) / "movie1.mp4").touch()
        (Path(self.test_dir) / "movie2.mkv").touch()
    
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
    
    def test_create_parser(self):
        """Test argument parser creation."""
        parser = create_parser()
        
        # Test that parser is created successfully
        self.assertIsNotNone(parser)
        
        # Test index command
        args = parser.parse_args(['index', self.test_dir])
        self.assertEqual(args.command, 'index')
        self.assertEqual(args.directory, self.test_dir)
        
        # Test query command
        args = parser.parse_args(['query', 'test pattern'])
        self.assertEqual(args.command, 'query')
        self.assertEqual(args.pattern, 'test pattern')
        self.assertFalse(args.case_sensitive)
        
        # Test query command with case sensitive
        args = parser.parse_args(['query', 'test pattern', '--case-sensitive'])
        self.assertEqual(args.command, 'query')
        self.assertTrue(args.case_sensitive)
        
        # Test duplicates command
        args = parser.parse_args(['duplicates'])
        self.assertEqual(args.command, 'duplicates')
        
        # Test stats command
        args = parser.parse_args(['stats'])
        self.assertEqual(args.command, 'stats')
    
    @patch('lemmon.cli.index_directory')
    @patch('lemmon.cli.setup_logger')
    def test_cmd_index_success(self, mock_setup_logger, mock_index_directory):
        """Test successful index command."""
        # Mock logger
        mock_logger = MagicMock()
        mock_log_path = "/tmp/test.log"
        mock_setup_logger.return_value = (mock_logger, mock_log_path)
        
        # Mock index_directory
        mock_index_directory.return_value = (5, [], 10.5)
        
        # Create mock args
        args = MagicMock()
        args.directory = self.test_dir
        args.workers = None
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_index(args)
        
        # Verify calls
        mock_setup_logger.assert_called_once()
        mock_index_directory.assert_called_once_with(self.test_dir, max_workers=None)
        
        # Verify output
        mock_print.assert_any_call("Indexed 5 files in 10.50 seconds")
        mock_print.assert_any_call(f"Log file: {mock_log_path}")
    
    @patch('lemmon.cli.index_directory')
    @patch('lemmon.cli.setup_logger')
    def test_cmd_index_with_errors(self, mock_setup_logger, mock_index_directory):
        """Test index command with errors."""
        # Mock logger
        mock_logger = MagicMock()
        mock_log_path = "/tmp/test.log"
        mock_setup_logger.return_value = (mock_logger, mock_log_path)
        
        # Mock index_directory with errors
        errors = ["Error 1", "Error 2", "Error 3", "Error 4", "Error 5", "Error 6"]
        mock_index_directory.return_value = (3, errors, 8.0)
        
        # Create mock args
        args = MagicMock()
        args.directory = self.test_dir
        args.workers = None
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_index(args)
        
        # Verify error output (should show first 5 errors)
        mock_print.assert_any_call("Encountered 6 errors:")
        mock_print.assert_any_call("  Error 1")
        mock_print.assert_any_call("  ... and 1 more errors")
    
    @patch('lemmon.cli.search_files_by_regex')
    def test_cmd_query_success(self, mock_search):
        """Test successful query command."""
        # Mock search results
        mock_search.return_value = [
            ("/path1/movie1.mp4", "movie1.mp4"),
            ("/path2/movie2.mkv", "movie2.mkv")
        ]
        
        # Create mock args
        args = MagicMock()
        args.pattern = "movie"
        args.case_sensitive = False
        args.no_word_boundary = False  # Default to word boundary enabled
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_query(args)
        
        # Verify calls - word_boundary should be True by default
        mock_search.assert_called_once_with("movie", False, True)  # pattern, case_sensitive, word_boundary
        
        # Verify output
        mock_print.assert_any_call("Found 2 files matching 'movie':")
        mock_print.assert_any_call("-" * 60)
        mock_print.assert_any_call("movie1.mp4" + " " * 31 + "/path1/movie1.mp4")
        mock_print.assert_any_call("movie2.mkv" + " " * 31 + "/path2/movie2.mkv")
    
    @patch('lemmon.cli.search_files_by_regex')
    def test_cmd_query_no_results(self, mock_search):
        """Test query command with no results."""
        # Mock empty search results
        mock_search.return_value = []
        
        # Create mock args
        args = MagicMock()
        args.pattern = "nonexistent"
        args.case_sensitive = False
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_query(args)
        
        # Verify output
        mock_print.assert_any_call("No files found matching pattern: nonexistent")
    
    @patch('lemmon.cli.find_duplicate_files')
    def test_cmd_duplicates_success(self, mock_find_duplicates):
        """Test successful duplicates command."""
        # Mock duplicate results
        mock_find_duplicates.return_value = [
            {
                'name': 'movie1.mp4',
                'count': 2,
                'file_paths': ['/path1/movie1.mp4', '/path2/MOVIE1.MP4']
            }
        ]
        
        # Create mock args
        args = MagicMock()
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_duplicates(args)
        
        # Verify output
        mock_print.assert_any_call("Found 1 sets of duplicate files:")
        mock_print.assert_any_call("-" * 60)
        mock_print.assert_any_call("\nmovie1.mp4 (2 copies):")
        mock_print.assert_any_call("  /path1/movie1.mp4")
        mock_print.assert_any_call("  /path2/MOVIE1.MP4")
    
    @patch('lemmon.cli.find_duplicate_files')
    def test_cmd_duplicates_no_duplicates(self, mock_find_duplicates):
        """Test duplicates command with no duplicates."""
        # Mock empty results
        mock_find_duplicates.return_value = []
        
        # Create mock args
        args = MagicMock()
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_duplicates(args)
        
        # Verify output
        mock_print.assert_any_call("No duplicate files found.")
    
    @patch('lemmon.cli.get_index_stats')
    def test_cmd_stats_success(self, mock_get_stats):
        """Test successful stats command."""
        # Mock stats
        mock_get_stats.return_value = {
            'total_files': 100,
            'total_size': 5000000,
            'unique_names': 95
        }
        
        # Create mock args
        args = MagicMock()
        
        # Capture stdout
        with patch('builtins.print') as mock_print:
            cmd_stats(args)
        
        # Verify output
        mock_print.assert_any_call("Lemmon Database Statistics:")
        mock_print.assert_any_call("-" * 30)
        mock_print.assert_any_call("Total files indexed: 100")
        mock_print.assert_any_call("Unique file names:   95")
        mock_print.assert_any_call("Total size:          5,000,000 bytes")
        mock_print.assert_any_call("Average file size:   50,000 bytes")
