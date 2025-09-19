"""
Logging functionality for Lemmon CLI tool.

Handles timestamped logging to files in /tmp directory.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(log_name="lemmon"):
    """Set up a logger with timestamped file output."""
    # Create timestamped log filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"{log_name}_{timestamp}.log"
    log_path = Path("/tmp") / log_filename
    
    # Create logger
    logger = logging.getLogger(log_name)
    logger.setLevel(logging.INFO)
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Create file handler
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(file_handler)
    
    return logger, str(log_path)


def log_indexing_start(logger, directory_path, file_count):
    """Log the start of indexing operation."""
    logger.info(f"Starting indexing of {file_count} files in: {directory_path}")


def log_indexing_progress(logger, indexed_count, total_count):
    """Log indexing progress."""
    percentage = (indexed_count / total_count * 100) if total_count > 0 else 0
    logger.info(f"Indexed {indexed_count}/{total_count} files ({percentage:.1f}%)")


def log_indexing_complete(logger, indexed_count, errors, elapsed_time):
    """Log completion of indexing operation."""
    logger.info(f"Indexing completed: {indexed_count} files indexed in {elapsed_time:.2f} seconds")
    
    if errors:
        logger.warning(f"Encountered {len(errors)} errors during indexing:")
        for error in errors:
            logger.warning(f"  {error}")


def log_error(logger, message, exception=None):
    """Log an error message."""
    if exception:
        logger.error(f"{message}: {exception}")
    else:
        logger.error(message)
