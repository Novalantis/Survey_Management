"""Audit router."""

from __future__ import annotations

import logging
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_pagination, require_role
from app.repositories.audit_repo import AuditRepository
from app.schemas.audit import AuditLogOut
from app.schemas.common import PaginatedResponseEnvelope, PaginationParams, paginated_response

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=PaginatedResponseEnvelope[AuditLogOut], summary="List audit logs")
async def list_audit_logs(
    actor_id: UUID | None = Query(None),
    entity_type: str | None = Query(None),
    entity_id: str | None = Query(None),
    action: str | None = Query(None),
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    repo = AuditRepository(db)
    items, total = repo.list_logs(
        page=pagination.page,
        page_size=pagination.page_size,
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action
    )
    return paginated_response(items, total, pagination.page, pagination.page_size)
