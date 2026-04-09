"""FastAPI dependencies – DB session, Redis, MinIO, auth, RBAC, pagination."""

from __future__ import annotations

import logging
from typing import Any, Callable, Generator
from uuid import UUID

import redis as redis_lib
from fastapi import Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import is_token_blacklisted, verify_access_token
from app.models.user import User
from app.schemas.common import PaginationParams

logger = logging.getLogger(__name__)

# ── Database engine & session factory ────────────────────────────────────────

engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ── Redis singleton ──────────────────────────────────────────────────────────

_redis_client: redis_lib.Redis | None = None


def get_redis() -> redis_lib.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis_lib.from_url(
            settings.REDIS_URL, decode_responses=True
        )
    return _redis_client


# ── Database session dependency ──────────────────────────────────────────────


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── OAuth2 scheme ────────────────────────────────────────────────────────────

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


# ── Current user dependency ──────────────────────────────────────────────────


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = verify_access_token(token)
    jti = payload.get("jti")
    redis_client = get_redis()

    if jti and is_token_blacklisted(jti, redis_client):
        raise AuthenticationError("Token has been revoked")

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Invalid token payload")

    user = db.query(User).filter(User.id == user_id, User.is_deleted.is_(False)).first()
    if not user:
        raise AuthenticationError("User not found")
    if user.status != "active":
        raise AuthenticationError("User account is inactive")
    return user


# ── Role-based access control ────────────────────────────────────────────────


def require_role(*allowed_roles: str) -> Callable:
    """Factory that returns a FastAPI dependency enforcing role membership."""

    def _role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role.role_name not in allowed_roles:
            raise PermissionDeniedError(
                f"Role '{current_user.role.role_name}' is not permitted for this action"
            )
        return current_user

    return _role_checker


def require_owner_or_role(owner_field: str, *fallback_roles: str) -> Callable:
    """Check resource ownership OR fallback to role check."""

    def _checker(current_user: User = Depends(get_current_user)) -> User:
        # Ownership is checked in the service layer using owner_field
        # This dependency just ensures the user is authenticated and passes role info
        current_user._owner_field = owner_field  # type: ignore[attr-defined]
        current_user._fallback_roles = fallback_roles  # type: ignore[attr-defined]
        return current_user

    return _checker


# ── Pagination dependency ────────────────────────────────────────────────────


def get_pagination(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
) -> PaginationParams:
    return PaginationParams(
        page=page,
        page_size=page_size,
        offset=(page - 1) * page_size,
    )


# ── MinIO dependency ────────────────────────────────────────────────────────


def get_minio():
    from app.utils.minio_client import minio_client
    return minio_client
