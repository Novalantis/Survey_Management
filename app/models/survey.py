"""Survey, Question, QuestionOption, SurveyAssignment models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin, SoftDeleteMixin
from app.models.types import JSON_VARIANT

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.response import Response

QUESTION_TYPE_VALUES = (
    "mcq_single",
    "mcq_multi",
    "text_short",
    "text_long",
    "likert",
    "matrix",
    "dichotomous",
    "photo",
    "video",
    "document",
    "geo_auto",
)


class Survey(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "surveys"

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        SAEnum("draft", "active", "archived", name="survey_status_enum"),
        default="draft",
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    parent_survey_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("surveys.id"), nullable=True
    )

    # Relationships
    created_by_user: Mapped["User"] = relationship("User", foreign_keys=[created_by], lazy="joined")
    questions: Mapped[list["Question"]] = relationship(
        "Question",
        back_populates="survey",
        cascade="all, delete-orphan",
        order_by="Question.order_index",
        lazy="selectin",
    )
    assignments: Mapped[list["SurveyAssignment"]] = relationship(
        "SurveyAssignment", back_populates="survey", cascade="all, delete-orphan"
    )
    parent_version: Mapped[Optional["Survey"]] = relationship(
        "Survey", remote_side="Survey.id", uselist=False
    )
    responses: Mapped[list["Response"]] = relationship("Response", back_populates="survey")


class Question(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "questions"

    survey_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("surveys.id", ondelete="CASCADE"), nullable=False
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    type: Mapped[str] = mapped_column(
        SAEnum(*QUESTION_TYPE_VALUES, name="question_type_enum"), nullable=False
    )
    required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    linked_question_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id"), nullable=True
    )
    trigger_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSON_VARIANT, nullable=True)

    # Relationships
    survey: Mapped["Survey"] = relationship("Survey", back_populates="questions")
    options: Mapped[list["QuestionOption"]] = relationship(
        "QuestionOption",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionOption.order_index",
        lazy="selectin",
    )
    linked_question: Mapped[Optional["Question"]] = relationship(
        "Question", remote_side="Question.id", uselist=False
    )


class QuestionOption(Base, UUIDMixin):
    __tablename__ = "question_options"

    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False
    )
    option_text: Mapped[str] = mapped_column(String(500), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    value: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    question: Mapped["Question"] = relationship("Question", back_populates="options")


class SurveyAssignment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "survey_assignments"
    __table_args__ = (
        UniqueConstraint("survey_id", "assigned_to", name="uq_survey_assignment"),
    )

    survey_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("surveys.id"), nullable=False
    )
    assigned_to: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    assigned_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    assignment_type: Mapped[str] = mapped_column(
        SAEnum("direct", "supervisor_group", name="assignment_type_enum"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        SAEnum("active", "completed", "expired", name="assignment_status_enum"),
        default="active",
        nullable=False,
    )
    due_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    survey: Mapped["Survey"] = relationship("Survey", back_populates="assignments")
    assignee: Mapped["User"] = relationship("User", foreign_keys=[assigned_to], lazy="joined")
    assigner: Mapped["User"] = relationship("User", foreign_keys=[assigned_by], lazy="joined")
