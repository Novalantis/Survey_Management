"""System configuration router (Super Admin only)."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_role, get_pagination
from app.schemas.common import ResponseEnvelope, success_response, PaginatedResponseEnvelope, PaginationParams, paginated_response
from app.schemas.user import RoleOut, RegionOut, AgencyOut

logger = logging.getLogger(__name__)

router = APIRouter()


class RoleUpdate(BaseModel):
    permissions: list[str]


class RegionCreate(BaseModel):
    name: str
    code: str
    parent_region_id: UUID | None = None


class AgencyCreate(BaseModel):
    name: str
    contact_email: EmailStr
    contact_phone: str


class AgencyUpdate(BaseModel):
    name: str | None = None
    contact_email: EmailStr | None = None
    status: str | None = None


@router.get("/roles", response_model=ResponseEnvelope[list[RoleOut]], summary="List roles")
async def list_roles(
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.repositories.user_repo import RoleRepository
    repo = RoleRepository(db)
    roles = repo.get_all_roles()
    return success_response(roles)


@router.put("/roles/{role_id}", response_model=ResponseEnvelope[RoleOut], summary="Update role permissions")
async def update_role(
    role_id: int,
    body: RoleUpdate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.repositories.user_repo import RoleRepository
    from app.core.exceptions import ResourceNotFoundError
    
    repo = RoleRepository(db)
    # the repo.get_by_id accepts UUID usually, but role_id is int. Bypass to base query
    role = repo._base_query().filter_by(id=role_id).first()
    if not role:
        raise ResourceNotFoundError("Role", role_id)
        
    repo.update(role, {"permissions": body.permissions})
    db.commit()
    return success_response(role)


@router.get("/regions", response_model=ResponseEnvelope[list[RegionOut]], summary="List regions")
async def list_regions(
    parent_id: UUID | None = None,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.region import Region
    q = db.query(Region).filter(Region.is_deleted.is_(False))
    if parent_id:
        q = q.filter(Region.parent_region_id == parent_id)
    else:
        q = q.filter(Region.parent_region_id.is_(None))
        
    return success_response(q.all())


@router.post("/regions", response_model=ResponseEnvelope[RegionOut], status_code=201, summary="Create region")
async def create_region(
    body: RegionCreate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.region import Region
    region = Region(**body.model_dump())
    db.add(region)
    db.commit()
    db.refresh(region)
    return success_response(region)


@router.get("/agencies", response_model=PaginatedResponseEnvelope[AgencyOut], summary="List agencies")
async def list_agencies(
    status: str | None = None,
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.region import Agency
    q = db.query(Agency).filter(Agency.is_deleted.is_(False))
    if status:
        q = q.filter(Agency.status == status)
        
    total = q.count()
    items = q.offset(pagination.offset).limit(pagination.page_size).all()
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("/agencies", response_model=ResponseEnvelope[AgencyOut], status_code=201, summary="Create agency")
async def create_agency(
    body: AgencyCreate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.region import Agency
    agency = Agency(**body.model_dump())
    db.add(agency)
    db.commit()
    db.refresh(agency)
    return success_response(agency)


@router.put("/agencies/{agency_id}", response_model=ResponseEnvelope[AgencyOut], summary="Update agency")
async def update_agency(
    agency_id: UUID,
    body: AgencyUpdate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.region import Agency
    from app.core.exceptions import ResourceNotFoundError
    agency = db.query(Agency).filter(Agency.id == agency_id, Agency.is_deleted.is_(False)).first()
    if not agency:
        raise ResourceNotFoundError("Agency", agency_id)
        
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(agency, k, v)
        
    db.commit()
    db.refresh(agency)
    return success_response(agency)
