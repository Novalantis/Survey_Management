"""Approvals router."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, get_pagination, require_role
from app.schemas.approval import ApprovalHistoryOut, ApprovalOut, ApproveRequest, RejectRequest
from app.schemas.common import (
    PaginatedResponseEnvelope,
    PaginationParams,
    ResponseEnvelope,
    paginated_response,
    success_response,
)
from app.schemas.response import ResponseOut
from app.services import approval_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/pending", response_model=PaginatedResponseEnvelope[ResponseOut], summary="List pending approximations queue")
async def get_pending_queue(
    survey_id: UUID | None = None,
    region_id: UUID | None = None,
    surveyor_id: UUID | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    # Enforce region scoping
    effective_region = region_id
    if current_user.role.role_name in ("admin_b", "supervisor"):
        effective_region = current_user.region_id

    items, total = await loop.run_in_executor(
        None, approval_service.get_pending_queue, db, current_user, pagination.page, pagination.page_size, 
        survey_id, effective_region, surveyor_id, date_from, date_to
    )
    from app.schemas.response import ResponseOut
    out_items = [ResponseOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.post("/{response_id}/approve", response_model=ResponseEnvelope[ApprovalOut], summary="Approve an response")
async def approve_response(
    response_id: UUID,
    body: ApproveRequest,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    approval = await loop.run_in_executor(None, approval_service.approve, response_id, current_user.id, body.remarks, db, current_user, ip_address, user_agent)
    return success_response(ApprovalOut.from_orm_instance(approval))


@router.post("/{response_id}/reject", response_model=ResponseEnvelope[ApprovalOut], summary="Reject an response")
async def reject_response(
    response_id: UUID,
    body: RejectRequest,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    approval = await loop.run_in_executor(None, approval_service.reject, response_id, current_user.id, body.remarks, db, current_user, ip_address, user_agent)
    return success_response(ApprovalOut.from_orm_instance(approval))


@router.get("/{response_id}/history", response_model=ResponseEnvelope[ApprovalHistoryOut], summary="Approval history audit trail")
async def get_history(
    response_id: UUID,
    current_user: Any = Depends(get_current_user), # Ownership checked in service
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    history = await loop.run_in_executor(None, approval_service.get_approval_history, response_id, current_user, db)
    
    out = ApprovalHistoryOut(
        response_id=response_id,
        history=[ApprovalOut.from_orm_instance(a) for a in history["history"]]
    )
    return success_response(out)
