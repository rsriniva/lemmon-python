"""
Configuration settings for Lemmon CLI tool.

Contains media file extensions and other configurable settings.
"""

# Supported media file extensions
MEDIA_EXTENSIONS = {
    '.mkv',
    '.mp4', 
    '.avi',
    '.mpg',
    '.mpeg',
    '.mov',
    '.wmv'
}

# Default settings
DEFAULT_MAX_WORKERS = None  # Will use all available CPU cores
DEFAULT_LOG_LEVEL = 'INFO'
