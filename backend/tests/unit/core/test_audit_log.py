"""
Unit tests for audit logging module.

Tests audit event logging for security, compliance, and debugging.
Audit logs track critical business events like user actions, data changes,
and security events.

Following TDD: These tests are written FIRST and should FAIL initially.
"""

import json
import logging
from datetime import datetime
from io import StringIO

import pytest

from app.core.audit_log import (
    AuditEventType,
    AuditLogger,
    log_audit_event,
    log_user_action,
    log_data_change,
    log_security_event,
)
from app.core.logging import JSONFormatter, set_correlation_id


@pytest.fixture
def log_capture():
    """Fixture to capture audit log output."""
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JSONFormatter())

    logger = logging.getLogger("app.audit")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

    yield stream

    logger.removeHandler(handler)


class TestAuditEventType:
    """Test suite for AuditEventType enum."""

    def test_audit_event_types_defined(self):
        """Test that all required audit event types are defined."""
        assert hasattr(AuditEventType, "USER_LOGIN")
        assert hasattr(AuditEventType, "USER_LOGOUT")
        assert hasattr(AuditEventType, "USER_REGISTER")
        assert hasattr(AuditEventType, "DATA_CREATE")
        assert hasattr(AuditEventType, "DATA_UPDATE")
        assert hasattr(AuditEventType, "DATA_DELETE")
        assert hasattr(AuditEventType, "SECURITY_ACCESS_DENIED")
        assert hasattr(AuditEventType, "SECURITY_SUSPICIOUS_ACTIVITY")

    def test_audit_event_type_values(self):
        """Test audit event type string values."""
        assert AuditEventType.USER_LOGIN.value == "user_login"
        assert AuditEventType.DATA_CREATE.value == "data_create"
        assert AuditEventType.SECURITY_ACCESS_DENIED.value == "security_access_denied"


class TestAuditLogger:
    """Test suite for AuditLogger class."""

    def test_audit_logger_basic_event(self, log_capture):
        """Test AuditLogger logs basic audit event."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.USER_LOGIN,
            user_id="user-123",
            description="User logged in successfully",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "user_login"
        assert log_data["user_id"] == "user-123"
        assert log_data["description"] == "User logged in successfully"
        assert log_data["level"] == "INFO"

    def test_audit_logger_with_metadata(self, log_capture):
        """Test AuditLogger includes additional metadata."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.DATA_UPDATE,
            user_id="user-456",
            description="Updated product details",
            metadata={
                "product_id": "prod-789",
                "fields_changed": ["name", "price"],
                "old_price": 99.99,
                "new_price": 79.99,
            },
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "data_update"
        assert log_data["metadata"]["product_id"] == "prod-789"
        assert "name" in log_data["metadata"]["fields_changed"]
        assert log_data["metadata"]["old_price"] == 99.99

    def test_audit_logger_with_correlation_id(self, log_capture):
        """Test AuditLogger includes correlation ID from context."""
        correlation_id = "audit-correlation-123"
        set_correlation_id(correlation_id)

        audit_logger = AuditLogger()
        audit_logger.log_event(
            event_type=AuditEventType.USER_LOGOUT,
            user_id="user-999",
            description="User logged out",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["correlation_id"] == correlation_id

    def test_audit_logger_with_ip_address(self, log_capture):
        """Test AuditLogger captures IP address."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.SECURITY_ACCESS_DENIED,
            user_id="user-attack",
            description="Access denied to admin panel",
            ip_address="192.168.1.100",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["ip_address"] == "192.168.1.100"

    def test_audit_logger_security_event_level(self, log_capture):
        """Test security events are logged at WARNING level."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.SECURITY_SUSPICIOUS_ACTIVITY,
            user_id="user-suspicious",
            description="Multiple failed login attempts",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        # Security events should be logged at WARNING or higher
        assert log_data["level"] in ["WARNING", "ERROR", "CRITICAL"]


class TestAuditHelperFunctions:
    """Test suite for audit logging helper functions."""

    def test_log_user_action(self, log_capture):
        """Test log_user_action helper function."""
        log_user_action(
            action="login",
            user_id="user-777",
            details={"method": "oauth", "provider": "google"},
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "user_login"
        assert log_data["user_id"] == "user-777"
        assert log_data["metadata"]["method"] == "oauth"

    def test_log_data_change(self, log_capture):
        """Test log_data_change helper function."""
        log_data_change(
            operation="update",
            entity_type="order",
            entity_id="order-123",
            user_id="user-888",
            changes={"status": {"from": "pending", "to": "confirmed"}},
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "data_update"
        assert log_data["metadata"]["entity_type"] == "order"
        assert log_data["metadata"]["entity_id"] == "order-123"
        assert log_data["metadata"]["changes"]["status"]["from"] == "pending"

    def test_log_security_event(self, log_capture):
        """Test log_security_event helper function."""
        log_security_event(
            event_type="access_denied",
            user_id="user-suspect",
            description="Attempted to access unauthorized resource",
            ip_address="10.0.0.5",
            details={"resource": "/admin/users", "required_role": "admin"},
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "security_access_denied"
        assert log_data["ip_address"] == "10.0.0.5"
        assert log_data["metadata"]["resource"] == "/admin/users"

    def test_log_audit_event_generic(self, log_capture):
        """Test generic log_audit_event function."""
        log_audit_event(
            event_type=AuditEventType.DATA_CREATE,
            description="Created new voucher",
            user_id="user-creator",
            metadata={"voucher_code": "SAVE20", "discount": 20},
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        assert log_data["event_type"] == "data_create"
        assert log_data["metadata"]["voucher_code"] == "SAVE20"


class TestAuditLogCompliance:
    """Test suite for audit log compliance requirements."""

    def test_audit_log_immutable_fields(self, log_capture):
        """Test audit logs contain required immutable fields."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.DATA_DELETE,
            user_id="user-delete",
            description="Deleted expired vouchers",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        # Required fields for compliance
        required_fields = [
            "timestamp",
            "event_type",
            "user_id",
            "description",
            "correlation_id",
        ]

        for field in required_fields:
            assert field in log_data, f"Missing required field: {field}"

    def test_audit_log_timestamp_utc(self, log_capture):
        """Test audit logs use UTC timestamps."""
        audit_logger = AuditLogger()

        audit_logger.log_event(
            event_type=AuditEventType.USER_REGISTER,
            user_id="user-new",
            description="New user registered",
        )

        output = log_capture.getvalue()
        log_data = json.loads(output.strip())

        # Timestamp should end with Z (UTC)
        assert log_data["timestamp"].endswith("Z")

        # Should be parseable as datetime
        datetime.fromisoformat(log_data["timestamp"].replace("Z", "+00:00"))
