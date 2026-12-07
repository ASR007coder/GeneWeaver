# tests/test_logger.py
import os
import logging
from src.logger import setup_logger

def test_logger_creates_file(tmp_path):
    test_log_file = tmp_path / "test_pipeline.log"
    
    # Setup the logger with a temporary file path
    test_logger = setup_logger(log_file=str(test_log_file))
    
    # Write a log message
    test_logger.info("Test log message.")
    
    # IMPORTANT: Flush and close the handler so the file is written to disk
    for handler in test_logger.handlers:
        handler.flush()
        handler.close()
    
    # Check if the file was created and has content
    assert os.path.exists(test_log_file)
    
    with open(test_log_file, "r") as f:
        content = f.read()
        assert "Test log message." in content