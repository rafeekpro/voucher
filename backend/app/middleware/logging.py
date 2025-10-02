"""
Request/response logging middleware for FastAPI.

Provides automatic logging of HTTP requests and responses with:
- Correlation ID tracking
- Request duration measurement
- Structured JSON logging
- Error handling
"""

import logging
import time
import uuid
from typing import Callable

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import set_correlation_id

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging HTTP requests and responses.

    Features:
    - Generates or uses existing correlation IDs
    - Logs request start and completion
    - Tracks request duration
    - Adds correlation ID to response headers
    - Handles exceptions gracefully
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process HTTP request and response with logging.

        Args:
            request: The incoming HTTP request
            call_next: The next middleware or route handler

        Returns:
            HTTP response with correlation ID header
        """
        # Get or generate correlation ID
        correlation_id = request.headers.get("X-Correlation-ID")
        if not correlation_id:
            correlation_id = str(uuid.uuid4())

        # Set correlation ID in context for all subsequent logging
        set_correlation_id(correlation_id)

        # Record start time
        start_time = time.time()

        # Log request started
        logger.info(
            "request_started",
            extra={
                "method": request.method,
                "path": request.url.path,
                "correlation_id": correlation_id,
            },
        )

        # Process request
        try:
            response = await call_next(request)
        except Exception as exc:
            # Log exception but re-raise for FastAPI's exception handlers
            duration = time.time() - start_time
            logger.error(
                "request_failed",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": round(duration * 1000, 2),
                    "correlation_id": correlation_id,
                    "error": str(exc),
                },
                exc_info=True,
            )
            raise

        # Calculate duration
        duration = time.time() - start_time

        # Log request completed
        logger.info(
            "request_completed",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2),
                "correlation_id": correlation_id,
            },
        )

        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id

        return response


def add_logging_middleware(app: FastAPI) -> None:
    """
    Add logging middleware to FastAPI application.

    Args:
        app: FastAPI application instance
    """
    app.add_middleware(LoggingMiddleware)
