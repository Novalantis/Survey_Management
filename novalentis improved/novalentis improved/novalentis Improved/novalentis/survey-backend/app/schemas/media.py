"""Media schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


class MediaOut(BaseModel):
    id: uuid.UUID
    response_id: uuid.UUID
    answer_id: uuid.UUID | None = None
    file_type: str
    file_name: str
    file_size_kb: int
    mime_type: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class MediaUploadOut(BaseModel):
    id: uuid.UUID
    response_id: uuid.UUID
    file_type: str
    file_name: str
    file_size_kb: int
    mime_type: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
