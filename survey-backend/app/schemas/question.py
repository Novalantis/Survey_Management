"""Question schemas."""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, Field


class OptionCreate(BaseModel):
    option_text: str = Field(..., min_length=1)
    value: str
    order_index: int


class OptionOut(BaseModel):
    id: uuid.UUID
    option_text: str
    value: str
    order_index: int

    model_config = {"from_attributes": True}


class QuestionCreate(BaseModel):
    question_text: str = Field(..., min_length=1)
    type: str
    required: bool = True
    order_index: int
    options: list[OptionCreate] = Field(default_factory=list)
    linked_question_id: uuid.UUID | None = None
    trigger_value: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class QuestionUpdate(BaseModel):
    question_text: str | None = None
    required: bool | None = None
    order_index: int | None = None
    metadata: dict[str, Any] | None = None


class QuestionOut(BaseModel):
    id: uuid.UUID
    survey_id: uuid.UUID
    question_text: str
    type: str
    required: bool
    order_index: int
    options: list[OptionOut] = Field(default_factory=list)
    linked_question_id: uuid.UUID | None = None
    trigger_value: str | None = None
    metadata: dict[str, Any] | None = Field(None, alias="metadata_json")

    model_config = {"from_attributes": True, "populate_by_name": True}


class ReorderRequest(BaseModel):
    question_orders: list[dict[str, Any]]  # [{question_id, order_index}]
