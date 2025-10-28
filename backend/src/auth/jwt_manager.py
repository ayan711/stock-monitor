"""
JWT Token management with refresh tokens
"""

import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from src.config.security import get_secret_key, security_settings


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=security_settings.access_token_expire_minutes
        )

    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(
        to_encode, get_secret_key(), algorithm=security_settings.algorithm
    )
    return encoded_jwt


def create_refresh_token(data: dict) -> str:
    """Create a JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        days=security_settings.refresh_token_expire_days
    )
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(
        to_encode, get_secret_key(), algorithm=security_settings.algorithm
    )
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Optional[Dict[str, Any]]:
    """Verify JWT token and return payload"""
    try:
        payload = jwt.decode(
            token, get_secret_key(), algorithms=[security_settings.algorithm]
        )

        # Check token type
        if payload.get("type") != token_type:
            return None

        return payload
    except jwt.PyJWTError:
        return None


def create_token_pair(user_email: str) -> Dict[str, str]:
    """Create both access and refresh tokens"""
    token_data = {"sub": user_email}

    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


def refresh_access_token(refresh_token: str) -> Optional[Dict[str, str]]:
    """Create new access token from refresh token"""
    payload = verify_token(refresh_token, "refresh")
    if not payload:
        return None

    user_email = payload.get("sub")
    if not user_email:
        return None

    # Create new access token
    token_data = {"sub": user_email}
    access_token = create_access_token(token_data)

    return {"access_token": access_token, "token_type": "bearer"}
