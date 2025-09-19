"""
Unit tests for file_scanner module.
"""

import unittest
import tempfile
import os
from pathlib import Path
from lemmon.file_scanner import is_media_file, scan_directory, get_file_info


class TestFileScanner(unittest.TestCase):
    """Test file scanning functionality."""
    
    def setUp(self):
        """Set up test directory with sample files."""
        self.test_dir = tempfile.mkdtemp()
        self.test_path = Path(self.test_dir)
        
        # Create test files
        (self.test_path / "movie1.mp4").touch()
        (self.test_path / "movie2.mkv").touch()
        (self.test_path / "document.txt").touch()
        (self.test_path / "subdir").mkdir()
        (self.test_path / "subdir" / "movie3.avi").touch()
        (self.test_path / "subdir" / "readme.md").touch()
    
    def tearDown(self):
        """Clean up test directory."""
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_is_media_file_valid_extensions(self):
        """Test media file detection with valid extensions."""
        valid_files = [
            "movie.mp4", "video.mkv", "film.avi", 
            "show.mpg", "clip.mpeg", "video.mov", "movie.wmv"
        ]
        
        for filename in valid_files:
            with self.subTest(filename=filename):
                self.assertTrue(is_media_file(filename))
    
    def test_is_media_file_invalid_extensions(self):
        """Test media file detection with invalid extensions."""
        invalid_files = [
            "document.txt", "image.jpg", "audio.mp3", 
            "archive.zip", "script.py", "data.json"
        ]
        
        for filename in invalid_files:
            with self.subTest(filename=filename):
                self.assertFalse(is_media_file(filename))
    
    def test_is_media_file_case_insensitive(self):
        """Test media file detection is case insensitive."""
        self.assertTrue(is_media_file("MOVIE.MP4"))
        self.assertTrue(is_media_file("Video.MkV"))
        self.assertTrue(is_media_file("film.AVI"))
    
    def test_scan_directory_valid_path(self):
        """Test scanning a valid directory."""
        media_files = scan_directory(self.test_dir)
        
        # Should find 3 media files
        self.assertEqual(len(media_files), 3)
        
        # Check that all returned files are media files
        for file_path in media_files:
            self.assertTrue(is_media_file(str(file_path)))
    
    def test_scan_directory_nonexistent_path(self):
        """Test scanning a non-existent directory."""
        with self.assertRaises(FileNotFoundError):
            scan_directory("/nonexistent/path")
    
    def test_scan_directory_file_not_directory(self):
        """Test scanning a file instead of directory."""
        test_file = self.test_path / "movie1.mp4"
        with self.assertRaises(NotADirectoryError):
            scan_directory(str(test_file))
    
    def test_get_file_info(self):
        """Test getting file information."""
        test_file = self.test_path / "movie1.mp4"
        file_info = get_file_info(str(test_file))
        
        self.assertEqual(file_info['file_name'], "movie1.mp4")
        self.assertEqual(file_info['file_size'], 0)  # Empty file
        self.assertIn('movie1.mp4', file_info['file_path'])
        self.assertIsInstance(file_info['last_modified'], float)
    
    def test_get_file_info_nonexistent_file(self):
        """Test getting info for non-existent file."""
        with self.assertRaises(FileNotFoundError):
            get_file_info("/nonexistent/file.mp4")
