"""Authentication service – login, refresh, logout, password reset."""

from __future__ import annotations

import hmac
import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationError, BusinessRuleError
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
from app.services.audit_service import log_action

from app.schemas.auth import SignupRequest, TokenResponse

logger = logging.getLogger(__name__)


def signup(
    data: SignupRequest,
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> dict:
    repo = UserRepository(db)
    if repo.email_exists(data.email):
        raise BusinessRuleError(f"Email {data.email} already exists")
    if repo.phone_exists(data.phone):
        raise BusinessRuleError(f"Phone {data.phone} already exists")

    user_data = {
        "name": data.name,
        "email": data.email,
        "phone": data.phone,
        "age": data.age,
        "password_hash": hash_password(data.password),
        "role_id": settings.DEFAULT_PUBLIC_ROLE_ID,
        "status": "active",
    }
    user = repo.create(user_data)
    db.commit()
    db.refresh(user)

    logger.info("New public user signed up: user_id=%s", user.id)
    log_action(
        db,
        actor_id=user.id,
        entity_type="user",
        action="signup",
        entity_id=str(user.id),
        ip_address=ip_address,
        user_agent=user_agent
    )

    # Automatically log in after signup
    token_data = {"sub": str(user.id), "role": user.role.role_name}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


def login(
    email_or_phone: str, 
    password: str, 
    db: Session, 
    redis: Any,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> dict:
    repo = UserRepository(db)
    user = repo.get_by_email_or_phone(email_or_phone)
    if not user:
        raise AuthenticationError("Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise AuthenticationError("Invalid credentials")
    if user.status != "active":
        raise AuthenticationError("Account is inactive")

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    token_data = {"sub": str(user.id), "role": user.role.role_name}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    expires_in = settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60

    logger.info("User logged in: user_id=%s role=%s", user.id, user.role.role_name)
    
    log_action(
        db, 
        actor_id=user.id, 
        entity_type="user", 
        action="login", 
        entity_id=str(user.id),
        ip_address=ip_address,
        user_agent=user_agent
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": expires_in,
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
    }


def logout(
    access_jti: str, 
    refresh_token_str: str, 
    redis: Any, 
    db: Session,
    actor_id: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> None:
    blacklist_token(access_jti, redis, settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    try:
        refresh_payload = verify_refresh_token(refresh_token_str)
        refresh_jti = refresh_payload.get("jti")
        if refresh_jti:
            blacklist_token(refresh_jti, redis, settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400)
    except Exception:
        pass  # If refresh token is already invalid, still blacklist access token
    logger.info("User logged out, tokens blacklisted")
    if actor_id:
        log_action(
            db,
            actor_id=actor_id,
            entity_type="user",
            action="logout",
            entity_id=str(actor_id),
            ip_address=ip_address,
            user_agent=user_agent
        )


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
    email_or_phone: str, 
    otp: str, 
    new_password: str, 
    db: Session, 
    redis: Any,
    ip_address: str | None = None,
    user_agent: str | None = None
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
    log_action(
        db,
        actor_id=user.id,
        entity_type="user",
        action="password_reset",
        entity_id=str(user.id),
        ip_address=ip_address,
        user_agent=user_agent
    )


def change_password(
    user: Any, 
    current_password: str, 
    new_password: str, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> None:
    if not verify_password(current_password, user.password_hash):
        raise AuthenticationError("Current password is incorrect")
    user.password_hash = hash_password(new_password)
    db.commit()
    logger.info("Password changed for user_id=%s", user.id)
    log_action(
        db,
        actor_id=user.id,
        entity_type="user",
        action="password_change",
        entity_id=str(user.id),
        ip_address=ip_address,
        user_agent=user_agent
    )
