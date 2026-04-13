"""Approval repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from app.models.approval import Approval
from app.repositories.base_repo import BaseRepository


class ApprovalRepository(BaseRepository[Approval]):
    def __init__(self, db: Session) -> None:
        super().__init__(Approval, db)

    def _base_query(self):
        return self.db.query(self.model)

    def get_by_response_id(self, response_id: UUID) -> Approval | None:
        return (
            self._base_query()
            .options(joinedload(Approval.reviewer))
            .filter(Approval.response_id == response_id)
            .order_by(Approval.reviewed_at.desc())
            .first()
        )

    def get_history(self, response_id: UUID) -> list[Approval]:
        return (
            self._base_query()
            .options(joinedload(Approval.reviewer))
            .filter(Approval.response_id == response_id)
            .order_by(Approval.reviewed_at.asc())
            .all()
        )
