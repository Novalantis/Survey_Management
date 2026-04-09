"""Question repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session, selectinload

from app.models.survey import Question, QuestionOption
from app.repositories.base_repo import BaseRepository


class QuestionRepository(BaseRepository[Question]):
    def __init__(self, db: Session) -> None:
        super().__init__(Question, db)

    def _base_query(self):
        return self.db.query(self.model)

    def list_by_survey(self, survey_id: UUID) -> list[Question]:
        return (
            self._base_query()
            .filter(Question.survey_id == survey_id)
            .options(selectinload(Question.options))
            .order_by(Question.order_index.asc())
            .all()
        )

    def get_with_options(self, question_id: UUID) -> Question | None:
        return (
            self._base_query()
            .options(selectinload(Question.options))
            .filter(Question.id == question_id)
            .first()
        )

    def delete_by_id(self, question_id: UUID) -> None:
        q = self._base_query().filter(Question.id == question_id).first()
        if q:
            self.db.delete(q)
            self.db.flush()

    def bulk_update_order(self, orders: list[dict]) -> None:
        for item in orders:
            self.db.query(Question).filter(Question.id == item["question_id"]).update(
                {"order_index": item["order_index"]}
            )
        self.db.flush()

    def create_with_options(self, question_data: dict, options_data: list[dict]) -> Question:
        question = Question(**question_data)
        self.db.add(question)
        self.db.flush()

        for opt_data in options_data:
            opt_data["question_id"] = question.id
            option = QuestionOption(**opt_data)
            self.db.add(option)
        self.db.flush()
        return question
