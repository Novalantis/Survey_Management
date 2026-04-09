"""User service – CRUD and bulk operations."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleError,
    DuplicateResourceError,
    PermissionDeniedError,
    ResourceNotFoundError,
)
from app.core.role_config import (
    ADMIN_SIDE_ROLES,
    ROLE_ADMIN_A,
    ROLE_ADMIN_B,
    ROLE_CREATE_MATRIX,
    ROLE_DEFINITIONS,
    ROLE_ENUM_VALUES,
    ROLE_SUPER_ADMIN,
    ROLE_SURVEYOR,
    ROLE_SURVEY_SUPERVISOR,
    get_role_description,
    get_role_permissions,
)
from app.core.security import hash_password
from app.repositories.user_repo import UserRepository, RoleRepository
from app.schemas.user import (
    AdminUserCreate,
    BootstrapSuperAdminRequest,
    BulkCreateRequest,
    BulkCreateResult,
    UserCreate,
    UserUpdate,
)

logger = logging.getLogger(__name__)

def _ensure_core_roles(db: Session) -> None:
    role_repo = RoleRepository(db)
    existing = {role.role_name for role in role_repo.get_all_roles()}
    missing = [role_name for role_name in ROLE_ENUM_VALUES if role_name not in existing]
    for role_name in missing:
        role_repo.create(
            {
                "role_name": role_name,
                "permissions": get_role_permissions(role_name),
                "description": get_role_description(role_name),
            }
        )
    for role in role_repo.get_all_roles():
        if role.role_name in ROLE_DEFINITIONS:
            role.permissions = get_role_permissions(role.role_name)
            role.description = get_role_description(role.role_name)
    if missing:
        db.commit()
    elif existing:
        db.commit()


def _get_target_role(role_id: int, db: Session):
    role_repo = RoleRepository(db)
    role = role_repo.get_by_id(role_id)
    if not role:
        raise BusinessRuleError(f"Role id '{role_id}' does not exist")
    return role


def _assert_can_manage_role(current_user: Any, target_role_name: str) -> None:
    actor_role = current_user.role.role_name
    allowed_roles = ROLE_CREATE_MATRIX.get(actor_role, set())
    if target_role_name not in allowed_roles:
        raise PermissionDeniedError(
            f"Role '{actor_role}' cannot create or manage users with role '{target_role_name}'"
        )


def _assert_can_view_user(current_user: Any, target_user: Any) -> None:
    actor_role = current_user.role.role_name
    if current_user.id == target_user.id:
        return
    if actor_role == ROLE_SUPER_ADMIN:
        return
    if actor_role == ROLE_ADMIN_A and target_user.role.role_name in {ROLE_SUPER_ADMIN, ROLE_ADMIN_A}:
        raise PermissionDeniedError("Admin A cannot access Super Admin or peer Admin A users")


def list_users(
    current_user: Any,
    db: Session,
    page: int = 1,
    page_size: int = 20,
    role: str | None = None,
    region_id: UUID | None = None,
    status: str | None = None,
    search: str | None = None,
) -> tuple[list[Any], int]:
    repo = UserRepository(db)
    allowed_roles: list[str] | None = None
    if current_user.role.role_name == ROLE_ADMIN_A:
        allowed_roles = [ROLE_ADMIN_B, ROLE_SURVEY_SUPERVISOR, ROLE_SURVEYOR]
    return repo.list_users(page, page_size, role, region_id, status, search, allowed_roles)


def get_user_by_id(user_id: UUID, db: Session, current_user: Any | None = None) -> Any:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    if current_user is not None:
        _assert_can_view_user(current_user, user)
    return user


def create_user(data: UserCreate, current_user: Any, db: Session) -> Any:
    _ensure_core_roles(db)
    repo = UserRepository(db)
    if repo.email_exists(data.email):
        raise DuplicateResourceError(f"Email {data.email} already exists")
    if repo.phone_exists(data.phone):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")
    target_role = _get_target_role(data.role_id, db)
    _assert_can_manage_role(current_user, target_role.role_name)

    user_data = data.model_dump()
    user_data["password_hash"] = hash_password(user_data.pop("password"))
    
    user = repo.create(user_data)
    db.commit()
    logger.info("User created: user_id=%s role_id=%s", user.id, user.role_id)
    return user


def bulk_create_users(data: BulkCreateRequest, current_user: Any, db: Session) -> BulkCreateResult:
    _ensure_core_roles(db)
    repo = UserRepository(db)
    created = 0
    failed = 0
    errors = []
    default_role = _get_target_role(data.default_role_id, db)
    _assert_can_manage_role(current_user, default_role.role_name)

    for user_data in data.users:
        try:
            if repo.email_exists(user_data.email):
                raise DuplicateResourceError(f"Email {user_data.email} already exists")
            if repo.phone_exists(user_data.phone):
                raise DuplicateResourceError(f"Phone {user_data.phone} already exists")

            db_data = user_data.model_dump()
            target_role = _get_target_role(db_data["role_id"], db)
            _assert_can_manage_role(current_user, target_role.role_name)
            db_data["password_hash"] = hash_password(db_data.pop("password"))
            if "role_id" not in db_data or not db_data["role_id"]:
                db_data["role_id"] = data.default_role_id

            repo.create(db_data)
            created += 1
        except Exception as e:
            failed += 1
            errors.append({"email": user_data.email, "error": str(e)})

    db.commit()
    return BulkCreateResult(created=created, failed=failed, errors=errors)


def update_user(user_id: UUID, data: UserUpdate, db: Session, current_user: Any | None = None) -> Any:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    if current_user is not None:
        _assert_can_view_user(current_user, user)

    if data.phone and repo.phone_exists(data.phone, exclude_id=user_id):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")

    update_data = data.model_dump(exclude_unset=True)
    updated_user = repo.update(user, update_data)
    db.commit()
    return updated_user


def deactivate_user(user_id: UUID, db: Session) -> None:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    
    repo.soft_delete(user)
    db.commit()
    logger.info("User deactivated: user_id=%s", user_id)


def get_user_assignments(user_id: UUID, db: Session, page: int = 1, page_size: int = 20) -> tuple[list[Any], int]:
    from app.repositories.survey_repo import SurveyAssignmentRepository
    repo = SurveyAssignmentRepository(db)
    return repo.list_by_user(user_id, page, page_size)


def create_admin_user(data: AdminUserCreate, current_user: Any, db: Session) -> Any:
    _ensure_core_roles(db)
    role_repo = RoleRepository(db)
    target_role = role_repo.get_by_name(data.role_name)
    if not target_role:
        raise BusinessRuleError(f"Role '{data.role_name}' does not exist")
    _assert_can_manage_role(current_user, target_role.role_name)

    return create_user(
        UserCreate(
            name=data.name,
            email=data.email,
            phone=data.phone,
            password=data.password,
            role_id=target_role.id,
            region_id=data.region_id,
            agency_id=data.agency_id,
        ),
        current_user,
        db,
    )


def list_admin_users(current_user: Any, db: Session, page: int = 1, page_size: int = 20) -> tuple[list[Any], int]:
    if current_user.role.role_name != ROLE_SUPER_ADMIN:
        raise PermissionDeniedError("Only Super Admin can inspect all admin-side users")
    repo = UserRepository(db)
    return repo.list_users(
        page=page,
        page_size=page_size,
        allowed_roles=list(ADMIN_SIDE_ROLES),
    )


def bootstrap_super_admin(data: BootstrapSuperAdminRequest, db: Session) -> Any:
    _ensure_core_roles(db)
    repo = UserRepository(db)
    role_repo = RoleRepository(db)
    super_admin_role = role_repo.get_by_name(ROLE_SUPER_ADMIN)
    if not super_admin_role:
        raise BusinessRuleError("Super Admin role is not available")
    if repo.email_exists(data.email):
        raise DuplicateResourceError(f"Email {data.email} already exists")
    if repo.phone_exists(data.phone):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")
    existing_super_admins, count = repo.list_users(role=ROLE_SUPER_ADMIN, page=1, page_size=1)
    if count > 0:
        raise BusinessRuleError("A Super Admin already exists. Use authenticated admin creation instead.")

    user = repo.create(
        {
            "name": data.name,
            "email": data.email,
            "phone": data.phone,
            "password_hash": hash_password(data.password),
            "role_id": super_admin_role.id,
            "status": "active",
        }
    )
    db.commit()
    logger.info("Bootstrap Super Admin created: user_id=%s", user.id)
    return user
