"""Common schemas – response envelopes, pagination, error shapes."""

from __future__ import annotations

from datetime import datetime, timezone
from math import ceil
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


# ── Pagination ───────────────────────────────────────────────────────────────


class PaginationParams(BaseModel):
    page: int = 1
    page_size: int = 20
    offset: int = 0


class PaginatedMeta(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int

    @classmethod
    def build(cls, page: int, page_size: int, total: int) -> "PaginatedMeta":
        return cls(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=ceil(total / page_size) if page_size > 0 else 0,
        )


# ── Success envelopes ────────────────────────────────────────────────────────


class ResponseEnvelope(BaseModel, Generic[T]):
    success: bool = True
    data: T


class PaginatedResponseEnvelope(BaseModel, Generic[T]):
    success: bool = True
    data: list[T]
    meta: PaginatedMeta


# ── Error envelope ───────────────────────────────────────────────────────────


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Any | None = None


class ErrorEnvelope(BaseModel):
    success: bool = False
    error: ErrorDetail
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


# ── Helpers ──────────────────────────────────────────────────────────────────


def success_response(data: Any) -> dict:
    return {"success": True, "data": data}


def paginated_response(items: list, total: int, page: int, page_size: int) -> dict:
    return {
        "success": True,
        "data": items,
        "meta": PaginatedMeta.build(page, page_size, total).model_dump(),
    }
