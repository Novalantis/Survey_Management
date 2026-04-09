"""Response service – submit, offline sync batch, edit."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, PermissionDeniedError, ResourceNotFoundError
from app.repositories.response_repo import ResponseRepository
from app.repositories.survey_repo import SurveyAssignmentRepository, SurveyRepository
from app.schemas.response import ResponseCreate, ResponseEditRequest, SyncBatchRequest, SyncBatchResult, SyncResult

logger = logging.getLogger(__name__)


def submit_response(data: ResponseCreate, user_id: UUID, db: Session) -> Any:
    assignment_repo = SurveyAssignmentRepository(db)
    assignment = assignment_repo.get_assignment(data.survey_id, user_id)
    if not assignment or assignment.status != "active":
        raise BusinessRuleError("You are not actively assigned to this survey")

    repo = ResponseRepository(db)
    
    # Idempotency check
    existing = repo.get_by_sync_id(data.sync_id)
    if existing:
        return existing

    res_data = data.model_dump(exclude={"answers"})
    res_data["user_id"] = user_id
    res_data["status"] = "submitted"
    res_data["sync_status"] = "synced"
    
    import datetime, timezone
    res_data["server_received_at"] = datetime.datetime.now(timezone.timezone.utc)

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

def sync_batch_proper(data: SyncBatchRequest, user_id: UUID, db: Session) -> SyncBatchResult:
    # Proper implementation of the above rule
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
            with db.begin_nested():
                assignment = assignment_repo.get_assignment(item.survey_id, user_id)
                if not assignment or assignment.status != "active":
                    results.append(SyncResult(sync_id=item.sync_id, status="error", error="Not assigned"))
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
                
                answers_data = [{"response_id": response.id, **a.model_dump()} for a in item.answers]
                if answers_data:
                    repo.bulk_create_answers(answers_data)
                    
                results.append(SyncResult(sync_id=item.sync_id, status="synced", server_id=response.id))
                synced += 1
        except Exception as e:
            logger.error("Sync error: %s", str(e))
            results.append(SyncResult(sync_id=item.sync_id, status="error", error=str(e)))
            errors += 1

    db.commit()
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

    # Enforce ownership rules based on role
    # Surveyor can only see own. Admin A sees all. Admin B/Supervisor see region.
    # The route dependency will tell us which one to enforce, or we handle it here.
    if current_user.role.role_name == "surveyor":
        if response.user_id != current_user.id:
            raise PermissionDeniedError("Cannot access this response")
    elif current_user.role.role_name in ("admin_b", "survey_supervisor"):
        if response.user.region_id != current_user.region_id:
            raise PermissionDeniedError("Cannot access response outside your region")
            
    return response


def edit_rejected_response(response_id: UUID, data: ResponseEditRequest, user_id: UUID, db: Session) -> Any:
    repo = ResponseRepository(db)
    response = repo.get_detail(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
    if response.user_id != user_id:
        raise PermissionDeniedError("Only the original surveyor can edit this response")
    if response.status != "rejected":
        raise BusinessRuleError("Only rejected responses can be edited")

    repo.delete_answers(response_id)
    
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
    return repo.get_detail(response_id)
