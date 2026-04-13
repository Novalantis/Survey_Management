"""Metrics router."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.dependencies import get_db, require_role, get_pagination
from app.schemas.common import ResponseEnvelope, success_response, PaginatedResponseEnvelope, PaginationParams, paginated_response
from app.schemas.metrics import PerformanceMetricOut, MetricAggregateOut
from app.models.metrics import PerformanceMetric

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("", response_model=PaginatedResponseEnvelope[PerformanceMetricOut], summary="List API performance metrics")
async def list_metrics(
    pagination: PaginationParams = Depends(get_pagination),
    current_user: Any = Depends(require_role("super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    q = db.query(PerformanceMetric).order_by(PerformanceMetric.timestamp.desc())
    total = q.count()
    items = q.offset(pagination.offset).limit(pagination.page_size).all()
    return paginated_response(items, total, pagination.page, pagination.page_size)


@router.get("/aggregate", response_model=ResponseEnvelope[MetricAggregateOut], summary="Get aggregate API metrics")
async def aggregate_metrics(
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db),
) -> dict:
    stats = db.query(
        func.count(PerformanceMetric.id).label("total_requests"),
        func.avg(PerformanceMetric.duration_ms).label("avg_duration_ms"),
        func.max(PerformanceMetric.duration_ms).label("max_duration_ms"),
        func.sum(func.cast(PerformanceMetric.status_code >= 500, func.Integer())).label("server_errors")
    ).first()
    
    return success_response({
        "total_requests": stats.total_requests or 0,
        "avg_duration_ms": stats.avg_duration_ms or 0.0,
        "max_duration_ms": stats.max_duration_ms or 0.0,
        "server_errors": stats.server_errors or 0
    })
