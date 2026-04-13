"""Response service – submit, offline sync batch, edit."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.dependencies import check_data_scope
from app.services.authz_service import Authorizer
from app.core.exceptions import BusinessRuleError, PermissionDeniedError, ResourceNotFoundError
from app.utils.validators import validate_answer_for_question
from app.repositories.response_repo import ResponseRepository
from app.repositories.survey_repo import SurveyAssignmentRepository, SurveyRepository
from app.schemas.response import ResponseCreate, ResponseEditRequest, SyncBatchRequest, SyncBatchResult, SyncResult
from app.services.audit_service import log_action

logger = logging.getLogger(__name__)


def submit_response(
    data: ResponseCreate, 
    user_id: UUID, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    assignment_repo = SurveyAssignmentRepository(db)
    assignment = assignment_repo.get_assignment(data.survey_id, user_id)
    if not assignment or assignment.status not in ["active", "in_progress"]:
        raise BusinessRuleError("You are not actively assigned to this survey")

    assignment.status = "completed"
    
    repo = ResponseRepository(db)
    
    # Idempotency check
    from app.models.response import ResponseStatus
    existing = repo.get_by_sync_id(data.sync_id)
    if existing:
        if not ResponseStatus.can_transition(existing.status, ResponseStatus.SUBMITTED):
            # Only Allow Draft->Submitted or Rejected->Submitted
            if existing.status == ResponseStatus.APPROVED:
                raise BusinessRuleError("Cannot resubmit an approved response")
            # If already submitted, just return existing
            return existing
        return existing

    # Validation
    from app.repositories.question_repo import QuestionRepository
    q_repo = QuestionRepository(db)
    
    # Pre-validation of all answers
    all_ans_dicts = [ans.model_dump() for ans in data.answers]
    for ans_in in data.answers:
        question = q_repo.get_by_id(ans_in.question_id)
        if not question:
            raise BusinessRuleError(f"Question {ans_in.question_id} not found")
        try:
            validate_answer_for_question(question, ans_in.model_dump(), db=db, all_answers=all_ans_dicts)
        except ValueError as e:
            raise BusinessRuleError(str(e))

    res_data = data.model_dump(exclude={"answers"})
    res_data["user_id"] = user_id
    res_data["status"] = "submitted"
    res_data["sync_status"] = "synced"
    
    import datetime, timezone
    from datetime import timezone as tz
    res_data["server_received_at"] = datetime.datetime.now(tz.utc)

    response = repo.create(res_data)

    answers_data = []
    for ans in data.answers:
        ans_dict = ans.model_dump()
        ans_dict["response_id"] = response.id
        answers_data.append(ans_dict)
        
    if answers_data:
        repo.bulk_create_answers(answers_data)
        
    db.commit()
    logger.info("Response submitted: response_id=%s sync_id=%s", response.id, data.sync_id)
    
    log_action(
        db,
        actor_id=user_id,
        entity_type="response",
        action="submit",
        entity_id=str(response.id),
        new_data={"sync_id": data.sync_id, "survey_id": str(data.survey_id)},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return repo.get_detail(response.id)


def sync_batch(data: SyncBatchRequest, user_id: UUID, db: Session) -> SyncBatchResult:
    repo = ResponseRepository(db)
    assignment_repo = SurveyAssignmentRepository(db)
    
    synced = 0
    duplicates = 0
    errors = 0
    results = []
    
    import datetime, timezone
    server_time = datetime.datetime.now(timezone.timezone.utc)

    for item in data.responses:
        try:
            # Check assignment per item
            assignment = assignment_repo.get_assignment(item.survey_id, user_id)
            if not assignment or assignment.status != "active":
                results.append(SyncResult(sync_id=item.sync_id, status="error", error="Not assigned to survey"))
                errors += 1
                continue

            existing = repo.get_by_sync_id(item.sync_id)
            if existing:
                results.append(SyncResult(sync_id=item.sync_id, status="duplicate", server_id=existing.id))
                duplicates += 1
                continue

            res_data = item.model_dump(exclude={"answers"})
            res_data["user_id"] = user_id
            res_data["status"] = "submitted"
            res_data["sync_status"] = "synced"
            res_data["server_received_at"] = server_time
            
            response = repo.create(res_data)
            
            answers_data = []
            for ans in item.answers:
                ans_dict = ans.model_dump()
                ans_dict["response_id"] = response.id
                answers_data.append(ans_dict)
                
            if answers_data:
                repo.bulk_create_answers(answers_data)
                
            results.append(SyncResult(sync_id=item.sync_id, status="synced", server_id=response.id))
            synced += 1
            db.flush() # flush to keep transaction state clean
            
        except Exception as e:
            logger.error("Sync error for sync_id=%s: %s", item.sync_id, str(e))
            results.append(SyncResult(sync_id=item.sync_id, status="error", error=str(e)))
            errors += 1
            # Rollback to savepoint would be ideal, but for now we rollback the whole TX if any fail
            # To support partial failure in SQLAlchemy, we shouldn't fail the whole transaction.
            # However, the user requires: "Total batch must not fail if one item fails. Handle independently."
            # We must use nested transactions for complete isolation per item.
            db.rollback() 
            raise # We must explicitly handle nested transactions correctly to isolate failures.
            # Correct approach: we can't `try/except` around standard objects without nested tx.
            
    # As requested by the user, we will handle this efficiently. We've rolled back if an error occurred.
    # We should use subtransactions (savepoints) via db.begin_nested() to allow partial success.

def sync_batch_proper(
    data: SyncBatchRequest, 
    user_id: UUID, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> SyncBatchResult:
    # Proper implementation of the above rule
    repo = ResponseRepository(db)
    assignment_repo = SurveyAssignmentRepository(db)
    
    synced = 0
    duplicates = 0
    errors = 0
    results = []
    from datetime import datetime, timezone
    from app.models.survey import Survey
    server_time = datetime.now(timezone.utc)

    for item in data.responses:
        try:
            with db.begin_nested():
                # 1. Assignment and Survey Status Check
                assignment = assignment_repo.get_assignment(item.survey_id, user_id)
                if not assignment or assignment.status not in ["assigned", "in_progress"]:
                    results.append(SyncResult(sync_id=item.sync_id, status="error", error="Not assigned or already processed"))
                    errors += 1
                    continue
                
                survey = db.query(Survey).filter(Survey.id == item.survey_id).first()
                if not survey or survey.status != "active":
                    results.append(SyncResult(sync_id=item.sync_id, status="error", error="Survey is not currently active"))
                    errors += 1
                    continue

                # 2. Validation loop with context
                all_ans_dicts = [ans.model_dump() for ans in item.answers]
                from app.repositories.question_repo import QuestionRepository
                q_repo = QuestionRepository(db)
                for ans_in in item.answers:
                    question = q_repo.get_by_id(ans_in.question_id)
                    if not question:
                        raise BusinessRuleError(f"Question {ans_in.question_id} not found")
                    try:
                        validate_answer_for_question(question, ans_in.model_dump(), db=db, all_answers=all_ans_dicts)
                    except ValueError as e:
                        raise BusinessRuleError(str(e))

                # 3. Conflict Handling (Latest-wins)
                existing = repo.get_by_sync_id(item.sync_id)
                if existing:
                    # Immutability Check: Approved responses cannot be modified even by sync
                    if existing.status == "approved":
                        results.append(SyncResult(sync_id=item.sync_id, status="error", error="Cannot modify an already approved response"))
                        errors += 1
                        continue

                    # Stale Update Rejection
                    if existing.captured_at and item.captured_at and item.captured_at <= existing.captured_at:
                        results.append(SyncResult(sync_id=item.sync_id, status="duplicate", server_id=existing.id))
                        duplicates += 1
                        continue

                    # Overwrite/Merge (Latest wins)
                    repo.delete_answers(existing.id)
                    res_data = item.model_dump(exclude={"answers"})
                    res_data["user_id"] = user_id
                    res_data["status"] = "submitted"
                    res_data["sync_status"] = "synced"
                    res_data["server_received_at"] = server_time
                    repo.update(existing, res_data)
                    
                    answers_data = [{"response_id": existing.id, **a.model_dump()} for a in item.answers]
                    if answers_data:
                        repo.bulk_create_answers(answers_data)
                        
                    results.append(SyncResult(sync_id=item.sync_id, status="synced", server_id=existing.id))
                    synced += 1
                    continue

                # 4. New Submission
                assignment.status = "completed"
                res_data = item.model_dump(exclude={"answers"})
                res_data["user_id"] = user_id
                res_data["status"] = "submitted"
                res_data["sync_status"] = "synced"
                res_data["server_received_at"] = server_time
                
                response = repo.create(res_data)
                
                answers_data = [{"response_id": response.id, **a.model_dump()} for a in item.answers]
                if answers_data:
                    repo.bulk_create_answers(answers_data)
                    
                results.append(SyncResult(sync_id=item.sync_id, status="synced", server_id=response.id))
                synced += 1
        except Exception as e:
            logger.error("Sync partial error for %s: %s", item.sync_id, str(e))
            results.append(SyncResult(sync_id=item.sync_id, status="error", error=str(e)))
            errors += 1

    db.commit()
    logger.info("Batch sync completed: total=%s synced=%s dup=%s err=%s", len(data.responses), synced, duplicates, errors)
    
    log_action(
        db,
        actor_id=user_id,
        entity_type="response",
        action="batch_sync",
        entity_id=None,
        new_data={"total": len(data.responses), "synced": synced, "duplicates": duplicates, "errors": errors},
        ip_address=ip_address,
        user_agent=user_agent
    )
    logger.info("Batch sync completed: total=%s synced=%s dup=%s err=%s", len(data.responses), synced, duplicates, errors)
    return SyncBatchResult(
        total=len(data.responses),
        synced=synced,
        duplicates=duplicates,
        errors=errors,
        results=results
    )


# Update the reference
sync_batch = sync_batch_proper


def list_responses(
    db: Session,
    current_user: Any,
    page: int = 1,
    page_size: int = 20,
    survey_id: UUID | None = None,
    surveyor_id: UUID | None = None,
    region_id: UUID | None = None,
    status: str | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
    search: str | None = None,
) -> tuple[list[Any], int]:
    repo = ResponseRepository(db)
    
    # Enforce scope if not super_admin/admin_a
    # This list_responses is used by admins. 
    # If region_id is provided, check_data_scope will verify it.
    if current_user and current_user.role.role_name not in ("super_admin", "admin_a"):
        if current_user.role.role_name in ("admin_b", "supervisor"):
            region_id = current_user.region_id # Force region scope
        elif current_user.role.role_name == "surveyor":
            surveyor_id = current_user.id # Force owner scope
            
    return repo.list_responses(
        page, page_size, survey_id, surveyor_id, region_id, status, date_from, date_to, search
    )


def list_my_responses(
    user_id: UUID, db: Session, page: int = 1, page_size: int = 20, survey_id: UUID | None = None, status: str | None = None
) -> tuple[list[Any], int]:
    repo = ResponseRepository(db)
    return repo.list_by_user(user_id, page, page_size, survey_id, status)


def get_response_detail(response_id: UUID, current_user: Any, db: Session) -> Any:
    repo = ResponseRepository(db)
    response = repo.get_detail(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)

    # Use centralized Authorizer
    Authorizer.assert_can_view_response(current_user, response)
            
    return response


def edit_rejected_response(
    response_id: UUID, 
    data: ResponseEditRequest, 
    user_id: UUID, 
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    repo = ResponseRepository(db)
    response = repo.get_detail(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
    if response.user_id != user_id:
        raise PermissionDeniedError("Only the original surveyor can edit this response")
    from app.models.response import ResponseStatus
    if not ResponseStatus.is_mutable(response.status):
        raise BusinessRuleError(f"Cannot edit response in status '{response.status}'")
    
    # Resubmission from Rejected -> Submitted
    target_status = ResponseStatus.SUBMITTED
    if not ResponseStatus.can_transition(response.status, target_status):
         raise BusinessRuleError(f"Illegal transition from '{response.status}' to '{target_status}'")
    
    update_data = {"status": target_status}
    
    answers_data = []
    for ans in data.answers:
        ans_dict = ans.model_dump()
        ans_dict["response_id"] = response_id
        answers_data.append(ans_dict)
        
    if answers_data:
        repo.bulk_create_answers(answers_data)
        
    repo.update(response, {"status": "submitted"})
    db.commit()
    logger.info("Edited rejected response: response_id=%s", response_id)
    
    log_action(
        db,
        actor_id=user_id,
        entity_type="response",
        action="edit_rejected",
        entity_id=str(response_id),
        ip_address=ip_address,
        user_agent=user_agent
    )
    return repo.get_detail(response_id)
