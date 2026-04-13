"""Generic base repository – all queries filter is_deleted=False."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Generic, Type, TypeVar
from uuid import UUID

from sqlalchemy import func, inspect
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Session) -> None:
        self.model = model
        self.db = db

    def _base_query(self):
        """Base query that filters soft-deleted records if the model supports it."""
        q = self.db.query(self.model)
        if hasattr(self.model, "is_deleted"):
            q = q.filter(self.model.is_deleted.is_(False))  # type: ignore[union-attr]
        return q

    def get_by_id(self, id: UUID) -> ModelType | None:
        return self._base_query().filter(self.model.id == id).first()  # type: ignore[union-attr]

    def get_all(
        self,
        filters: dict[str, Any] | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[ModelType], int]:
        q = self._base_query()
        if filters:
            for key, value in filters.items():
                if value is not None and hasattr(self.model, key):
                    q = q.filter(getattr(self.model, key) == value)
        total = q.count()
        items = q.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def create(self, data: dict[str, Any]) -> ModelType:
        instance = self.model(**data)  # type: ignore[call-arg]
        self.db.add(instance)
        self.db.flush()
        return instance

    def update(self, instance: ModelType, data: dict[str, Any]) -> ModelType:
        for key, value in data.items():
            if value is not None:
                setattr(instance, key, value)
        self.db.flush()
        return instance

    def soft_delete(self, instance: ModelType) -> None:
        if hasattr(instance, "is_deleted"):
            instance.is_deleted = True  # type: ignore[attr-defined]
            instance.deleted_at = datetime.now(timezone.utc)  # type: ignore[attr-defined]
            self.db.flush()
