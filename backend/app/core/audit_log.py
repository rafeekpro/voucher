"""
Audit logging module for tracking critical business events.

Provides structured audit logging for:
- User actions (login, logout, registration)
- Data changes (create, update, delete)
- Security events (access denied, suspicious activity)

All audit logs are immutable and include timestamps, correlation IDs,
and metadata for compliance and debugging.
"""

import logging
from enum import Enum
from typing import Any, Dict, Optional

from app.core.logging import get_correlation_id

# Dedicated audit logger
audit_logger = logging.getLogger("app.audit")


class AuditEventType(Enum):
    """
    Enumeration of audit event types.

    Categorized by:
    - USER: User authentication and account events
    - DATA: CRUD operations on business entities
    - SECURITY: Security-related events
    """

    # User events
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_REGISTER = "user_register"

    # Data events
    DATA_CREATE = "data_create"
    DATA_UPDATE = "data_update"
    DATA_DELETE = "data_delete"

    # Security events
    SECURITY_ACCESS_DENIED = "security_access_denied"
    SECURITY_SUSPICIOUS_ACTIVITY = "security_suspicious_activity"


class AuditLogger:
    """
    Audit logger for recording critical business events.

    All audit events are logged at INFO level or higher and include:
    - Timestamp (UTC)
    - Event type
    - User ID
    - Description
    - Correlation ID
    - Optional metadata
    """

    def __init__(self):
        """Initialize audit logger."""
        self.logger = audit_logger

    def log_event(
        self,
        event_type: AuditEventType,
        user_id: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
    ) -> None:
        """
        Log an audit event.

        Args:
            event_type: Type of audit event
            user_id: ID of the user performing the action
            description: Human-readable description of the event
            metadata: Additional context data (optional)
            ip_address: IP address of the user (optional)
        """
        # Determine log level based on event type
        if event_type.value.startswith("security_"):
            log_level = logging.WARNING
        else:
            log_level = logging.INFO

        # Build extra fields
        extra_fields = {
            "event_type": event_type.value,
            "user_id": user_id,
            "description": description,
            "correlation_id": get_correlation_id(),
        }

        if metadata:
            extra_fields["metadata"] = metadata

        if ip_address:
            extra_fields["ip_address"] = ip_address

        # Log the event
        self.logger.log(log_level, description, extra=extra_fields)


def log_audit_event(
    event_type: AuditEventType,
    description: str,
    user_id: str,
    metadata: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    """
    Helper function to log an audit event.

    Args:
        event_type: Type of audit event
        description: Human-readable description
        user_id: ID of the user performing the action
        metadata: Additional context data (optional)
        ip_address: IP address of the user (optional)
    """
    logger = AuditLogger()
    logger.log_event(
        event_type=event_type,
        user_id=user_id,
        description=description,
        metadata=metadata,
        ip_address=ip_address,
    )


def log_user_action(
    action: str,
    user_id: str,
    details: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    """
    Log a user action (login, logout, register).

    Args:
        action: Action type ("login", "logout", "register")
        user_id: ID of the user
        details: Additional details about the action
        ip_address: IP address of the user (optional)
    """
    # Map action to event type
    action_map = {
        "login": AuditEventType.USER_LOGIN,
        "logout": AuditEventType.USER_LOGOUT,
        "register": AuditEventType.USER_REGISTER,
    }

    event_type = action_map.get(action)
    if not event_type:
        raise ValueError(f"Unknown user action: {action}")

    description = f"User {action} event"

    log_audit_event(
        event_type=event_type,
        description=description,
        user_id=user_id,
        metadata=details,
        ip_address=ip_address,
    )


def log_data_change(
    operation: str,
    entity_type: str,
    entity_id: str,
    user_id: str,
    changes: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    """
    Log a data change operation (create, update, delete).

    Args:
        operation: Operation type ("create", "update", "delete")
        entity_type: Type of entity being modified
        entity_id: ID of the entity
        user_id: ID of the user making the change
        changes: Dictionary of changes made (optional)
        ip_address: IP address of the user (optional)
    """
    # Map operation to event type
    operation_map = {
        "create": AuditEventType.DATA_CREATE,
        "update": AuditEventType.DATA_UPDATE,
        "delete": AuditEventType.DATA_DELETE,
    }

    event_type = operation_map.get(operation)
    if not event_type:
        raise ValueError(f"Unknown data operation: {operation}")

    description = f"{operation.capitalize()} {entity_type} {entity_id}"

    metadata = {"entity_type": entity_type, "entity_id": entity_id}
    if changes:
        metadata["changes"] = changes

    log_audit_event(
        event_type=event_type,
        description=description,
        user_id=user_id,
        metadata=metadata,
        ip_address=ip_address,
    )


def log_security_event(
    event_type: str,
    user_id: str,
    description: str,
    ip_address: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Log a security event (access denied, suspicious activity).

    Args:
        event_type: Type of security event ("access_denied", "suspicious_activity")
        user_id: ID of the user involved
        description: Description of the security event
        ip_address: IP address of the user (optional)
        details: Additional security details (optional)
    """
    # Map event type to audit event type
    event_map = {
        "access_denied": AuditEventType.SECURITY_ACCESS_DENIED,
        "suspicious_activity": AuditEventType.SECURITY_SUSPICIOUS_ACTIVITY,
    }

    audit_event_type = event_map.get(event_type)
    if not audit_event_type:
        raise ValueError(f"Unknown security event type: {event_type}")

    log_audit_event(
        event_type=audit_event_type,
        description=description,
        user_id=user_id,
        metadata=details,
        ip_address=ip_address,
    )
