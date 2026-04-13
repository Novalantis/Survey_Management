"""Surveys router."""

from __future__ import annotations

import logging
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
from app.schemas.survey import (
    AssignRequest,
    AssignResult,
    AssignmentOut,
    SurveyCreate,
    SurveyDetailOut,
    SurveyOut,
    SurveyUpdate,
    SurveyVersionOut,
)
from app.services import survey_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("", response_model=ResponseEnvelope[SurveyDetailOut], status_code=201, summary="Create a new survey")
async def create_survey(
    body: SurveyCreate,
    request: Request,
    current_user: Any = Depends(require_role("super_admin", "admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    survey = await loop.run_in_executor(None, survey_service.create_survey, body, current_user.id, db, current_user, ip_address, user_agent)
    return success_response(SurveyDetailOut.from_orm_instance(survey))


@router.get("", response_model=PaginatedResponseEnvelope[SurveyOut], summary="List surveys")
async def list_surveys(
    status: str | None = None,
    search: str | None = None,
    created_by: UUID | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    # Enforce role scoping implicitly if needed, or pass params
    if current_user.role.role_name == "surveyor":
        # Surveyors shouldn't use this general list, they use assigned/me, but if they do, show nothing or restrict
        return paginated_response([], 0, pagination.page, pagination.page_size)
    
    items, total = await loop.run_in_executor(
        None, survey_service.list_surveys, db, pagination.page, pagination.page_size, status, search, created_by, current_user
    )
    out_items = [SurveyOut.from_orm_with_count(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.get("/assigned/me", response_model=PaginatedResponseEnvelope[SurveyDetailOut], summary="Get surveys assigned to current surveyor")
async def get_assigned_surveys(
    status: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, survey_service.get_assigned_surveys_for_user, current_user.id, db, pagination.page, pagination.page_size, status
    )
    out_items = [SurveyDetailOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.get("/{survey_id}", response_model=ResponseEnvelope[SurveyDetailOut], summary="Get survey detail")
async def get_survey(
    survey_id: UUID,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    survey = await loop.run_in_executor(None, survey_service.get_survey_detail, survey_id, db, current_user)
    return success_response(SurveyDetailOut.from_orm_instance(survey))
    return success_response(SurveyDetailOut.from_orm_instance(survey))


@router.put("/{survey_id}", response_model=ResponseEnvelope[SurveyDetailOut], summary="Update survey (version bump)")
async def update_survey(
    survey_id: UUID,
    body: SurveyUpdate,
    request: Request,
    current_user: Any = Depends(require_role("super_admin", "admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    survey = await loop.run_in_executor(None, survey_service.update_survey, survey_id, body, db, current_user.id, current_user, ip_address, user_agent)
    return success_response(SurveyDetailOut.from_orm_instance(survey))


@router.delete("/{survey_id}", status_code=204, summary="Archive survey")
async def archive_survey(
    survey_id: UUID,
    request: Request,
    current_user: Any = Depends(require_role("super_admin", "admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(None, survey_service.archive_survey, survey_id, db, current_user.id, ip_address, user_agent)


@router.get("/{survey_id}/versions", response_model=ResponseEnvelope[list[SurveyVersionOut]], summary="Get survey version history")
async def get_version_history(
    survey_id: UUID,
    current_user: Any = Depends(require_role("admin_a", "admin_b", "super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    versions = await loop.run_in_executor(None, survey_service.get_version_history, survey_id, db)
    return success_response(versions)


@router.post("/{survey_id}/assign", response_model=ResponseEnvelope[AssignResult], status_code=201, summary="Assign survey to users")
async def assign_survey(
    survey_id: UUID,
    body: AssignRequest,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    result = await loop.run_in_executor(None, survey_service.assign_survey, survey_id, body, current_user.id, db, current_user, ip_address, user_agent)
    return success_response(result)


@router.get("/{survey_id}/assignments", response_model=PaginatedResponseEnvelope[AssignmentOut], summary="List users assigned to survey")
async def get_survey_assignments(
    survey_id: UUID,
    status: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, survey_service.get_survey_assignments, survey_id, db, pagination.page, pagination.page_size, status
    )
    out_items = [AssignmentOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)


@router.get("/{survey_id}/responses/summary", summary="Get summary of response status for a survey")
async def get_survey_response_summary(
    survey_id: UUID,
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    summary = await loop.run_in_executor(None, survey_service.get_survey_response_summary, survey_id, db)
    return success_response(summary)


from app.schemas.survey import ReassignRequest
@router.post("/{survey_id}/reassign", response_model=ResponseEnvelope[AssignmentOut], summary="Reassign survey to another user")
async def reassign_survey(
    survey_id: UUID,
    body: ReassignRequest,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    assignment = await loop.run_in_executor(
        None, survey_service.reassign_survey, survey_id, body.old_assignee_id, body.new_assignee_id, current_user.id, db
    )
    return success_response(AssignmentOut.from_orm_instance(assignment))


@router.post("/{survey_id}/start", response_model=ResponseEnvelope[AssignmentOut], summary="Start survey assigned to user")
async def start_survey(
    survey_id: UUID,
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    assignment = await loop.run_in_executor(None, survey_service.start_survey, survey_id, current_user.id, db)
    return success_response(AssignmentOut.from_orm_instance(assignment))
