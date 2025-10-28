"""
Audit logging for authentication and security events
"""

import logging
import json
from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import Request
from src.models.user import User


# Configure audit logger
audit_logger = logging.getLogger("audit")
audit_logger.setLevel(logging.INFO)

# Create file handler for audit logs
audit_handler = logging.FileHandler("audit.log")
audit_handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
audit_handler.setFormatter(formatter)

# Add handler to logger
audit_logger.addHandler(audit_handler)


class AuditLogger:
    """Audit logging utility"""

    @staticmethod
    def log_auth_event(
        event_type: str,
        user_email: Optional[str] = None,
        user_id: Optional[int] = None,
        success: bool = True,
        request: Optional[Request] = None,
        additional_data: Optional[Dict[str, Any]] = None,
    ):
        """Log authentication events"""
        log_data = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "user_email": user_email,
            "user_id": user_id,
            "success": success,
            "additional_data": additional_data or {},
        }

        if request:
            log_data.update(
                {
                    "client_ip": get_client_ip(request),
                    "user_agent": request.headers.get("User-Agent"),
                    "endpoint": str(request.url),
                    "method": request.method,
                }
            )

        audit_logger.info(json.dumps(log_data))

    @staticmethod
    def log_login_attempt(
        email: str, success: bool, request: Request, user_id: Optional[int] = None
    ):
        """Log login attempts"""
        AuditLogger.log_auth_event(
            event_type="login_attempt",
            user_email=email,
            user_id=user_id,
            success=success,
            request=request,
        )

    @staticmethod
    def log_token_refresh(
        user_email: str, user_id: int, success: bool, request: Request
    ):
        """Log token refresh attempts"""
        AuditLogger.log_auth_event(
            event_type="token_refresh",
            user_email=user_email,
            user_id=user_id,
            success=success,
            request=request,
        )

    @staticmethod
    def log_user_registration(
        email: str,
        username: str,
        success: bool,
        request: Request,
        user_id: Optional[int] = None,
    ):
        """Log user registration attempts"""
        AuditLogger.log_auth_event(
            event_type="user_registration",
            user_email=email,
            user_id=user_id,
            success=success,
            request=request,
            additional_data={"username": username},
        )

    @staticmethod
    def log_protected_access(
        user_email: str, user_id: int, endpoint: str, success: bool, request: Request
    ):
        """Log access to protected endpoints"""
        AuditLogger.log_auth_event(
            event_type="protected_access",
            user_email=user_email,
            user_id=user_id,
            success=success,
            request=request,
            additional_data={"endpoint": endpoint},
        )


def get_client_ip(request: Request) -> str:
    """Extract client IP from request"""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    return request.client.host if request.client else "unknown"
