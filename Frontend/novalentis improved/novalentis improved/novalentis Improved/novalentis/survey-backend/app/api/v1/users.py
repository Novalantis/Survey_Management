"""Users router."""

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
from app.schemas.user import (
    AdminUserCreate,
    BootstrapSuperAdminRequest,
    BulkCreateRequest,
    BulkCreateResult,
    UserCreate,
    UserOut,
    UserUpdate,
    RoleUpdate,
    StatusUpdate,
    PasswordResetRequest
)
from app.services import user_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/bootstrap-super-admin", response_model=ResponseEnvelope[UserOut], status_code=201, summary="Bootstrap the first Super Admin")
async def bootstrap_super_admin(
    request: Request,
    body: BootstrapSuperAdminRequest,
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.bootstrap_super_admin, body, db, ip_address, user_agent)
    return success_response(user)


@router.get("", response_model=PaginatedResponseEnvelope[UserOut], summary="List users")
async def list_users(
    role: str | None = None,
    region_id: UUID | None = None,
    status: str | None = None,
    search: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, user_service.list_users, current_user, db, pagination.page, pagination.page_size, role, region_id, status, search
    )
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.get("/admins", response_model=PaginatedResponseEnvelope[UserOut], summary="List admin-side users")
async def list_admin_users(
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(
        None, user_service.list_admin_users, current_user, db, pagination.page, pagination.page_size
    )
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("/admins", response_model=ResponseEnvelope[UserOut], status_code=201, summary="Create admin-side user")
async def create_admin_user(
    body: AdminUserCreate,
    request: Request,
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.create_admin_user, body, current_user, db, ip_address, user_agent)
    return success_response(user)


@router.post("", response_model=ResponseEnvelope[UserOut], status_code=201, summary="Create user")
async def create_user(
    request: Request,
    body: UserCreate,
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.create_user, body, current_user, db, ip_address, user_agent)
    return success_response(user)


@router.post("/bulk-create", response_model=ResponseEnvelope[BulkCreateResult], status_code=201, summary="Bulk create users")
async def bulk_create_users(
    body: BulkCreateRequest,
    request: Request,
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    result = await loop.run_in_executor(None, user_service.bulk_create_users, body, current_user, db, ip_address, user_agent)
    return success_response(result)


@router.get("/me", response_model=ResponseEnvelope[UserOut], summary="Get current logged-in user")
async def get_me(
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    # already have the user from token, but might be explicitly refreshing per rules
    import asyncio
    loop = asyncio.get_running_loop()
    user = await loop.run_in_executor(None, user_service.get_user_by_id, current_user.id, db, current_user)
    return success_response(user)


@router.put("/me", response_model=ResponseEnvelope[UserOut], summary="Update current user's profile")
async def update_me(
    request: Request,
    body: UserUpdate,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.update_user, current_user.id, body, db, current_user, ip_address, user_agent)
    return success_response(user)


@router.get("/{user_id}", response_model=ResponseEnvelope[UserOut], summary="Get user by ID")
async def get_user(
    user_id: UUID,
    current_user: Any = Depends(require_role("super_admin", "admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    user = await loop.run_in_executor(None, user_service.get_user_by_id, user_id, db, current_user)
    return success_response(user)


@router.put("/{user_id}", response_model=ResponseEnvelope[UserOut], summary="Update user")
async def update_user(
    request: Request,
    user_id: UUID,
    body: UserUpdate,
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.update_user, user_id, body, db, current_user, ip_address, user_agent)
    return success_response(user)


@router.delete("/{user_id}", status_code=204, summary="Deactivate user (soft delete)")
async def deactivate_user(
    request: Request,
    user_id: UUID,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(None, user_service.deactivate_user, user_id, db, current_user, ip_address, user_agent)


@router.put("/{user_id}/status", response_model=ResponseEnvelope[UserOut], summary="Activate or deactivate user")
async def update_user_status(
    request: Request,
    user_id: UUID,
    body: StatusUpdate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.update_user_status, user_id, body.status, db, current_user, ip_address, user_agent)
    return success_response(user)


@router.put("/{user_id}/role", response_model=ResponseEnvelope[UserOut], summary="Update user's role")
async def update_user_role(
    request: Request,
    user_id: UUID,
    body: RoleUpdate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    user = await loop.run_in_executor(None, user_service.update_user_role, user_id, body.role_name, db, current_user, ip_address, user_agent)
    return success_response(user)


@router.post("/{user_id}/reset-password", response_model=ResponseEnvelope[dict], summary="Reset user password")
async def reset_user_password(
    user_id: UUID,
    body: PasswordResetRequest,
    request: Request,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(None, user_service.reset_user_password, user_id, body.new_password, db, current_user.id, ip_address, user_agent)
    return success_response({"msg": "Password updated successfully"})


@router.get("/{user_id}/assignments", summary="Get user's survey assignments")
async def get_user_assignments(
    user_id: UUID,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin", "admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    items, total = await loop.run_in_executor(None, user_service.get_user_assignments, user_id, db, pagination.page, pagination.page_size)
    from app.schemas.survey import AssignmentOut
    out_items = [AssignmentOut.from_orm_instance(x) for x in items]
    return paginated_response(out_items, total, pagination.page, pagination.page_size)
