"""Approval workflows."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.dependencies import check_data_scope
from app.services.authz_service import Authorizer
from app.repositories.approval_repo import ApprovalRepository
from app.repositories.response_repo import ResponseRepository
from app.repositories.user_repo import UserRepository
from app.schemas.response import ResponseOut
from app.services import notification_service
from app.services.audit_service import log_action

logger = logging.getLogger(__name__)


def get_pending_queue(
    db: Session,
    current_user: Any,
    page: int = 1,
    page_size: int = 20,
    survey_id: UUID | None = None,
    region_id: UUID | None = None,
    surveyor_id: UUID | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
) -> tuple[list[Any], int]:
    repo = ResponseRepository(db)
    

    if current_user.role.role_name in ("admin_b", "supervisor"):
        region_id = current_user.region_id

    return repo.get_pending_for_approval(page, page_size, survey_id, region_id, surveyor_id, date_from, date_to)


def approve(
    response_id: UUID, 
    reviewed_by_id: UUID, 
    remarks: str | None, 
    db: Session,
    current_user: Any = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
    
    if current_user:
        Authorizer.assert_can_review_response(current_user, response)

    from app.models.response import ResponseStatus
    if not ResponseStatus.can_transition(response.status, ResponseStatus.APPROVED):
        raise BusinessRuleError(f"Cannot approve response in current status '{response.status}'")

    res_repo.update(response, {"status": ResponseStatus.APPROVED})

    app_repo = ApprovalRepository(db)
    approval_data = {
        "response_id": response_id,
        "reviewed_by": reviewed_by_id,
        "action": "approved",
        "remarks": remarks,
    }
    approval = app_repo.create(approval_data)
    db.commit()
    

    notification_service.create_notification(
        user_id=response.user_id,
        title="Response Approved",
        message=f"Your response for survey '{response.survey.title}' has been approved.",
        db=db,
        type="success",
        link_url=f"/responses/{response.id}"
    )

    
    log_action(
        db,
        actor_id=reviewed_by_id,
        entity_type="response",
        action="approve",
        entity_id=str(response_id),
        new_data={"remarks": remarks},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return app_repo.get_by_id(approval.id)


def reject(
    response_id: UUID, 
    reviewed_by_id: UUID, 
    remarks: str, 
    db: Session,
    current_user: Any = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> Any:
    if not remarks or len(remarks.strip()) < 10:
        raise BusinessRuleError("Remarks are required and must be at least 10 characters")

    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)

    if current_user:
        Authorizer.assert_can_review_response(current_user, response)

    if response.status != "submitted":
        raise BusinessRuleError(f"Cannot reject response in status '{response.status}'")

    res_repo.update(response, {"status": "rejected"})

    app_repo = ApprovalRepository(db)
    approval_data = {
        "response_id": response_id,
        "reviewed_by": reviewed_by_id,
        "action": "rejected",
        "remarks": remarks,
    }
    approval = app_repo.create(approval_data)
    db.commit()
    

    notification_service.create_notification(
        user_id=response.user_id,
        title="Response Rejected",
        message=f"Your response for survey '{response.survey.title}' was rejected. Reason: {remarks}",
        db=db,
        type="error",
        link_url=f"/responses/{response.id}/edit"
    )

    
    log_action(
        db,
        actor_id=reviewed_by_id,
        entity_type="response",
        action="reject",
        entity_id=str(response_id),
        new_data={"remarks": remarks},
        ip_address=ip_address,
        user_agent=user_agent
    )
    return app_repo.get_by_id(approval.id)


def get_approval_history(response_id: UUID, current_user: Any, db: Session) -> dict:
    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)

    app_repo = ApprovalRepository(db)
    history = app_repo.get_history(response_id)
    return {"response_id": response_id, "history": history}
