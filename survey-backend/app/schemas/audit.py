"""Audit schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from pydantic import BaseModel
from app.schemas.common import PaginatedResponseEnvelope

class AuditLogOut(BaseModel):
    id: uuid.UUID
    actor_user_id: uuid.UUID | None
    entity_type: str
    entity_id: str | None
    action: str
    old_data: dict | None
    new_data: dict | None
    ip_address: str | None
    user_agent: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
