"""Approval workflows."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ResourceNotFoundError
from app.repositories.approval_repo import ApprovalRepository
from app.repositories.response_repo import ResponseRepository
from app.schemas.response import ResponseOut

logger = logging.getLogger(__name__)


def get_pending_queue(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    survey_id: UUID | None = None,
    region_id: UUID | None = None,
    surveyor_id: UUID | None = None,
    date_from: Any | None = None,
    date_to: Any | None = None,
) -> tuple[list[Any], int]:
    repo = ResponseRepository(db)
    return repo.get_pending_for_approval(page, page_size, survey_id, region_id, surveyor_id, date_from, date_to)


def approve(response_id: UUID, reviewed_by_id: UUID, remarks: str | None, db: Session) -> Any:
    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
    if response.status != "submitted":
        raise BusinessRuleError(f"Cannot approve response in status '{response.status}'")

    res_repo.update(response, {"status": "approved"})

    app_repo = ApprovalRepository(db)
    approval_data = {
        "response_id": response_id,
        "reviewed_by": reviewed_by_id,
        "action": "approved",
        "remarks": remarks,
    }
    approval = app_repo.create(approval_data)
    db.commit()
    return app_repo.get_by_id(approval.id)


def reject(response_id: UUID, reviewed_by_id: UUID, remarks: str, db: Session) -> Any:
    if not remarks or len(remarks.strip()) < 10:
        raise BusinessRuleError("Remarks are required and must be at least 10 characters")

    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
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
    return app_repo.get_by_id(approval.id)


def get_approval_history(response_id: UUID, current_user: Any, db: Session) -> dict:
    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)

    app_repo = ApprovalRepository(db)
    history = app_repo.get_history(response_id)
    return {"response_id": response_id, "history": history}
