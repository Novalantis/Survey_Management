"""Response, ResponseAnswer, Media models."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin

if TYPE_CHECKING:
    from app.models.approval import Approval
    from app.models.survey import Survey, Question
    from app.models.user import User

class ResponseStatus:
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"
    
    _TRANSITIONS = {
        DRAFT: {SUBMITTED},
        SUBMITTED: {APPROVED, REJECTED},
        REJECTED: {SUBMITTED}, # Resubmission
        APPROVED: set() # Terminal
    }
    
    @classmethod
    def can_transition(cls, current: str, target: str) -> bool:
        return target in cls._TRANSITIONS.get(current, set())

    @classmethod
    def is_mutable(cls, status: str) -> bool:
        # Rejected and Draft are mutable by the owner
        return status in (cls.DRAFT, cls.REJECTED)


class Response(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "responses"

    survey_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("surveys.id"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(
        SAEnum("draft", "submitted", "approved", "rejected", name="response_status_enum"),
        default="submitted",
        nullable=False,
        index=True,
    )
    latitude: Mapped[float | None] = mapped_column(Numeric(10, 7), nullable=True)
    longitude: Mapped[float | None] = mapped_column(Numeric(10, 7), nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    server_received_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    sync_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), unique=True, nullable=False, index=True
    )
    sync_status: Mapped[str] = mapped_column(
        SAEnum("pending", "synced", "failed", name="sync_status_enum"),
        default="synced",
        nullable=False,
    )
    device_info: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    survey_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    survey: Mapped["Survey"] = relationship("Survey", back_populates="responses", lazy="joined")
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id], lazy="joined")
    answers: Mapped[list["ResponseAnswer"]] = relationship(
        "ResponseAnswer",
        back_populates="response",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    media: Mapped[list["Media"]] = relationship(
        "Media", back_populates="response", cascade="all, delete-orphan", lazy="selectin"
    )
    approval: Mapped[Optional["Approval"]] = relationship(
        "Approval", back_populates="response", uselist=False, lazy="joined"
    )


class ResponseAnswer(Base, UUIDMixin):
    __tablename__ = "response_answers"

    response_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("responses.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False
    )
    answer_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_options: Mapped[list | None] = mapped_column(JSON, nullable=True)
    answer_numeric: Mapped[float | None] = mapped_column(Float, nullable=True)
    answer_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    answer_file_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    response: Mapped["Response"] = relationship("Response", back_populates="answers")
    question: Mapped["Question"] = relationship("Question", lazy="joined")


class Media(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "media"

    response_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("responses.id", ondelete="CASCADE"), nullable=False
    )
    answer_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("response_answers.id"), nullable=True
    )
    file_url: Mapped[str] = mapped_column(Text, nullable=False)
    file_type: Mapped[str] = mapped_column(
        SAEnum("image", "video", "document", name="media_type_enum"), nullable=False
    )
    file_name: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_kb: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    # Relationships
    response: Mapped["Response"] = relationship("Response", back_populates="media")
    uploader: Mapped["User"] = relationship("User", foreign_keys=[uploaded_by], lazy="joined")
