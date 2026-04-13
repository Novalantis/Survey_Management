"""Media router."""

from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_role
from app.schemas.common import ResponseEnvelope, success_response
from app.schemas.media import MediaOut
from app.services import media_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=ResponseEnvelope[MediaOut], status_code=201, summary="Upload a file to MinIO")
async def upload_file(
    response_id: UUID = Form(...),
    answer_id: UUID | None = Form(None),
    file: UploadFile = File(...),
    current_user: Any = Depends(require_role("surveyor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    # Fast path: upload is blocking depending on client, run in executor
    media = await loop.run_in_executor(None, media_service.upload_file, file, response_id, answer_id, current_user.id, db, current_user)
    return success_response(MediaOut.model_validate(media))


@router.get("/{media_id}/url", summary="Get a presigned URL to view the file")
async def get_url(
    media_id: UUID,
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(None, media_service.get_signed_url, media_id, db, current_user)
    return success_response(result)
