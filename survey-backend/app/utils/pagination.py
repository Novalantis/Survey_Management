"""Pagination utilities."""

from typing import Any
from math import ceil
from sqlalchemy.orm import Session
from app.schemas.common import PaginatedMeta

def paginate(query: Any, page: int, page_size: int, db: Session) -> tuple[list[Any], int]:
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def make_paginated_response(items: list[Any], total: int, page: int, page_size: int) -> dict:
    return {
        "success": True,
        "data": items,
        "meta": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": ceil(total / page_size) if page_size > 0 else 0
        }
    }
