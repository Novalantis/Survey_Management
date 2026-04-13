"""FastAPI dependencies – DB session, Redis, MinIO, auth, RBAC, pagination."""

from __future__ import annotations

import logging
from typing import Any, Callable, Generator
import uuid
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

def _get_escaped_db_url(url: str) -> str:
    from urllib.parse import quote_plus, urlparse, urlunparse
    try:
        if "postgresql" not in url:
            return url
        parsed = urlparse(url)
        if parsed.password:
            # Safe escape for password special chars like '#' or '$'
            password = quote_plus(parsed.password)
            username = parsed.username or ""
            netloc = f"{username}:{password}@{parsed.hostname}"
            if parsed.port:
                netloc += f":{parsed.port}"
            return urlunparse(parsed._replace(netloc=netloc))
    except Exception:
        pass
    return url

# Supabase requires SSL; local/Docker Postgres typically does not
_connect_args = {"sslmode": "require"} if "supabase.co" in settings.DATABASE_URL else {}

engine = create_engine(
    _get_escaped_db_url(settings.DATABASE_URL),
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,
    connect_args=_connect_args,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ── Redis singleton ──────────────────────────────────────────────────────────

_redis_client: redis_lib.Redis | None = None


def get_redis() -> Any:
    """Get Redis client instance."""
    from app.core.config import settings
    if settings.ENVIRONMENT == "testing":
        import fakeredis
        return fakeredis.FakeRedis()
        
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis_lib.from_url(
                settings.REDIS_URL, decode_responses=True
            )
        except Exception:
            if settings.ENVIRONMENT == "development":
                import fakeredis
                return fakeredis.FakeRedis()
            raise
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
    redis_client: Any = Depends(get_redis)
) -> User:
    payload = verify_access_token(token)
    jti = payload.get("jti")

    if jti and is_token_blacklisted(jti, redis_client):
        raise AuthenticationError("Token has been revoked")

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Invalid token payload")

    try:
        if isinstance(user_id, str):
            user_id = uuid.UUID(user_id)
        
        user = db.query(User).filter(User.id == user_id, User.is_deleted.is_(False)).first()
        if not user:
            raise AuthenticationError("User not found")
    except Exception as e:
        raise AuthenticationError(f"Database error during user lookup: {str(e)}")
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


def check_data_scope(current_user: User, region_id: UUID | None = None, agency_id: UUID | None = None, owner_id: UUID | None = None) -> None:
    """
    Enforce hierarchical data visibility rules.
    Raises PermissionDeniedError if the scope is violated.
    """
    role = current_user.role.role_name
    
    # 1. super_admin and admin_a can see everything
    if role in ("super_admin", "admin_a"):
        return

    # 2. supervisor and admin_b are restricted to their region (and child regions)
    if role in ("supervisor", "admin_b"):
        if region_id and str(region_id) != str(current_user.region_id):
            # In a full recursive implementation, we'd check if region_id is a child of current_user.region_id
            raise PermissionDeniedError(f"Access denied: You are restricted to region {current_user.region_id}")
        return

    # 3. surveyor is restricted to their own data
    if role == "surveyor":
        if owner_id and str(owner_id) != str(current_user.id):
            raise PermissionDeniedError("Access denied: You can only access your own data")
        return

    raise PermissionDeniedError("Access denied: Unrecognized role or insufficient permissions")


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
