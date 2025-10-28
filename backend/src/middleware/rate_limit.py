"""
Rate limiting middleware and dependencies
"""

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
import time
from collections import defaultdict, deque
from typing import Dict, Deque
import asyncio


class RateLimiter:
    """Simple in-memory rate limiter"""

    def __init__(self, requests: int = 100, window_minutes: int = 15):
        self.requests = requests
        self.window_seconds = window_minutes * 60
        self.clients: Dict[str, Deque[float]] = defaultdict(lambda: deque())

    def is_allowed(self, client_ip: str) -> bool:
        """Check if request is allowed for client"""
        now = time.time()
        client_requests = self.clients[client_ip]

        # Remove old requests outside the window
        while client_requests and client_requests[0] <= now - self.window_seconds:
            client_requests.popleft()

        # Check if under limit
        if len(client_requests) >= self.requests:
            return False

        # Add current request
        client_requests.append(now)
        return True

    def get_reset_time(self, client_ip: str) -> float:
        """Get time when rate limit resets"""
        client_requests = self.clients[client_ip]
        if not client_requests:
            return time.time()
        return client_requests[0] + self.window_seconds


# Global rate limiter instance
rate_limiter = RateLimiter()


def get_client_ip(request: Request) -> str:
    """Extract client IP from request"""
    # Check for forwarded headers first (for reverse proxies)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    # Fallback to direct connection
    return request.client.host if request.client else "unknown"


async def check_rate_limit(request: Request):
    """Check rate limit for request"""
    client_ip = get_client_ip(request)

    if not rate_limiter.is_allowed(client_ip):
        reset_time = rate_limiter.get_reset_time(client_ip)
        reset_timestamp = int(reset_time)

        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "Rate limit exceeded",
                "retry_after": reset_timestamp,
                "limit": rate_limiter.requests,
                "window_minutes": rate_limiter.window_seconds // 60,
            },
        )


def rate_limit_dependency(request: Request):
    """Dependency for rate limiting"""
    return check_rate_limit(request)
