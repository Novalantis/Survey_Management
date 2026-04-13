"""Performance Metrics Schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


class PerformanceMetricOut(BaseModel):
    id: uuid.UUID
    endpoint: str
    method: str
    status_code: int
    duration_ms: float
    user_id: uuid.UUID | None = None
    timestamp: datetime

    model_config = {"from_attributes": True}


class MetricAggregateOut(BaseModel):
    total_requests: int
    avg_duration_ms: float
    max_duration_ms: float
    server_errors: int
