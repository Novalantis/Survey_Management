"""Auth schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    email_or_phone: str = Field(..., min_length=3, description="Email address or phone number")
    password: str = Field(..., min_length=6)
    client_type: str = Field(default="web", pattern="^(web|app)$")


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    role_name: str
    app_access: bool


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
