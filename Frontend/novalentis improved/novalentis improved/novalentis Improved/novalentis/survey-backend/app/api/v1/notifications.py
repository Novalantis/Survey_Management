"""Notifications router."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, get_pagination
from app.schemas.common import (
    PaginatedResponseEnvelope,
    PaginationParams,
    ResponseEnvelope,
    paginated_response,
    success_response,
)
from app.schemas.notification import NotificationOut
from app.services import notification_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("", response_model=PaginatedResponseEnvelope[NotificationOut], summary="List current user notifications")
async def list_notifications(
    unread_only: bool = False,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, notification_service.list_notifications, current_user.id, db, pagination.page, pagination.page_size, unread_only
    )
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("/{notification_id}/read", response_model=ResponseEnvelope[NotificationOut], summary="Mark notification as read")
async def mark_read(
    notification_id: UUID,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    notification = await loop.run_in_executor(None, notification_service.mark_as_read, notification_id, current_user.id, db)
    return success_response(notification)


@router.post("/read-all", status_code=204, summary="Mark all notifications as read")
async def mark_all_read(
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, notification_service.mark_all_as_read, current_user.id, db)
