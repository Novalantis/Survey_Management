"""System Configuration Schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SystemConfigCreate(BaseModel):
    setting_key: str = Field(..., max_length=255)
    setting_value: str
    description: str | None = None
    is_active: bool = True


class SystemConfigUpdate(BaseModel):
    setting_value: str | None = None
    description: str | None = None
    is_active: bool | None = None


class SystemConfigOut(BaseModel):
    id: uuid.UUID
    setting_key: str
    setting_value: str
    description: str | None = None
    is_active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
