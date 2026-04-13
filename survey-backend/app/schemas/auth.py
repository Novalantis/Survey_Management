"""Auth schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email_or_phone: str = Field(..., min_length=3, description="Email address or phone number")
    password: str = Field(..., min_length=6)


class SignupRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: str = Field(..., min_length=3)
    phone: str = Field(..., min_length=5, max_length=20)
    age: int | None = Field(None, ge=0, le=150)
    password: str = Field(..., min_length=8)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class RefreshRequest(BaseModel):
    refresh_token: str


class ResetPasswordInitRequest(BaseModel):
    email_or_phone: str = Field(..., min_length=3)


class VerifyOTPRequest(BaseModel):
    email_or_phone: str = Field(..., min_length=3)
    otp: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=8)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(..., min_length=6)
    new_password: str = Field(..., min_length=8)
