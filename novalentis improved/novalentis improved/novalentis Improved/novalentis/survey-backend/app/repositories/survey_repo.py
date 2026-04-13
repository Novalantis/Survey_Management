"""Survey repository."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.survey import Survey, Question, QuestionOption, SurveyAssignment
from app.repositories.base_repo import BaseRepository


class SurveyRepository(BaseRepository[Survey]):
    def __init__(self, db: Session) -> None:
        super().__init__(Survey, db)

    def list_surveys(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        search: str | None = None,
        created_by: UUID | None = None,
        region_id: UUID | None = None,
    ) -> tuple[list[Survey], int]:
        q = self._base_query()
        if status:
            q = q.filter(Survey.status == status)
        if search:
            pattern = f"%{search}%"
            q = q.filter(or_(Survey.title.ilike(pattern), Survey.description.ilike(pattern)))
        if created_by:
            q = q.filter(Survey.created_by == created_by)
        total = q.count()
        items = (
            q.options(selectinload(Survey.questions))
            .order_by(Survey.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def get_with_questions(self, survey_id: UUID) -> Survey | None:
        return (
            self._base_query()
            .options(
                selectinload(Survey.questions).selectinload(Question.options),
            )
            .filter(Survey.id == survey_id)
            .first()
        )

    def get_version_history(self, survey_id: UUID) -> list[Survey]:
        """Get all versions by walking parent chain."""
        versions = []
        current = self.get_by_id(survey_id)
        while current:
            versions.append(current)
            if current.parent_survey_id:
                current = self.db.query(Survey).filter(Survey.id == current.parent_survey_id).first()
            else:
                break
        return versions

    def get_assigned_surveys(
        self,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
    ) -> tuple[list[Survey], int]:
        q = (
            self._base_query()
            .join(SurveyAssignment, SurveyAssignment.survey_id == Survey.id)
            .filter(SurveyAssignment.assigned_to == user_id)
            .filter(SurveyAssignment.status == "active")
            .filter(Survey.status == "active")
        )
        if status:
            q = q.filter(Survey.status == status)
        total = q.count()
        items = (
            q.options(
                selectinload(Survey.questions).selectinload(Question.options),
            )
            .order_by(Survey.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total


class SurveyAssignmentRepository(BaseRepository[SurveyAssignment]):
    def __init__(self, db: Session) -> None:
        super().__init__(SurveyAssignment, db)

    def _base_query(self):
        return self.db.query(self.model)

    def get_assignment(self, survey_id: UUID, user_id: UUID) -> SurveyAssignment | None:
        return (
            self._base_query()
            .filter(
                SurveyAssignment.survey_id == survey_id,
                SurveyAssignment.assigned_to == user_id,
            )
            .first()
        )

    def list_by_survey(
        self, survey_id: UUID, page: int = 1, page_size: int = 20, status: str | None = None
    ) -> tuple[list[SurveyAssignment], int]:
        q = self._base_query().filter(SurveyAssignment.survey_id == survey_id)
        if status:
            q = q.filter(SurveyAssignment.status == status)
        total = q.count()
        items = q.offset((page - 1) * page_size).limit(page_size).all()
        return items, total

    def list_by_user(
        self, user_id: UUID, page: int = 1, page_size: int = 20
    ) -> tuple[list[SurveyAssignment], int]:
        q = self._base_query().filter(SurveyAssignment.assigned_to == user_id)
        total = q.count()
        items = q.offset((page - 1) * page_size).limit(page_size).all()
        return items, total
