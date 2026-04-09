"""Media repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.response import Media
from app.repositories.base_repo import BaseRepository


class MediaRepository(BaseRepository[Media]):
    def __init__(self, db: Session) -> None:
        super().__init__(Media, db)

    def _base_query(self):
        return self.db.query(self.model)

    def list_by_response(self, response_id: UUID) -> list[Media]:
        return self._base_query().filter(Media.response_id == response_id).all()

    def get_by_id_typed(self, media_id: UUID) -> Media | None:
        return self._base_query().filter(Media.id == media_id).first()
