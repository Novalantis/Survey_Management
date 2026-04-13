"""User repository."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, Role
from app.repositories.base_repo import BaseRepository


class UserRepository(BaseRepository[User]):
    def __init__(self, db: Session) -> None:
        super().__init__(User, db)

    def get_by_email(self, email: str) -> User | None:
        return self._base_query().filter(User.email == email).first()

    def get_by_phone(self, phone: str) -> User | None:
        return self._base_query().filter(User.phone == phone).first()

    def get_by_email_or_phone(self, identifier: str) -> User | None:
        return (
            self._base_query()
            .filter(or_(User.email == identifier, User.phone == identifier))
            .first()
        )

    def list_users(
        self,
        page: int = 1,
        page_size: int = 20,
        role: str | None = None,
        region_id: UUID | None = None,
        status: str | None = None,
        search: str | None = None,
        allowed_roles: list[str] | None = None,
    ) -> tuple[list[User], int]:
        q = self._base_query()
        if role or allowed_roles:
            q = q.join(User.role)
        if role:
            q = q.filter(Role.role_name == role)
        if allowed_roles:
            q = q.filter(Role.role_name.in_(allowed_roles))
        if region_id:
            q = q.filter(User.region_id == region_id)
        if status:
            q = q.filter(User.status == status)
        if search:
            pattern = f"%{search}%"
            q = q.filter(
                or_(
                    User.name.ilike(pattern),
                    User.email.ilike(pattern),
                    User.phone.ilike(pattern),
                )
            )
        total = q.count()
        items = q.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def email_exists(self, email: str, exclude_id: UUID | None = None) -> bool:
        q = self._base_query().filter(User.email == email)
        if exclude_id:
            q = q.filter(User.id != exclude_id)
        return q.count() > 0

    def active_user_exists(self) -> bool:
        return self._base_query().filter(User.is_deleted.is_(False)).count() > 0

    def phone_exists(self, phone: str, exclude_id: UUID | None = None) -> bool:
        q = self._base_query().filter(User.phone == phone)
        if exclude_id:
            q = q.filter(User.id != exclude_id)
        return q.count() > 0


class RoleRepository(BaseRepository[Role]):
    def __init__(self, db: Session) -> None:
        super().__init__(Role, db)

    def _base_query(self):
        return self.db.query(self.model)

    def get_by_name(self, name: str) -> Role | None:
        return self._base_query().filter(Role.role_name == name).first()

    def get_all_roles(self) -> list[Role]:
        return self._base_query().all()

    def get_by_id(self, role_id: int) -> Role | None:
        return self._base_query().filter(Role.id == role_id).first()
