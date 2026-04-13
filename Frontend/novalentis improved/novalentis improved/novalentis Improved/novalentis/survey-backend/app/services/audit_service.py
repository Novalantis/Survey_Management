"""Audit service."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.audit_repo import AuditRepository

logger = logging.getLogger(__name__)


def log_action(
    db: Session,
    actor_id: UUID | None,
    entity_type: str,
    action: str,
    entity_id: str | None = None,
    old_data: dict | None = None,
    new_data: dict | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> None:
    """Log an action to the audit log."""
    repo = AuditRepository(db)
    try:
        repo.create({
            "actor_user_id": actor_id,
            "entity_type": entity_type,
            "entity_id": str(entity_id) if entity_id else None,
            "action": action,
            "old_data": old_data,
            "new_data": new_data,
            "ip_address": ip_address,
            "user_agent": user_agent
        })
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error("Failed to write audit log: %s", str(e))
