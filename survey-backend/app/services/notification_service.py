"""Notification service."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session
from app.models.notification import Notification
from app.core.exceptions import ResourceNotFoundError

logger = logging.getLogger(__name__)


def create_notification(
    user_id: UUID,
    title: str,
    message: str,
    db: Session,
    type: str = "info",
    link_url: str | None = None
) -> Notification:
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type,
        link_url=link_url
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def list_notifications(
    user_id: UUID, 
    db: Session, 
    page: int = 1, 
    page_size: int = 20,
    unread_only: bool = False
) -> tuple[list[Notification], int]:
    q = db.query(Notification).filter(Notification.user_id == user_id)
    if unread_only:
        q = q.filter(Notification.is_read.is_(False))
    
    total = q.count()
    items = q.order_by(Notification.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def mark_as_read(notification_id: UUID, user_id: UUID, db: Session) -> Notification:
    notification = db.query(Notification).filter(
        Notification.id == notification_id, 
        Notification.user_id == user_id
    ).first()
    if not notification:
        raise ResourceNotFoundError("Notification", notification_id)
    
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification


def mark_all_as_read(user_id: UUID, db: Session) -> None:
    db.query(Notification).filter(Notification.user_id == user_id).update({"is_read": True})
    db.commit()
