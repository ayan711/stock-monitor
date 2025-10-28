"""
User API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from src.config.database import get_db
from src.config.security import security_settings, validate_password_strength
from src.models.user import User
from src.schemas.user import (
    UserCreate,
    UserResponse,
    UserUpdate,
    UserLogin,
    Token,
    TokenRefresh,
    TokenPair,
)
from src.auth.jwt_manager import create_token_pair, refresh_access_token, verify_token
from src.middleware.audit_log import AuditLogger
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
import os

router = APIRouter(prefix="/api/users", tags=["users"])

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/users/login")

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings (now using security config)
ACCESS_TOKEN_EXPIRE_MINUTES = security_settings.access_token_expire_minutes


# Authentication dependency
async def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # Decode the JWT token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    return user


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password"""
    # Truncate password to 72 bytes max for bcrypt compatibility
    if len(password.encode("utf-8")) > 72:
        password = password[:72]
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


@router.post("/register", response_model=UserResponse)
async def register_user(
    user: UserCreate, request: Request, db: Session = Depends(get_db)
):
    """Register a new user"""
    try:
        # Validate password strength
        is_valid, message = validate_password_strength(user.password)
        if not is_valid:
            AuditLogger.log_user_registration(
                email=user.email, username=user.username, success=False, request=request
            )
            raise HTTPException(status_code=400, detail=message)

        # Check if user already exists
        existing_user = (
            db.query(User)
            .filter((User.email == user.email) | (User.username == user.username))
            .first()
        )
        if existing_user:
            AuditLogger.log_user_registration(
                email=user.email, username=user.username, success=False, request=request
            )
            raise HTTPException(
                status_code=400,
                detail="User with this email or username already exists",
            )

        # Create new user
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            username=user.username,
            password_hash=hashed_password,
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        # Log successful registration
        AuditLogger.log_user_registration(
            email=user.email,
            username=user.username,
            success=True,
            request=request,
            user_id=db_user.id,
        )

        return UserResponse.from_orm(db_user)
    except HTTPException:
        raise
    except Exception as e:
        AuditLogger.log_user_registration(
            email=user.email, username=user.username, success=False, request=request
        )
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/login", response_model=TokenPair)
async def login_user(
    user_credentials: UserLogin, request: Request, db: Session = Depends(get_db)
):
    """Login user and return access and refresh tokens"""
    # Find user by email
    user = db.query(User).filter(User.email == user_credentials.email).first()

    if not user or not verify_password(user_credentials.password, user.password_hash):
        AuditLogger.log_login_attempt(
            email=user_credentials.email, success=False, request=request
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        AuditLogger.log_login_attempt(
            email=user_credentials.email,
            success=False,
            request=request,
            user_id=user.id,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
        )

    # Log successful login
    AuditLogger.log_login_attempt(
        email=user_credentials.email, success=True, request=request, user_id=user.id
    )

    # Create token pair
    return create_token_pair(user.email)


@router.post("/refresh", response_model=Token)
async def refresh_token(token_data: TokenRefresh):
    """Refresh access token using refresh token"""
    result = refresh_access_token(token_data.refresh_token)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )
    return result


@router.get("/me", response_model=UserResponse)
async def get_current_user(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse.from_orm(current_user)


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update current user information"""
    # Check if email or username is being changed and if it's available
    if user_update.email and user_update.email != current_user.email:
        existing_user = db.query(User).filter(User.email == user_update.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already in use")

    if user_update.username and user_update.username != current_user.username:
        existing_user = (
            db.query(User).filter(User.username == user_update.username).first()
        )
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already in use")

    # Update fields
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return UserResponse.from_orm(current_user)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse.from_orm(user)


# Authentication dependency
async def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Use the new JWT manager
    payload = verify_token(token, "access")
    if not payload:
        raise credentials_exception

    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    return user
