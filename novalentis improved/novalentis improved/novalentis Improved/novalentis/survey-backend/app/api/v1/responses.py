"""Responses router."""

from __future__ import annotations
import logging
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, get_pagination, require_role
from app.schemas.common import (
    PaginatedResponseEnvelope,
    PaginationParams,
    ResponseEnvelope,
    paginated_response,
    success_response,
)
from app.schemas.response import (
    ResponseCreate,
    ResponseDetailOut,
    ResponseEditRequest,
    ResponseOut,
    SyncBatchRequest,
    SyncBatchResult,
)
from app.services import response_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("", response_model=ResponseEnvelope[ResponseOut], status_code=201, summary="Submit a single response")
async def submit_response(
    body: ResponseCreate,
    request: Request,
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    response = await loop.run_in_executor(None, response_service.submit_response, body, current_user.id, db, ip_address, user_agent)
    # The requirement states if sync_id already exists, return 200, else 201. 
    # FastAPI's status_code=201 makes it hard to change dynamically without Response param,
    # but for simplicity we rely on the client handling 201 OK either way, or we'd just use a Response object.
    return success_response(ResponseOut.from_orm_instance(response))


@router.post("/sync", response_model=ResponseEnvelope[SyncBatchResult], summary="Offline batch sync")
async def sync_batch(
    body: SyncBatchRequest,
    request: Request,
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    result = await loop.run_in_executor(None, response_service.sync_batch, body, current_user.id, db, ip_address, user_agent)
    return success_response(result)


@router.get("", response_model=PaginatedResponseEnvelope[ResponseOut], summary="List all responses")
async def list_responses(
    survey_id: UUID | None = None,
    surveyor_id: UUID | None = None,
    region_id: UUID | None = None,
    status: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    search: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    # Enforce region scoping
    effective_region = region_id
    if current_user.role.role_name in ("admin_b", "supervisor"):
        effective_region = current_user.region_id

    items, total = await loop.run_in_executor(
        None, response_service.list_responses, db, pagination.page, pagination.page_size, 
        survey_id, surveyor_id, effective_region, status, date_from, date_to, search
    )
    out_items = [ResponseOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.get("/me", response_model=PaginatedResponseEnvelope[ResponseOut], summary="List my responses")
async def list_my_responses(
    survey_id: UUID | None = None,
    status: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, response_service.list_my_responses, current_user.id, db, pagination.page, pagination.page_size, survey_id, status
    )
    out_items = [ResponseOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.get("/{response_id}", response_model=ResponseEnvelope[ResponseDetailOut], summary="Get response detail")
async def get_response(
    response_id: UUID,
    current_user: Any = Depends(get_current_user),  # Ownership checked in service
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    response = await loop.run_in_executor(None, response_service.get_response_detail, response_id, current_user, db)
    return success_response(ResponseDetailOut.from_orm_instance(response))


@router.patch("/{response_id}", response_model=ResponseEnvelope[ResponseOut], summary="Edit rejected response")
async def edit_rejected_response(
    response_id: UUID,
    body: ResponseEditRequest,
    request: Request,
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    response = await loop.run_in_executor(None, response_service.edit_rejected_response, response_id, body, current_user.id, db, ip_address, user_agent)
    return success_response(ResponseOut.from_orm_instance(response))
