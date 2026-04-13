"""User schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field


class RoleOut(BaseModel):
    id: int
    role_name: str
    permissions: list[str] | dict | None = None

    model_config = {"from_attributes": True}


class RegionOut(BaseModel):
    id: uuid.UUID
    name: str
    code: str

    model_config = {"from_attributes": True}


class AgencyOut(BaseModel):
    id: uuid.UUID
    name: str
    contact_email: str
    contact_phone: str
    status: str

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: str = Field(..., min_length=5, max_length=20)
    age: int | None = Field(None, ge=0, le=150)
    password: str = Field(..., min_length=8)
    role_id: int
    region_id: uuid.UUID | None = None
    agency_id: uuid.UUID | None = None


class AdminUserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: str = Field(..., min_length=5, max_length=20)
    password: str = Field(..., min_length=8)
    role_name: str = Field(..., pattern="^(admin_a|admin_b|supervisor)$")
    region_id: uuid.UUID | None = None
    agency_id: uuid.UUID | None = None


class BootstrapSuperAdminRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    phone: str = Field(..., min_length=5, max_length=20)
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    phone: str | None = Field(None, min_length=5, max_length=20)
    region_id: uuid.UUID | None = None
    agency_id: uuid.UUID | None = None
    status: str | None = None

class RoleUpdate(BaseModel):
    role_name: str = Field(..., pattern="^(super_admin|admin_a|admin_b|supervisor|surveyor|agency)$")

class StatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(active|inactive)$")

class PasswordResetRequest(BaseModel):
    new_password: str = Field(..., min_length=8)


class UserOut(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    phone: str
    age: int | None = None
    role: RoleOut | None = None
    region: RegionOut | None = None
    agency: AgencyOut | None = None
    status: str
    last_login_at: datetime | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class BulkCreateRequest(BaseModel):
    default_role_id: int
    users: list[UserCreate]


class BulkCreateResult(BaseModel):
    created: int
    failed: int
    errors: list[dict[str, Any]]
