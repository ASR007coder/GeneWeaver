# src/logger.py
import logging
import os

def setup_logger(log_file="pipeline.log"):
    """
    Sets up a centralized logger that writes to both the console and a file.
    """
    logger = logging.getLogger("GeneWeaver")
    logger.setLevel(logging.DEBUG)

    # If handlers already exist, clear them (this fixes the test error)
    if logger.hasHandlers():
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)

    # Create handlers (Console and File)
    c_handler = logging.StreamHandler()
    f_handler = logging.FileHandler(log_file, mode='a') 

    # Create formatters
    format_str = '%(asctime)s - %(levelname)s - %(message)s'
    c_format = logging.Formatter(format_str)
    f_format = logging.Formatter(format_str)
    
    c_handler.setFormatter(c_format)
    f_handler.setFormatter(f_format)

    # Add handlers to the logger
    logger.addHandler(c_handler)
    logger.addHandler(f_handler)

    return logger

# Create a global logger instance
log = setup_logger()

if __name__ == "__main__":
    log.info("Logger initialized successfully.")