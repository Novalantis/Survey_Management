"""Region and Agency models."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, UUIDMixin, TimestampMixin, SoftDeleteMixin
from app.models.types import JSON_VARIANT

if TYPE_CHECKING:
    from app.models.user import User


class Region(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "regions"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    parent_region_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id"), nullable=True
    )
    boundary_geojson: Mapped[dict | None] = mapped_column(JSON_VARIANT, nullable=True)

    # Relationships
    parent: Mapped[Optional["Region"]] = relationship(
        "Region", remote_side="Region.id", back_populates="children"
    )
    children: Mapped[list["Region"]] = relationship(
        "Region", back_populates="parent", cascade="all, delete-orphan"
    )
    users: Mapped[list["User"]] = relationship("User", back_populates="region")


class Agency(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "agencies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_phone: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(
        SAEnum("active", "inactive", name="agency_status_enum"),
        default="active",
        nullable=False,
    )

    # Relationships
    users: Mapped[list["User"]] = relationship("User", back_populates="agency")
