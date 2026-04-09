"""Response schemas – submission, sync, edit."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.approval import ApprovalOut
from app.schemas.media import MediaOut
from app.schemas.question import QuestionOut
from app.schemas.survey import SurveyOut
from app.schemas.user import UserOut


class AnswerCreate(BaseModel):
    question_id: uuid.UUID
    answer_text: str | None = None
    answer_options: list[str] = Field(default_factory=list)
    answer_numeric: float | None = None
    answer_json: dict[str, Any] | None = None


class ResponseCreate(BaseModel):
    survey_id: uuid.UUID
    sync_id: uuid.UUID
    captured_at: datetime
    latitude: float | None = None
    longitude: float | None = None
    device_info: dict[str, Any] = Field(default_factory=dict)
    survey_version: int = 1
    answers: list[AnswerCreate] = Field(default_factory=list)


class SyncBatchRequest(BaseModel):
    responses: list[ResponseCreate] = Field(..., max_length=50)


class SyncResult(BaseModel):
    sync_id: uuid.UUID
    status: str  # synced | duplicate | error
    server_id: uuid.UUID | None = None
    error: str | None = None


class SyncBatchResult(BaseModel):
    total: int
    synced: int
    duplicates: int
    errors: int
    results: list[SyncResult]


class AnswerOut(BaseModel):
    id: uuid.UUID
    question: QuestionOut | None = None
    answer_text: str | None = None
    answer_options: list | None = None
    answer_numeric: float | None = None
    answer_json: dict | None = None
    answer_file_url: str | None = None

    model_config = {"from_attributes": True}


class ResponseOut(BaseModel):
    id: uuid.UUID
    survey_id: uuid.UUID
    survey_title: str | None = None
    user: UserOut | None = None
    status: str
    latitude: float | None = None
    longitude: float | None = None
    captured_at: datetime | None = None
    sync_status: str | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_instance(cls, r: Any) -> "ResponseOut":
        return cls(
            id=r.id,
            survey_id=r.survey_id,
            survey_title=r.survey.title if r.survey else None,
            user=UserOut.model_validate(r.user) if r.user else None,
            status=r.status,
            latitude=float(r.latitude) if r.latitude is not None else None,
            longitude=float(r.longitude) if r.longitude is not None else None,
            captured_at=r.captured_at,
            sync_status=r.sync_status,
            created_at=r.created_at,
        )


class ResponseDetailOut(BaseModel):
    id: uuid.UUID
    survey_id: uuid.UUID
    survey_title: str | None = None
    user: UserOut | None = None
    status: str
    latitude: float | None = None
    longitude: float | None = None
    captured_at: datetime | None = None
    sync_status: str | None = None
    device_info: dict | None = None
    survey_version: int = 1
    created_at: datetime | None = None
    answers: list[AnswerOut] = Field(default_factory=list)
    media: list[MediaOut] = Field(default_factory=list)
    approval: ApprovalOut | None = None

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_instance(cls, r: Any) -> "ResponseDetailOut":
        return cls(
            id=r.id,
            survey_id=r.survey_id,
            survey_title=r.survey.title if r.survey else None,
            user=UserOut.model_validate(r.user) if r.user else None,
            status=r.status,
            latitude=float(r.latitude) if r.latitude is not None else None,
            longitude=float(r.longitude) if r.longitude is not None else None,
            captured_at=r.captured_at,
            sync_status=r.sync_status,
            device_info=r.device_info,
            survey_version=r.survey_version,
            created_at=r.created_at,
            answers=[AnswerOut.model_validate(a) for a in r.answers] if r.answers else [],
            media=[MediaOut.model_validate(m) for m in r.media] if r.media else [],
            approval=ApprovalOut.model_validate(r.approval) if r.approval else None,
        )


class ResponseEditRequest(BaseModel):
    answers: list[AnswerCreate]
