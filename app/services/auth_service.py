"""Authentication service – login, refresh, logout, password reset."""

from __future__ import annotations

import hmac
import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationError, BusinessRuleError
from app.core.role_config import role_has_app_access
from app.core.security import (
    blacklist_token,
    create_access_token,
    create_refresh_token,
    generate_otp,
    hash_password,
    is_token_blacklisted,
    verify_password,
    verify_refresh_token,
)
from app.repositories.user_repo import UserRepository

logger = logging.getLogger(__name__)


def login(email_or_phone: str, password: str, client_type: str, db: Session, redis: Any) -> dict:
    repo = UserRepository(db)
    user = repo.get_by_email_or_phone(email_or_phone)
    if not user:
        raise AuthenticationError("Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise AuthenticationError("Invalid credentials")
    if user.status != "active":
        raise AuthenticationError("Account is inactive")
    if client_type == "app" and not role_has_app_access(user.role.role_name):
        raise AuthenticationError("App access is allowed only for surveyor users")

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    token_data = {"sub": str(user.id), "role": user.role.role_name}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    logger.info("User logged in: user_id=%s role=%s", user.id, user.role.role_name)
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "role_name": user.role.role_name,
        "app_access": role_has_app_access(user.role.role_name),
    }


def refresh_access_token(refresh_token_str: str, db: Session, redis: Any) -> dict:
    payload = verify_refresh_token(refresh_token_str)
    jti = payload.get("jti")
    if jti and is_token_blacklisted(jti, redis):
        raise AuthenticationError("Refresh token has been revoked")

    user_id = payload.get("sub")
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user or user.status != "active":
        raise AuthenticationError("User not found or inactive")

    token_data = {"sub": str(user.id), "role": user.role.role_name}
    access_token = create_access_token(token_data)
    expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    return {
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "token_type": "bearer",
        "expires_in": expires_in,
        "role_name": user.role.role_name,
        "app_access": role_has_app_access(user.role.role_name),
    }


def logout(access_jti: str, refresh_token_str: str, redis: Any) -> None:
    blacklist_token(access_jti, redis, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    try:
        refresh_payload = verify_refresh_token(refresh_token_str)
        refresh_jti = refresh_payload.get("jti")
        if refresh_jti:
            blacklist_token(refresh_jti, redis, settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400)
    except Exception:
        pass  # If refresh token is already invalid, still blacklist access token
    logger.info("User logged out, tokens blacklisted")


def initiate_password_reset(email_or_phone: str, db: Session, redis: Any) -> None:
    repo = UserRepository(db)
    user = repo.get_by_email_or_phone(email_or_phone)
    if not user:
        logger.info("Password reset requested for non-existent user: %s", email_or_phone)
        return  # Silent fail – prevent user enumeration

    otp = generate_otp()
    redis.set(f"otp:{user.id}", otp, ex=settings.OTP_EXPIRE_MINUTES * 60)
    logger.info("OTP generated for user_id=%s otp=%s (MVP console log)", user.id, otp)


def verify_otp_and_reset(
    email_or_phone: str, otp: str, new_password: str, db: Session, redis: Any
) -> None:
    repo = UserRepository(db)
    user = repo.get_by_email_or_phone(email_or_phone)
    if not user:
        raise BusinessRuleError("Invalid or expired OTP")

    stored_otp = redis.get(f"otp:{user.id}")
    if not stored_otp or not hmac.compare_digest(stored_otp, otp):
        raise BusinessRuleError("Invalid or expired OTP")

    user.password_hash = hash_password(new_password)
    db.commit()
    redis.delete(f"otp:{user.id}")
    logger.info("Password reset completed for user_id=%s", user.id)


def change_password(
    user: Any, current_password: str, new_password: str, db: Session
) -> None:
    if not verify_password(current_password, user.password_hash):
        raise AuthenticationError("Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.commit()
    logger.info("Password changed for user_id=%s", user.id)
