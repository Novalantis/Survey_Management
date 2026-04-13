"""Survey schemas."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.question import QuestionCreate, QuestionOut
from app.schemas.user import UserOut


class SurveyCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: str | None = None
    questions: list[QuestionCreate] = Field(default_factory=list)


class SurveyUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=500)
    description: str | None = None
    status: str | None = None


class SurveyOut(BaseModel):
    id: uuid.UUID
    title: str
    description: str | None = None
    status: str
    version: int
    created_by: UserOut | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    question_count: int = 0

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_with_count(cls, survey: Any) -> "SurveyOut":
        return cls(
            id=survey.id,
            title=survey.title,
            description=survey.description,
            status=survey.status,
            version=survey.version,
            created_by=UserOut.model_validate(survey.created_by_user) if survey.created_by_user else None,
            created_at=survey.created_at,
            updated_at=survey.updated_at,
            question_count=len(survey.questions) if survey.questions else 0,
        )


class SurveyDetailOut(BaseModel):
    id: uuid.UUID
    title: str
    description: str | None = None
    status: str
    version: int
    created_by: UserOut | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    question_count: int = 0
    questions: list[QuestionOut] = Field(default_factory=list)

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_instance(cls, survey: Any) -> "SurveyDetailOut":
        questions = [QuestionOut.model_validate(q) for q in survey.questions] if survey.questions else []
        return cls(
            id=survey.id,
            title=survey.title,
            description=survey.description,
            status=survey.status,
            version=survey.version,
            created_by=UserOut.model_validate(survey.created_by_user) if survey.created_by_user else None,
            created_at=survey.created_at,
            updated_at=survey.updated_at,
            question_count=len(questions),
            questions=questions,
        )


class SurveyVersionOut(BaseModel):
    version: int
    created_at: datetime | None = None
    parent_survey_id: uuid.UUID | None = None

    model_config = {"from_attributes": True}


class AssignRequest(BaseModel):
    assignee_ids: list[uuid.UUID]
    assignment_type: str = "direct"
    due_date: datetime | None = None


class ReassignRequest(BaseModel):
    old_assignee_id: uuid.UUID
    new_assignee_id: uuid.UUID


class AssignmentOut(BaseModel):
    id: uuid.UUID
    survey_id: uuid.UUID
    assigned_to: UserOut | None = None
    assigned_by: UserOut | None = None
    status: str
    due_date: datetime | None = None

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_instance(cls, a: Any) -> "AssignmentOut":
        return cls(
            id=a.id,
            survey_id=a.survey_id,
            assigned_to=UserOut.model_validate(a.assignee) if a.assignee else None,
            assigned_by=UserOut.model_validate(a.assigner) if a.assigner else None,
            status=a.status,
            due_date=a.due_date,
        )


class AssignResult(BaseModel):
    assigned: int
    skipped_duplicates: int
    assignments: list[AssignmentOut] = Field(default_factory=list)
