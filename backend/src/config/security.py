"""
Production configuration for JWT and security settings
"""

import os
import secrets
from typing import Optional
from pydantic_settings import BaseSettings


class SecuritySettings(BaseSettings):
    """Security configuration settings"""

    # JWT Settings
    secret_key: str = os.getenv("SECRET_KEY", secrets.token_urlsafe(32))
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Password Settings
    password_min_length: int = 8
    password_max_length: int = 72
    password_require_special_chars: bool = True

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window_minutes: int = 15

    # Security Headers
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8080"]

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global security settings instance
security_settings = SecuritySettings()


def get_secret_key() -> str:
    """Get the secret key for JWT signing"""
    if security_settings.secret_key == "your-secret-key-change-in-production":
        # Generate a new secret key if using default
        new_key = secrets.token_urlsafe(32)
        print(
            f"⚠️  WARNING: Generated new secret key. Add to .env: SECRET_KEY={new_key}"
        )
        return new_key
    return security_settings.secret_key


def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validate password strength"""
    if len(password) < security_settings.password_min_length:
        return (
            False,
            f"Password must be at least {security_settings.password_min_length} characters",
        )

    if len(password) > security_settings.password_max_length:
        return (
            False,
            f"Password must be no more than {security_settings.password_max_length} characters",
        )

    if security_settings.password_require_special_chars:
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(char in special_chars for char in password):
            return False, "Password must contain at least one special character"

    return True, "Password is valid"
