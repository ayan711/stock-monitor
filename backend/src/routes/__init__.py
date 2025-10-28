"""
API routes package
"""

from .stocks import router as stocks_router
from .users import router as users_router
from .auth import router as auth_router

__all__ = ["stocks_router", "users_router", "auth_router"]
