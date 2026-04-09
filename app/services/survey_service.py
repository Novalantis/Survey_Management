"""Survey service – CRUD, versioning, assignments."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError
from app.repositories.survey_repo import SurveyRepository, SurveyAssignmentRepository
from app.schemas.survey import SurveyCreate, SurveyUpdate, AssignRequest, AssignResult
from app.schemas.question import QuestionCreate

logger = logging.getLogger(__name__)


def create_survey(data: SurveyCreate, created_by_id: UUID, db: Session) -> Any:
    repo = SurveyRepository(db)
    
    survey_data = {"title": data.title, "description": data.description, "created_by": created_by_id, "version": 1}
    survey = repo.create(survey_data)
    
    if data.questions:
        from app.repositories.question_repo import QuestionRepository
        q_repo = QuestionRepository(db)
        for q_data in data.questions:
            opt_data = [opt.model_dump() for opt in q_data.options]
            q_dict = q_data.model_dump(exclude={"options"})
            q_dict["survey_id"] = survey.id
            q_repo.create_with_options(q_dict, opt_data)
            
    db.commit()
    logger.info("Survey created: %s", survey.id)
    # Refresh to get questions
    return repo.get_with_questions(survey.id)


def list_surveys(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    status: str | None = None,
    search: str | None = None,
    created_by: UUID | None = None,
) -> tuple[list[Any], int]:
    repo = SurveyRepository(db)
    return repo.list_surveys(page, page_size, status, search, created_by)


def get_assigned_surveys_for_user(
    user_id: UUID, db: Session, page: int = 1, page_size: int = 20, status: str | None = None
) -> tuple[list[Any], int]:
    repo = SurveyRepository(db)
    return repo.get_assigned_surveys(user_id, page, page_size, status)


def get_survey_detail(survey_id: UUID, db: Session) -> Any:
    repo = SurveyRepository(db)
    survey = repo.get_with_questions(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    return survey


def update_survey(survey_id: UUID, data: SurveyUpdate, db: Session) -> Any:
    repo = SurveyRepository(db)
    old_survey = repo.get_with_questions(survey_id)
    if not old_survey:
        raise ResourceNotFoundError("Survey", survey_id)

    # Versioning: Create new survey, set parent to old
    new_survey_data = {
        "title": data.title if data.title is not None else old_survey.title,
        "description": data.description if data.description is not None else old_survey.description,
        "created_by": old_survey.created_by,
        "status": data.status if data.status is not None else old_survey.status,
        "version": old_survey.version + 1,
        "parent_survey_id": old_survey.id,
    }
    
    new_survey = repo.create(new_survey_data)
    
    # Deep copy questions
    from app.repositories.question_repo import QuestionRepository
    q_repo = QuestionRepository(db)
    
    question_remap = {} # old_id -> new_id to map linked_question_id later
    
    for old_q in old_survey.questions:
        q_dict = {
            "survey_id": new_survey.id,
            "question_text": old_q.question_text,
            "type": old_q.type,
            "required": old_q.required,
            "order_index": old_q.order_index,
            "linked_question_id": old_q.linked_question_id, # Will update in pass 2
            "trigger_value": old_q.trigger_value,
            "metadata_json": old_q.metadata_json,
        }
        opt_data = [{"option_text": opt.option_text, "value": opt.value, "order_index": opt.order_index} for opt in old_q.options]
        new_q = q_repo.create_with_options(q_dict, opt_data)
        question_remap[old_q.id] = new_q.id
        
    # Pass 2: update linked_question_ids
    for old_q in old_survey.questions:
        if old_q.linked_question_id and old_q.linked_question_id in question_remap:
            new_q_id = question_remap[old_q.id]
            new_linked_id = question_remap[old_q.linked_question_id]
            q_repo.update(q_repo.get_by_id(new_q_id), {"linked_question_id": new_linked_id})

    # Archive old survey
    repo.update(old_survey, {"status": "archived"})
    db.commit()
    
    logger.info("Survey versioned: old=%s new=%s v=%s", old_survey.id, new_survey.id, new_survey.version)
    return repo.get_with_questions(new_survey.id)


def archive_survey(survey_id: UUID, db: Session) -> None:
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    repo.update(survey, {"status": "archived"})
    db.commit()


def get_version_history(survey_id: UUID, db: Session) -> list[Any]:
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    return repo.get_version_history(survey_id)


def assign_survey(
    survey_id: UUID, data: AssignRequest, assigned_by_id: UUID, db: Session
) -> AssignResult:
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)

    assignment_repo = SurveyAssignmentRepository(db)
    assigned_count = 0
    skipped_count = 0
    
    from sqlalchemy.dialects.postgresql import insert
    from app.models.survey import SurveyAssignment
    
    for assignee_id in data.assignee_ids:
        stmt = insert(SurveyAssignment).values(
            survey_id=survey_id,
            assigned_to=assignee_id,
            assigned_by=assigned_by_id,
            assignment_type=data.assignment_type,
            due_date=data.due_date,
        ).on_conflict_do_nothing(index_elements=['survey_id', 'assigned_to'])
        
        result = db.execute(stmt)
        if result.rowcount > 0:
            assigned_count += 1
        else:
            skipped_count += 1

    db.commit()
    
    # Fetch newly created rules to return
    assignments, _ = assignment_repo.list_by_survey(survey_id, page=1, page_size=1000)
    
    return AssignResult(
        assigned=assigned_count,
        skipped_duplicates=skipped_count,
        assignments=assignments
    )


def get_survey_assignments(
    survey_id: UUID, db: Session, page: int = 1, page_size: int = 20, status: str | None = None
) -> tuple[list[Any], int]:
    repo = SurveyAssignmentRepository(db)
    return repo.list_by_survey(survey_id, page, page_size, status)


def get_survey_response_summary(survey_id: UUID, db: Session) -> dict:
    from app.repositories.response_repo import ResponseRepository
    repo = SurveyRepository(db)
    if not repo.get_by_id(survey_id):
        raise ResourceNotFoundError("Survey", survey_id)
        
    res_repo = ResponseRepository(db)
    counts = res_repo.count_by_status(survey_id=survey_id)
    
    total = counts["total"]
    completion_rate = (counts["submitted"] + counts["approved"] + counts["rejected"]) / total if total > 0 else 0
    
    return {
        "total": total,
        "submitted": counts["submitted"],
        "approved": counts["approved"],
        "rejected": counts["rejected"],
        "pending": counts["submitted"], # same as submitted for now
        "completion_rate": completion_rate
    }
