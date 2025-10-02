"""
Structured logging module for the application.

Provides JSON-formatted logging with correlation IDs, timestamps,
and support for additional context fields. Designed for production
monitoring and debugging.
"""

import json
import logging
import os
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any, Dict

# Correlation ID context for tracking requests across async operations
correlation_id_ctx: ContextVar[str] = ContextVar("correlation_id", default="")


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs log records as JSON.

    Features:
    - ISO 8601 UTC timestamps
    - Correlation ID from context
    - Exception stack traces
    - Extra context fields
    - Structured format for log aggregation
    """

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON string.

        Args:
            record: The log record to format

        Returns:
            JSON string representation of the log record
        """
        # Build base log data structure
        log_data: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "correlation_id": correlation_id_ctx.get(""),
        }

        # Add exception information if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add extra fields from the record
        # Skip internal logging fields that are not relevant
        skip_fields = {
            "name",
            "msg",
            "args",
            "created",
            "filename",
            "funcName",
            "levelname",
            "levelno",
            "lineno",
            "module",
            "msecs",
            "pathname",
            "process",
            "processName",
            "relativeCreated",
            "thread",
            "threadName",
            "exc_info",
            "exc_text",
            "stack_info",
        }

        for key, value in record.__dict__.items():
            if key not in skip_fields:
                log_data[key] = value

        return json.dumps(log_data)


def get_correlation_id() -> str:
    """
    Get the current correlation ID from context.

    Returns:
        Current correlation ID or empty string if not set
    """
    return correlation_id_ctx.get("")


def set_correlation_id(correlation_id: str) -> None:
    """
    Set the correlation ID in the current context.

    Args:
        correlation_id: The correlation ID to set
    """
    correlation_id_ctx.set(correlation_id)


def setup_logging(level: str = "INFO") -> None:
    """
    Configure application logging with JSON formatter.

    Args:
        level: Log level as string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
               Defaults to INFO, can be overridden by LOG_LEVEL env var
    """
    # Allow environment variable to override
    log_level = os.getenv("LOG_LEVEL", level).upper()

    # Create handler with JSON formatter
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Set level for third-party libraries to reduce noise
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the specified module.

    Args:
        name: Name of the logger (typically __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)
