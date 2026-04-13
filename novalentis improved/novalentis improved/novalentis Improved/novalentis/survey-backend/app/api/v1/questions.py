"""Questions router."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_role
from app.schemas.common import ResponseEnvelope, success_response
from app.schemas.question import QuestionCreate, QuestionOut, QuestionUpdate, ReorderRequest
from app.services import question_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("", response_model=ResponseEnvelope[QuestionOut], status_code=201, summary="Add question to survey")
async def add_question(
    survey_id: UUID,
    body: QuestionCreate,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    question = await loop.run_in_executor(None, question_service.add_question, survey_id, body, db, current_user.id, ip_address, user_agent)
    return success_response(question)


@router.get("", response_model=ResponseEnvelope[list[QuestionOut]], summary="List questions for a survey")
async def list_questions(
    survey_id: UUID,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    questions = await loop.run_in_executor(None, question_service.list_questions, survey_id, db)
    return success_response(questions)


@router.put("/reorder", response_model=ResponseEnvelope[list[QuestionOut]], summary="Reorder questions")
async def reorder_questions(
    survey_id: UUID,
    body: ReorderRequest,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    questions = await loop.run_in_executor(None, question_service.reorder_questions, survey_id, body.question_orders, db, current_user.id, ip_address, user_agent)
    return success_response(questions)


@router.put("/{question_id}", response_model=ResponseEnvelope[QuestionOut], summary="Update question")
async def update_question(
    survey_id: UUID,
    question_id: UUID,
    body: QuestionUpdate,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    question = await loop.run_in_executor(None, question_service.update_question, survey_id, question_id, body, db, current_user.id, ip_address, user_agent)
    return success_response(question)


@router.delete("/{question_id}", status_code=204, summary="Delete question")
async def delete_question(
    survey_id: UUID,
    question_id: UUID,
    request: Request,
    current_user: Any = Depends(require_role("admin_a", "admin_b")),
    db: Session = Depends(get_db),
) -> None:
    import asyncio
    loop = asyncio.get_running_loop()
    ip_address = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")
    await loop.run_in_executor(None, question_service.delete_question, survey_id, question_id, db, current_user.id, ip_address, user_agent)
