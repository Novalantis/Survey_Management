"""System configuration router (Super Admin only)."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, require_role, get_pagination, get_redis, engine
from app.utils.minio_client import minio_client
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
    from app.services.audit_service import log_action
    region = Region(**body.model_dump())
    db.add(region)
    db.commit()
    db.refresh(region)
    
    log_action(
        db,
        actor_id=current_user.id,
        entity_type="region",
        action="create",
        entity_id=str(region.id),
        new_data=body.model_dump()
    )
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
    from app.services.audit_service import log_action
    agency = Agency(**body.model_dump())
    db.add(agency)
    db.commit()
    db.refresh(agency)
    
    log_action(
        db,
        actor_id=current_user.id,
        entity_type="agency",
        action="create",
        entity_id=str(agency.id),
        new_data=body.model_dump()
    )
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
    
    from app.services.audit_service import log_action
    log_action(
        db,
        actor_id=current_user.id,
        entity_type="agency",
        action="update",
        entity_id=str(agency_id),
        new_data=body.model_dump(exclude_unset=True)
    )
    return success_response(agency)


from app.schemas.system import SystemConfigCreate, SystemConfigUpdate, SystemConfigOut


@router.get("/config", response_model=PaginatedResponseEnvelope[SystemConfigOut], summary="List system configs")
async def list_configs(
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.system import SystemConfig
    q = db.query(SystemConfig)
    total = q.count()
    items = q.offset(pagination.offset).limit(pagination.page_size).all()
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.post("/config", response_model=ResponseEnvelope[SystemConfigOut], status_code=201, summary="Create system config")
async def create_config(
    body: SystemConfigCreate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.system import SystemConfig
    from app.core.exceptions import DuplicateResourceError
    
    if db.query(SystemConfig).filter(SystemConfig.setting_key == body.setting_key).first():
        raise DuplicateResourceError("SystemConfig", body.setting_key)
        
    config = SystemConfig(**body.model_dump())
    db.add(config)
    db.commit()
    db.refresh(config)
    return success_response(config)


@router.put("/config/{config_id}", response_model=ResponseEnvelope[SystemConfigOut], summary="Update system config")
async def update_config(
    config_id: UUID,
    body: SystemConfigUpdate,
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    from app.models.system import SystemConfig
    from app.core.exceptions import ResourceNotFoundError
    
    config = db.query(SystemConfig).filter(SystemConfig.id == config_id).first()
    if not config:
        raise ResourceNotFoundError("SystemConfig", config_id)
        
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(config, k, v)
        
    db.commit()
    db.refresh(config)
    
    from app.services.audit_service import log_action
    log_action(
        db,
        actor_id=current_user.id,
        entity_type="system_config",
        action="update",
        entity_id=str(config.id),
        new_data=body.model_dump(exclude_unset=True)
    )
    return success_response(config)


@router.get("/health/deep", summary="Deep health check (DB, Redis, MinIO)")
async def deep_health(
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
    redis_client: Any = Depends(get_redis)
) -> dict:
    import time
    start_time = time.time()
    
    health = {
        "database": {"status": "down", "latency_ms": 0},
        "redis": {"status": "down", "ping_ms": 0},
        "minio": {"status": "down"},
        "system": {"version": "1.0.0", "uptime_ms": 0} # Placeholder for actual uptime
    }
    
    # DB check
    try:
        t0 = time.time()
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        health["database"]["status"] = "up"
        health["database"]["latency_ms"] = round((time.time() - t0) * 1000, 2)
    except Exception as e:
        logger.error(f"Deep health DB failed: {e}")
        
    # Redis check
    try:
        t0 = time.time()
        if redis_client.ping():
            health["redis"]["status"] = "up"
            health["redis"]["ping_ms"] = round((time.time() - t0) * 1000, 2)
    except Exception as e:
        logger.error(f"Deep health Redis failed: {e}")
        
    # MinIO check
    try:
        t0 = time.time()
        if minio_client.health_check():
            health["minio"]["status"] = "up"
            health["minio"]["latency_ms"] = round((time.time() - t0) * 1000, 2)
    except Exception as e:
        logger.error(f"Deep health MinIO failed: {e}")
        
    from datetime import datetime
    overall = "ok" if all(v.get("status") == "up" for k, v in health.items() if k != "system") else "degraded"
    
    return success_response({
        "status": overall,
        "total_check_time_ms": round((time.time() - start_time) * 1000, 2),
        "server_time": datetime.now().isoformat(),
        "components": health
    })
