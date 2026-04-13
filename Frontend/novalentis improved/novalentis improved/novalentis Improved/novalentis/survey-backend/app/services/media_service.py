"""Media service for handling uploads to MinIO."""

from __future__ import annotations

import logging
import uuid
from typing import Any

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.authz_service import Authorizer
from app.core.exceptions import BusinessRuleError, ResourceNotFoundError, PermissionDeniedError
from app.repositories.media_repo import MediaRepository
from app.repositories.response_repo import ResponseRepository
from app.utils.minio_client import minio_client

logger = logging.getLogger(__name__)


def upload_file(
    file: UploadFile, 
    response_id: uuid.UUID, 
    answer_id: uuid.UUID | None, 
    uploader_id: uuid.UUID, 
    db: Session,
    current_user: Any = None
) -> Any:

    res_repo = ResponseRepository(db)
    response = res_repo.get_by_id(response_id)
    if not response:
        raise ResourceNotFoundError("Response", response_id)
        
    if current_user:
        Authorizer.assert_can_view_response(current_user, response)



    content_type = file.content_type or ""
    if content_type.startswith("image/"):
        file_type = "image"
        limit_mb = settings.MAX_PHOTO_SIZE_MB
    elif content_type.startswith("video/"):
        file_type = "video"
        limit_mb = settings.MAX_VIDEO_SIZE_MB
    elif content_type in ("application/pdf",):
        file_type = "document"
        limit_mb = settings.MAX_DOCUMENT_SIZE_MB
    else:
        raise BusinessRuleError("Unsupported file type")

    file.file.seek(0, 2)
    size_bytes = file.file.tell()
    file.file.seek(0)
    
    if size_bytes > limit_mb * 1024 * 1024:
        raise BusinessRuleError(f"File size exceeds limit of {limit_mb}MB for {file_type}")

    ext = ""
    if file.filename and "." in file.filename:
        ext = file.filename.split(".")[-1]
    
    object_name = f"{response_id}/{uuid.uuid4()}.{ext}" if ext else f"{response_id}/{uuid.uuid4()}"


    file_bytes = file.file.read()
    stored_path = minio_client.upload_file(file_bytes, object_name, content_type)

    repo = MediaRepository(db)
    media_data = {
        "response_id": response_id,
        "answer_id": answer_id,
        "file_url": stored_path,
        "file_type": file_type,
        "file_name": file.filename or "unknown",
        "file_size_kb": size_bytes // 1024,
        "mime_type": content_type,
        "uploaded_by": uploader_id,
    }
    media = repo.create(media_data)
    db.commit()
    logger.info("Media uploaded: %s", stored_path)
    return media


def get_signed_url(media_id: uuid.UUID, db: Session, current_user: Any = None) -> dict:
    repo = MediaRepository(db)
    media = repo.get_by_id_typed(media_id)
    if not media:
        raise ResourceNotFoundError("Media", media_id)
        

    if current_user:
        res_repo = ResponseRepository(db)
        response = res_repo.get_by_id(media.response_id)
        if response:
             Authorizer.assert_can_view_response(current_user, response)
        
    url = minio_client.get_presigned_url(media.file_url)
    return {"url": url, "expires_in": settings.SIGNED_URL_EXPIRY_SECONDS}
