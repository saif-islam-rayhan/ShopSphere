import logging
import logging.handlers
import json
from datetime import datetime
from pathlib import Path

# Create logs directory
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# Define log format
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Create logger
logger = logging.getLogger("shopsphere")
logger.setLevel(logging.DEBUG)

# File handler - Rotating logs
file_handler = logging.handlers.RotatingFileHandler(
    filename="logs/shopsphere.log",
    maxBytes=10485760,  # 10MB
    backupCount=5,
)
file_handler.setLevel(logging.DEBUG)
file_formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)
file_handler.setFormatter(file_formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt=DATE_FORMAT,
)
console_handler.setFormatter(console_formatter)

# Add handlers
logger.addHandler(file_handler)
logger.addHandler(console_handler)


class StructuredLogger:
    """
    Structured logging for production monitoring.
    Compatible with ELK Stack, Splunk, DataDog
    """

    def __init__(self, name: str):
        self.logger = logging.getLogger(name)

    def log_event(
        self,
        level: str,
        message: str,
        **kwargs,
    ):
        """Log structured event"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "message": message,
            "level": level,
            **kwargs,
        }
        
        if level == "error":
            self.logger.error(json.dumps(log_entry))
        elif level == "warning":
            self.logger.warning(json.dumps(log_entry))
        elif level == "info":
            self.logger.info(json.dumps(log_entry))
        else:
            self.logger.debug(json.dumps(log_entry))

    def info(self, message: str, **kwargs):
        """Log info event"""
        self.log_event("info", message, **kwargs)

    def error(self, message: str, **kwargs):
        """Log error event"""
        self.log_event("error", message, **kwargs)

    def warning(self, message: str, **kwargs):
        """Log warning event"""
        self.log_event("warning", message, **kwargs)

    def debug(self, message: str, **kwargs):
        """Log debug event"""
        self.log_event("debug", message, **kwargs)


# Get logger instance
def get_logger(name: str) -> StructuredLogger:
    """Get structured logger instance"""
    return StructuredLogger(name)
