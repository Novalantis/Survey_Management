"""Survey service – CRUD, versioning, assignments."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError
from app.schemas.survey import SurveyCreate, SurveyUpdate, AssignRequest, AssignResult
from app.schemas.question import QuestionCreate
from app.core.dependencies import check_data_scope
from app.services.authz_service import Authorizer
from app.services.audit_service import log_action

logger = logging.getLogger(__name__)


def create_survey(
    data: SurveyCreate, 
    created_by_id: UUID, 
    db: Session,
    current_user: Any = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    if current_user:
        Authorizer.assert_can_manage_survey(current_user, None)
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
    
    log_action(
        db,
        actor_id=created_by_id,
        entity_type="survey",
        action="create",
        entity_id=str(survey.id),
        new_data=data.model_dump(),
        ip_address=ip_address,
        user_agent=user_agent
    )
    # Refresh to get questions
    return repo.get_with_questions(survey.id)


def list_surveys(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    status: str | None = None,
    search: str | None = None,
    created_by: UUID | None = None,
    current_user: Any | None = None,
) -> tuple[list[Any], int]:
    repo = SurveyRepository(db)
    
    
    return repo.list_surveys(page, page_size, status, search, created_by)


def get_assigned_surveys_for_user(
    user_id: UUID, db: Session, page: int = 1, page_size: int = 20, status: str | None = None
) -> tuple[list[Any], int]:
    repo = SurveyRepository(db)
    return repo.get_assigned_surveys(user_id, page, page_size, status)


def get_survey_detail(survey_id: UUID, db: Session, current_user: Any | None = None) -> Any:
    repo = SurveyRepository(db)
    survey = repo.get_with_questions(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
        

    if survey.status != "published" and current_user:
        if current_user.role.role_name not in ("super_admin", "admin_a", "admin_b", "supervisor"):
            from app.core.exceptions import PermissionDeniedError
            raise PermissionDeniedError("Cannot access unpublished survey")

    return survey


def update_survey(
    survey_id: UUID, 
    data: SurveyUpdate, 
    db: Session,
    actor_id: UUID | None = None,
    current_user: Any = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    if current_user:
        Authorizer.assert_can_manage_survey(current_user, None)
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
    # Archive old survey
    repo.update(old_survey, {"status": "archived"})
    db.commit()
    
    logger.info("Survey versioned: old=%s new=%s v=%s", old_survey.id, new_survey.id, new_survey.version)
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="survey",
        action="update_version",
        entity_id=str(new_survey.id),
        old_data={"id": str(old_survey.id), "version": old_survey.version},
        new_data={"id": str(new_survey.id), "version": new_survey.version},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return repo.get_with_questions(new_survey.id)


def archive_survey(
    survey_id: UUID, 
    db: Session,
    actor_id: UUID | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> None:
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    repo.update(survey, {"status": "archived"})
    db.commit()
    
    log_action(
        db,
        actor_id=actor_id,
        entity_type="survey",
        action="archive",
        entity_id=str(survey_id),
        ip_address=ip_address,
        user_agent=user_agent
    )


def get_version_history(survey_id: UUID, db: Session) -> list[Any]:
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)
    return repo.get_version_history(survey_id)


def assign_survey(
    survey_id: UUID, 
    data: AssignRequest, 
    assigned_by_id: UUID, 
    db: Session,
    current_user: Any | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> AssignResult:
    if current_user:
        Authorizer.assert_can_manage_survey(current_user, None) # Or can_assign_survey?
    repo = SurveyRepository(db)
    survey = repo.get_by_id(survey_id)
    if not survey:
        raise ResourceNotFoundError("Survey", survey_id)

    assignment_repo = SurveyAssignmentRepository(db)
    assigned_count = 0
    skipped_count = 0
    
    from app.models.survey import SurveyAssignment
    from app.repositories.user_repo import UserRepository
    user_repo = UserRepository(db)
    
    for assignee_id in data.assignee_ids:
        # Check if the admin has scope over this user
        assignee = user_repo.get_by_id(assignee_id)
        if not assignee:
            skipped_count += 1
            continue
            
        # Scoped check using Authorizer
        if current_user:
            Authorizer.assert_can_assign_survey(current_user, assignee)

        # Check for existing assignment
        existing = assignment_repo.get_assignment(survey_id, assignee_id)
        if existing:
            skipped_count += 1
            continue
            
        assignment_repo.create({
            "survey_id": survey_id,
            "assigned_to": assignee_id,
            "assigned_by": assigned_by_id,
            "assignment_type": data.assignment_type,
            "due_date": data.due_date,
            "status": "assigned"
        })
        assigned_count += 1

    db.commit()
    
    log_action(
        db,
        actor_id=assigned_by_id,
        entity_type="survey_assignment",
        action="bulk_assign",
        entity_id=str(survey_id),
        new_data={"assignee_count": assigned_count, "type": data.assignment_type},
        ip_address=ip_address,
        user_agent=user_agent
    )
    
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


def reassign_survey(
    survey_id: UUID, old_assignee_id: UUID, new_assignee_id: UUID, assigned_by_id: UUID, db: Session
) -> Any:
    from app.core.exceptions import BusinessRuleError
    repo = SurveyAssignmentRepository(db)
    old_assignment = repo.get_assignment(survey_id, old_assignee_id)
    if not old_assignment:
        raise ResourceNotFoundError("SurveyAssignment", old_assignee_id)
    
    if old_assignment.status == "completed":
        raise BusinessRuleError("Cannot reassign a completed survey")

    old_assignment.status = "expired"
    
    from sqlalchemy.dialects.postgresql import insert
    from app.models.survey import SurveyAssignment
    
    stmt = insert(SurveyAssignment).values(
        survey_id=survey_id,
        assigned_to=new_assignee_id,
        assigned_by=assigned_by_id,
        assignment_type=old_assignment.assignment_type,
        due_date=old_assignment.due_date,
    ).on_conflict_do_update(
        index_elements=['survey_id', 'assigned_to'],
        set_={"status": "assigned", "assigned_by": assigned_by_id, "due_date": old_assignment.due_date}
    )
    db.execute(stmt)
    db.commit()
    
    log_action(
        db,
        actor_id=assigned_by_id,
        entity_type="survey_assignment",
        action="reassign",
        entity_id=str(survey_id),
        old_data={"old_assignee": str(old_assignee_id)},
        new_data={"new_assignee": str(new_assignee_id)}
    )
    return repo.get_assignment(survey_id, new_assignee_id)


def start_survey(survey_id: UUID, assignee_id: UUID, db: Session) -> Any:
    repo = SurveyAssignmentRepository(db)
    assignment = repo.get_assignment(survey_id, assignee_id)
    if not assignment:
        from app.core.exceptions import ResourceNotFoundError
        raise ResourceNotFoundError("SurveyAssignment", assignee_id)
        
    if assignment.status == "completed":
        from app.core.exceptions import BusinessRuleError
        raise BusinessRuleError("Cannot start a completed survey")
        
    if assignment.status == "assigned":
        assignment.status = "in_progress"
        db.commit()
        
    return assignment
