"""Question service."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ResourceNotFoundError
from app.repositories.question_repo import QuestionRepository
from app.repositories.survey_repo import SurveyRepository
from app.schemas.question import QuestionCreate, QuestionUpdate
from app.services.audit_service import log_action

logger = logging.getLogger(__name__)


def add_question(
    survey_id: UUID, 
    data: QuestionCreate, 
    db: Session,
    actor_id: UUID | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    survey_repo = SurveyRepository(db)
    survey = survey_repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    if survey.status != "draft":
        raise BusinessRuleError("Can only add questions to draft surveys")

    q_repo = QuestionRepository(db)
    opt_data = [opt.model_dump() for opt in data.options]
    q_dict = data.model_dump(exclude={"options"})
    q_dict["survey_id"] = survey_id
    
    question = q_repo.create_with_options(q_dict, opt_data)
    db.commit()
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="question",
        action="add",
        entity_id=str(question.id),
        new_data=data.model_dump(),
        ip_address=ip_address,
        user_agent=user_agent
    )
    return q_repo.get_with_options(question.id)


def list_questions(survey_id: UUID, db: Session) -> list[Any]:
    q_repo = QuestionRepository(db)
    return q_repo.list_by_survey(survey_id)


def update_question(
    survey_id: UUID, 
    question_id: UUID, 
    data: QuestionUpdate, 
    db: Session,
    actor_id: UUID | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    q_repo = QuestionRepository(db)
    question = q_repo.get_by_id(question_id)
    if not question or question.survey_id != survey_id:
        raise ResourceNotFoundError("Question", question_id)

    survey_repo = SurveyRepository(db)
    survey = survey_repo.get_by_id(survey_id)
    if survey and survey.status != "draft":
        raise BusinessRuleError("Can only edit questions in draft surveys")

    update_data = data.model_dump(exclude_unset=True)
    q_repo.update(question, update_data)
    db.commit()
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="question",
        action="update",
        entity_id=str(question_id),
        new_data=update_data,
        ip_address=ip_address,
        user_agent=user_agent
    )
    return q_repo.get_with_options(question_id)


def delete_question(
    survey_id: UUID, 
    question_id: UUID, 
    db: Session,
    actor_id: UUID | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> None:
    survey_repo = SurveyRepository(db)
    survey = survey_repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    if survey.status != "draft":
        raise BusinessRuleError("Can only delete questions from draft surveys")

    q_repo = QuestionRepository(db)
    q_repo.delete_by_id(question_id)
    db.commit()
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="question",
        action="delete",
        entity_id=str(question_id),
        ip_address=ip_address,
        user_agent=user_agent
    )


def reorder_questions(
    survey_id: UUID, 
    orders: list[dict], 
    db: Session,
    actor_id: UUID | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> list[Any]:
    survey_repo = SurveyRepository(db)
    survey = survey_repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    if survey.status != "draft":
        raise BusinessRuleError("Can only reorder questions in draft surveys")

    q_repo = QuestionRepository(db)
    # verify all questions belong to this survey
    all_qs = {str(q.id) for q in q_repo.list_by_survey(survey_id)}
    for order in orders:
        if str(order["question_id"]) not in all_qs:
            raise BusinessRuleError(f"Question {order['question_id']} does not belong to survey {survey_id}")

    q_repo.bulk_update_order(orders)
    db.commit()
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="question",
        action="reorder",
        entity_id=str(survey_id),
        new_data={"orders": orders},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return q_repo.list_by_survey(survey_id)
