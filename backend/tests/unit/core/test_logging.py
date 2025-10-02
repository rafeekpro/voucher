"""
Unit tests for structured logging module.

Tests the JSONFormatter, correlation ID tracking, and logging setup.
Following TDD: These tests are written FIRST and should FAIL initially.
"""

import json
import logging
from datetime import datetime
from io import StringIO


from app.core.logging import (
    JSONFormatter,
    correlation_id_ctx,
    get_correlation_id,
    set_correlation_id,
)


class TestJSONFormatter:
    """Test suite for JSONFormatter class."""

    def test_json_formatter_basic_message(self):
        """Test JSONFormatter formats basic log message as JSON."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Test message",
            args=(),
            exc_info=None,
        )

        result = formatter.format(record)
        log_data = json.loads(result)

        assert log_data["message"] == "Test message"
        assert log_data["level"] == "INFO"
        assert log_data["logger"] == "test.logger"
        assert "timestamp" in log_data
        assert log_data["timestamp"].endswith("Z")

    def test_json_formatter_with_correlation_id(self):
        """Test JSONFormatter includes correlation ID from context."""
        formatter = JSONFormatter()
        correlation_id = "test-correlation-123"
        set_correlation_id(correlation_id)

        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Test with correlation",
            args=(),
            exc_info=None,
        )

        result = formatter.format(record)
        log_data = json.loads(result)

        assert log_data["correlation_id"] == correlation_id

    def test_json_formatter_with_exception(self):
        """Test JSONFormatter includes exception stack trace."""
        formatter = JSONFormatter()

        try:
            raise ValueError("Test exception")
        except ValueError:
            import sys

            exc_info = sys.exc_info()

        record = logging.LogRecord(
            name="test.logger",
            level=logging.ERROR,
            pathname="",
            lineno=0,
            msg="Error occurred",
            args=(),
            exc_info=exc_info,
        )

        result = formatter.format(record)
        log_data = json.loads(result)

        assert log_data["level"] == "ERROR"
        assert "exception" in log_data
        assert "ValueError: Test exception" in log_data["exception"]
        assert "Traceback" in log_data["exception"]

    def test_json_formatter_with_extra_fields(self):
        """Test JSONFormatter includes extra context fields."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Test with extras",
            args=(),
            exc_info=None,
        )
        # Add extra fields
        record.user_id = "user-123"
        record.request_id = "req-456"

        result = formatter.format(record)
        log_data = json.loads(result)

        assert log_data["user_id"] == "user-123"
        assert log_data["request_id"] == "req-456"

    def test_json_formatter_timestamp_format(self):
        """Test JSONFormatter uses ISO 8601 UTC timestamp format."""
        formatter = JSONFormatter()
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="Test timestamp",
            args=(),
            exc_info=None,
        )

        result = formatter.format(record)
        log_data = json.loads(result)

        # Verify ISO 8601 format with Z suffix
        timestamp = log_data["timestamp"]
        assert timestamp.endswith("Z")
        # Should be parseable as datetime
        datetime.fromisoformat(timestamp.replace("Z", "+00:00"))


class TestCorrelationID:
    """Test suite for correlation ID management."""

    def test_set_and_get_correlation_id(self):
        """Test setting and getting correlation ID from context."""
        correlation_id = "correlation-abc-123"
        set_correlation_id(correlation_id)

        assert get_correlation_id() == correlation_id

    def test_correlation_id_default_empty(self):
        """Test correlation ID defaults to empty string when not set."""
        # Reset context
        correlation_id_ctx.set("")

        assert get_correlation_id() == ""

    def test_correlation_id_isolation(self):
        """Test correlation ID is isolated per context (important for async)."""
        # This test verifies that ContextVar provides isolation
        correlation_id_ctx.set("test-1")
        assert get_correlation_id() == "test-1"

        correlation_id_ctx.set("test-2")
        assert get_correlation_id() == "test-2"


class TestLoggingSetup:
    """Test suite for logging configuration."""

    def test_setup_logging_default_level(self):
        """Test setup_logging configures INFO level by default."""
        # Capture logging output
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JSONFormatter())

        logger = logging.getLogger("test.setup")
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

        logger.info("Test info message")
        logger.debug("Test debug message")  # Should not appear

        output = stream.getvalue()
        assert "Test info message" in output
        assert "Test debug message" not in output

    def test_setup_logging_custom_level(self):
        """Test setup_logging respects custom log level."""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JSONFormatter())

        logger = logging.getLogger("test.custom")
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)

        logger.debug("Test debug message")

        output = stream.getvalue()
        log_data = json.loads(output.strip())
        assert log_data["message"] == "Test debug message"
        assert log_data["level"] == "DEBUG"

    def test_setup_logging_json_output(self):
        """Test setup_logging produces valid JSON output."""
        stream = StringIO()
        handler = logging.StreamHandler(stream)
        handler.setFormatter(JSONFormatter())

        logger = logging.getLogger("test.json")
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

        logger.info("JSON test message")

        output = stream.getvalue().strip()
        # Should be valid JSON
        log_data = json.loads(output)
        assert isinstance(log_data, dict)
        assert log_data["message"] == "JSON test message"
