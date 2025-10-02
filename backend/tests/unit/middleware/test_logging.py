"""
Unit tests for logging middleware.

Tests request/response logging, correlation ID propagation,
and performance tracking.

Following TDD: These tests are written FIRST and should FAIL initially.
"""

import json
import logging
import uuid
from io import StringIO

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.logging import JSONFormatter, get_correlation_id
from app.middleware.logging import add_logging_middleware


@pytest.fixture
def app():
    """Create a test FastAPI application."""
    return FastAPI()


@pytest.fixture
def log_capture():
    """Fixture to capture log output."""
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JSONFormatter())

    logger = logging.getLogger("app.middleware.logging")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

    yield stream

    logger.removeHandler(handler)


class TestLoggingMiddleware:
    """Test suite for LoggingMiddleware class."""

    def test_middleware_logs_request_started(self, app, log_capture):
        """Test middleware logs when request starts."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        client = TestClient(app)
        client.get("/test")

        output = log_capture.getvalue()
        assert "request_started" in output

        # Parse first log line
        first_log = output.split("\n")[0]
        log_data = json.loads(first_log)

        assert log_data["message"] == "request_started"
        assert log_data["method"] == "GET"
        assert log_data["path"] == "/test"
        assert "correlation_id" in log_data

    def test_middleware_logs_request_completed(self, app, log_capture):
        """Test middleware logs when request completes."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        client = TestClient(app)
        client.get("/test")

        output = log_capture.getvalue()
        assert "request_completed" in output

        # Parse second log line
        logs = output.strip().split("\n")
        completed_log = json.loads(logs[-1])

        assert completed_log["message"] == "request_completed"
        assert completed_log["method"] == "GET"
        assert completed_log["path"] == "/test"
        assert completed_log["status_code"] == 200
        assert "duration_ms" in completed_log
        assert isinstance(completed_log["duration_ms"], (int, float))

    def test_middleware_uses_existing_correlation_id(self, app, log_capture):
        """Test middleware uses X-Correlation-ID header if provided."""
        add_logging_middleware(app)

        test_correlation_id = "test-correlation-abc-123"

        @app.get("/test")
        async def test_endpoint():
            # Verify correlation ID is set in context
            return {"correlation_id": get_correlation_id()}

        client = TestClient(app)
        response = client.get(
            "/test", headers={"X-Correlation-ID": test_correlation_id}
        )

        # Check response body
        assert response.json()["correlation_id"] == test_correlation_id

        # Check logs
        output = log_capture.getvalue()
        logs = output.strip().split("\n")

        for log_line in logs:
            log_data = json.loads(log_line)
            assert log_data["correlation_id"] == test_correlation_id

    def test_middleware_generates_correlation_id(self, app, log_capture):
        """Test middleware generates correlation ID if not provided."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            return {"correlation_id": get_correlation_id()}

        client = TestClient(app)
        response = client.get("/test")

        # Should generate a UUID
        correlation_id = response.json()["correlation_id"]
        assert correlation_id != ""
        # Should be a valid UUID format
        try:
            uuid.UUID(correlation_id)
        except ValueError:
            pytest.fail("Generated correlation ID is not a valid UUID")

    def test_middleware_adds_correlation_id_to_response(self, app, log_capture):
        """Test middleware adds X-Correlation-ID to response headers."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            return {"status": "ok"}

        client = TestClient(app)
        response = client.get("/test")

        assert "X-Correlation-ID" in response.headers
        assert response.headers["X-Correlation-ID"] != ""

    def test_middleware_tracks_request_duration(self, app, log_capture):
        """Test middleware tracks and logs request duration."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            import asyncio

            await asyncio.sleep(0.01)  # 10ms delay
            return {"status": "ok"}

        client = TestClient(app)
        client.get("/test")

        output = log_capture.getvalue()
        logs = output.strip().split("\n")
        completed_log = json.loads(logs[-1])

        assert "duration_ms" in completed_log
        # Should be at least 10ms
        assert completed_log["duration_ms"] >= 10

    def test_middleware_logs_error_status_codes(self, app, log_capture):
        """Test middleware logs error status codes correctly."""
        add_logging_middleware(app)

        @app.get("/error")
        async def error_endpoint():
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Not found")

        client = TestClient(app)
        client.get("/error")

        output = log_capture.getvalue()
        logs = output.strip().split("\n")
        completed_log = json.loads(logs[-1])

        assert completed_log["status_code"] == 404

    def test_middleware_handles_exceptions(self, app, log_capture):
        """Test middleware handles unexpected exceptions gracefully."""
        add_logging_middleware(app)

        @app.get("/exception")
        async def exception_endpoint():
            raise ValueError("Unexpected error")

        client = TestClient(app)
        # Should not crash the application
        try:
            client.get("/exception")
        except Exception:
            # Exception is expected
            pass

        # Middleware should still log the request
        output = log_capture.getvalue()
        assert "request_started" in output


class TestLoggingMiddlewareIntegration:
    """Integration tests for logging middleware."""

    def test_multiple_requests_have_different_correlation_ids(self, app, log_capture):
        """Test that each request gets a unique correlation ID."""
        add_logging_middleware(app)

        @app.get("/test")
        async def test_endpoint():
            return {"correlation_id": get_correlation_id()}

        client = TestClient(app)
        response1 = client.get("/test")
        response2 = client.get("/test")

        correlation_id_1 = response1.json()["correlation_id"]
        correlation_id_2 = response2.json()["correlation_id"]

        assert correlation_id_1 != correlation_id_2

    def test_correlation_id_propagated_through_async_calls(self, app, log_capture):
        """Test correlation ID is maintained across async operations."""
        add_logging_middleware(app)

        @app.get("/async-test")
        async def async_endpoint():
            import asyncio

            correlation_before = get_correlation_id()
            await asyncio.sleep(0.001)
            correlation_after = get_correlation_id()

            return {
                "before": correlation_before,
                "after": correlation_after,
                "same": correlation_before == correlation_after,
            }

        client = TestClient(app)
        response = client.get("/async-test")

        assert response.json()["same"] is True
