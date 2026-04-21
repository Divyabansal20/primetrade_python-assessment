import logging
import os
from datetime import datetime
from rich.logging import RichHandler

def setup_logger(name: str, log_file_prefix="trading_bot"):
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    # Need a single log file per run or one continuous? Let's just append to a general log.
    log_filename = f"{log_dir}/{log_file_prefix}.log"
    file_handler = logging.FileHandler(log_filename)
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(logging.DEBUG)

    # Console handler using Rich for beautiful console output
    console_handler = RichHandler(rich_tracebacks=True, show_time=True)
    console_handler.setLevel(logging.INFO)

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Avoid duplicate handlers if setup_logger is called multiple times
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    # Configure root logger to avoid missing logs from other libs, or just quiet them down
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("requests").setLevel(logging.WARNING)
    
    return logger
