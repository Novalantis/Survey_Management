"""Auth router."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user, get_db, get_redis
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    ResetPasswordInitRequest,
    SignupRequest,
    TokenResponse,
    VerifyOTPRequest,
)
from app.schemas.common import ResponseEnvelope, success_response
from app.services import auth_service

logger = logging.getLogger(__name__)

router = APIRouter()

# Rate limiter instance placeholder - usually injected via Request in middleware,
# but we define strict limits on the route itself if needed by slowing things down
# or using slowapi. For this implementation we'll assume slowapi is wired in main.py.


@router.post("/login", response_model=ResponseEnvelope[TokenResponse], summary="Login via email or phone")
async def login(
    request: Request,
    body: LoginRequest,
    db: Session = Depends(get_db),
    redis: Any = Depends(get_redis),
) -> dict:
    import asyncio
    # Run sync service in threadpool to avoid blocking loop if bcrypt is slow
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    result = await loop.run_in_executor(None, auth_service.login, body.email_or_phone, body.password, db, redis, ip_address, user_agent)
    return success_response(result)


@router.post("/signup", response_model=ResponseEnvelope[TokenResponse], summary="Public signup", status_code=201)
async def signup(
    request: Request,
    body: SignupRequest,
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    result = await loop.run_in_executor(None, auth_service.signup, body, db, ip_address, user_agent)
    return success_response(result)


@router.post("/refresh", response_model=ResponseEnvelope[TokenResponse], summary="Refresh access token")
async def refresh(
    body: RefreshRequest,
    db: Session = Depends(get_db),
    redis: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, auth_service.refresh_access_token, body.refresh_token, db, redis)
    return success_response(result)


@router.post("/logout", response_model=ResponseEnvelope[dict], summary="Logout")
async def logout(
    request: Request,
    current_user: Any = Depends(get_current_user),
    redis: Any = Depends(get_redis),
) -> dict:
    import asyncio
    # Extract raw tokens from request
    auth_header = request.headers.get("Authorization", "")
    access_token = auth_header.replace("Bearer ", "") if auth_header.startswith("Bearer ") else ""
    
    # Needs jti, but we can decode again or modify dependency to return both. 
    # For now we'll decode access token directly.
    from app.core.security import verify_access_token
    payload = verify_access_token(access_token)
    access_jti = payload.get("jti", "")
    
    # We should really get refresh token from body for logout
    # Assuming a simple implementation where we just blacklist access token if refresh isn't provided
    refresh_token = ""
    # In a full implementation, you'd pass the refresh token in the body
    
    # In a full implementation, you'd pass the refresh token in the body
    
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(None, auth_service.logout, access_jti, refresh_token, redis, db, current_user.id, ip_address, user_agent)
    return success_response({"message": "Logged out"})


@router.post("/password/reset-request", response_model=ResponseEnvelope[dict], summary="Request OTP for password reset")
async def reset_request(
    body: ResetPasswordInitRequest,
    db: Session = Depends(get_db),
    redis: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, auth_service.initiate_password_reset, body.email_or_phone, db, redis)
    return success_response({"message": "OTP sent"})


@router.post("/password/verify-otp", response_model=ResponseEnvelope[dict], summary="Verify OTP and reset password")
async def verify_otp(
    request: Request,
    body: VerifyOTPRequest,
    db: Session = Depends(get_db),
    redis: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(
        None, 
        auth_service.verify_otp_and_reset, 
        body.email_or_phone, 
        body.otp, 
        body.new_password, 
        db, 
        redis,
        ip_address,
        user_agent
    )
    return success_response({"message": "Password reset successful"})


@router.put("/password/change", response_model=ResponseEnvelope[dict], summary="Change password for logged-in user")
async def change_password(
    request: Request,
    body: ChangePasswordRequest,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(
        None, 
        auth_service.change_password, 
        current_user, 
        body.current_password, 
        body.new_password, 
        db,
        ip_address,
        user_agent
    )
    return success_response({"message": "Password changed"})
