"""Approval schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.user import UserOut


class ApproveRequest(BaseModel):
    remarks: str | None = None


class RejectRequest(BaseModel):
    remarks: str = Field(..., min_length=10, description="Rejection reason (min 10 chars)")


class ApprovalOut(BaseModel):
    id: uuid.UUID
    response_id: uuid.UUID
    reviewed_by: UserOut | None = None
    action: str
    remarks: str | None = None
    reviewed_at: datetime | None = None

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_instance(cls, a: Any) -> "ApprovalOut":
        return cls(
            id=a.id,
            response_id=a.response_id,
            reviewed_by=UserOut.model_validate(a.reviewer) if a.reviewer else None,
            action=a.action,
            remarks=a.remarks,
            reviewed_at=a.reviewed_at,
        )


class ApprovalHistoryOut(BaseModel):
    response_id: uuid.UUID
    history: list[ApprovalOut]
