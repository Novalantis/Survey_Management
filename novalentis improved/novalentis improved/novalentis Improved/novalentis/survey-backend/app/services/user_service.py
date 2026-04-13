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
from app.core.dependencies import check_data_scope
from app.services.authz_service import Authorizer
from app.core.security import hash_password
from app.models.user import ROLE_ENUM_VALUES
from app.repositories.user_repo import UserRepository, RoleRepository
from app.services.audit_service import log_action
from app.schemas.user import (
    AdminUserCreate,
    BootstrapSuperAdminRequest,
    BulkCreateRequest,
    BulkCreateResult,
    UserCreate,
    UserUpdate,
)

logger = logging.getLogger(__name__)

ADMIN_SIDE_ROLES = {"super_admin", "admin_a", "admin_b", "supervisor"}
ROLE_CREATE_MATRIX = {
    "super_admin": {"super_admin", "admin_a", "admin_b", "supervisor", "surveyor", "agency"},
    "admin_a": {"admin_b", "supervisor", "surveyor", "agency"},
}


def _ensure_core_roles(db: Session) -> None:
    role_repo = RoleRepository(db)
    existing = {role.role_name for role in role_repo.get_all_roles()}
    missing = [role_name for role_name in ROLE_ENUM_VALUES if role_name not in existing]
    for role_name in missing:
        role_repo.create({"role_name": role_name, "permissions": {}, "description": f"Auto-created role {role_name}"})
    if missing:
        db.flush()


def _get_target_role(role_id: int, db: Session):
    role_repo = RoleRepository(db)
    role = role_repo.get_by_id(role_id)
    if not role:
        raise BusinessRuleError(f"Role id '{role_id}' does not exist")
    return role


# Removed internal helpers in favor of Authorizer service


# Removed internal helpers in favor of Authorizer service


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
    
    # Enforce role scoping for listing
    if current_user.role.role_name == "admin_a":
        allowed_roles = ["admin_b", "supervisor", "surveyor", "agency"]
    elif current_user.role.role_name in ("admin_b", "supervisor"):
        allowed_roles = ["supervisor", "surveyor", "agency"]
        region_id = current_user.region_id # Force region scope for non-global admins
    elif current_user.role.role_name == "surveyor":
        # Surveyors shouldn't list users generally, or only themselves
        return [current_user], 1

    return repo.list_users(page, page_size, role, region_id, status, search, allowed_roles)


def get_user_by_id(user_id: UUID, db: Session, current_user: Any | None = None) -> Any:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    if current_user is not None:
        Authorizer.assert_can_manage_user(current_user, user)
    return user


def create_user(
    data: UserCreate, 
    current_user: Any, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    _ensure_core_roles(db)
    repo = UserRepository(db)
    if repo.email_exists(data.email):
        raise DuplicateResourceError(f"Email {data.email} already exists")
    if repo.phone_exists(data.phone):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")
    target_role = _get_target_role(data.role_id, db)
    
    # Create a mock user object for scope check or just check role
    from app.models.user import User
    temp_user = User(role=target_role, region_id=data.region_id)
    Authorizer.assert_can_manage_user(current_user, temp_user)

    user_data = data.model_dump()
    user_data["password_hash"] = hash_password(user_data.pop("password"))
    
    user = repo.create(user_data)
    db.commit()
    logger.info("User created: user_id=%s role_id=%s", user.id, user.role_id)
    
    log_action(
        db,
        actor_id=current_user.id,
        entity_type="user",
        action="create",
        entity_id=str(user.id),
        new_data=data.model_dump(exclude={"password"}),
        ip_address=ip_address,
        user_agent=user_agent
    )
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
            from app.models.user import User
            temp_user = User(role=target_role, region_id=db_data.get("region_id"))
            Authorizer.assert_can_manage_user(current_user, temp_user)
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


def update_user(
    user_id: UUID, 
    data: UserUpdate, 
    db: Session, 
    current_user: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    if current_user is not None:
        Authorizer.assert_can_manage_user(current_user, user)

    if data.phone and repo.phone_exists(data.phone, exclude_id=user_id):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")

    old_data = {
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "status": user.status,
        "role_id": user.role_id
    }
    update_data = data.model_dump(exclude_unset=True)
    updated_user = repo.update(user, update_data)
    db.commit()
    
    log_action(
        db,
        actor_id=current_user.id if current_user else None,
        entity_type="user",
        action="update",
        entity_id=str(user_id),
        old_data=old_data,
        new_data=update_data,
        ip_address=ip_address,
        user_agent=user_agent
    )
    return updated_user


def deactivate_user(
    user_id: UUID, 
    db: Session, 
    current_user: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> None:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    
    repo.soft_delete(user)
    db.commit()
    logger.info("User deactivated: user_id=%s", user_id)
    
    log_action(
        db,
        actor_id=current_user.id if current_user else None,
        entity_type="user",
        action="deactivate",
        entity_id=str(user_id),
        ip_address=ip_address,
        user_agent=user_agent
    )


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
    if current_user.role.role_name != "super_admin":
        raise PermissionDeniedError("Only Super Admin can inspect all admin-side users")
    repo = UserRepository(db)
    return repo.list_users(
        page=page,
        page_size=page_size,
        allowed_roles=["super_admin", "admin_a", "admin_b", "supervisor"],
    )


def bootstrap_super_admin(
    data: BootstrapSuperAdminRequest, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    _ensure_core_roles(db)
    repo = UserRepository(db)
    role_repo = RoleRepository(db)
    super_admin_role = role_repo.get_by_name("super_admin")
    if not super_admin_role:
        raise BusinessRuleError("Super Admin role is not available")
    if repo.email_exists(data.email):
        raise DuplicateResourceError(f"Email {data.email} already exists")
    if repo.phone_exists(data.phone):
        raise DuplicateResourceError(f"Phone {data.phone} already exists")
    existing_super_admins, count = repo.list_users(role="super_admin", page=1, page_size=1)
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
    
    log_action(
        db,
        actor_id=None,
        entity_type="user",
        action="bootstrap",
        entity_id=str(user.id),
        new_data=data.model_dump(exclude={"password"}),
        ip_address=ip_address,
        user_agent=user_agent
    )
    return user


def update_user_status(
    user_id: UUID, 
    status: str, 
    db: Session,
    current_user: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    user = repo.update(user, {"status": status})
    if status == "inactive":
        user.is_deleted = True
    else:
        user.is_deleted = False
    db.commit()
    logger.info("User %s status changed to %s", user_id, status)
    
    log_action(
        db,
        actor_id=current_user.id if current_user else None,
        entity_type="user",
        action="status_change",
        entity_id=str(user_id),
        new_data={"status": status},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return user


def update_user_role(
    user_id: UUID, 
    role_name: str, 
    db: Session,
    current_user: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    repo = UserRepository(db)
    role_repo = RoleRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    
    target_role = role_repo.get_by_name(role_name)
    if not target_role:
        raise BusinessRuleError(f"Role '{role_name}' does not exist")
    
    user = repo.update(user, {"role_id": target_role.id})
    db.commit()
    logger.info("User %s role changed to %s", user_id, role_name)
    
    log_action(
        db,
        actor_id=current_user.id if current_user else None,
        entity_type="user",
        action="role_change",
        entity_id=str(user_id),
        new_data={"role": role_name},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return user


def reset_user_password(user_id: UUID, new_password: str, db: Session) -> None:
    repo = UserRepository(db)
    user = repo.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundError("User", user_id)
    
    repo.update(user, {"password_hash": hash_password(new_password)})
    db.commit()
    logger.info("User %s password reset successfully", user_id)
