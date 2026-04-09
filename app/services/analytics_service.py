"""Analytics service."""

from __future__ import annotations

import json
import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.response_repo import ResponseRepository
from app.schemas.analytics import DashboardStats, ExportFilters

logger = logging.getLogger(__name__)


def get_dashboard_stats(filters: ExportFilters, region_id: UUID | None, db: Session, redis_client: Any) -> DashboardStats:
    # Check cache
    cache_key = f"dashboard:{region_id}:{filters.model_dump_json()}"
    cached = redis_client.get(cache_key)
    if cached:
        logger.info("Dashboard stats from cache")
        return DashboardStats(**json.loads(cached))

    repo = ResponseRepository(db)
    
    counts = repo.count_by_status(
        survey_id=filters.survey_id,
        region_id=region_id,
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    today_responses = repo.count_today(region_id=region_id)
    
    by_region_data = repo.get_by_region_stats(region_id=region_id)
    by_region = [
        {
            "region_id": row.region_id,
            "region_name": row.region_name,
            "total": row.total,
            "approved": row.approved,
            "rejected": row.rejected,
            "pending": row.pending
        } for row in by_region_data
    ]
    
    by_surveyor_data = repo.get_by_surveyor_stats(region_id=region_id)
    by_surveyor = [
        {
            "user_id": row.user_id,
            "name": row.name,
            "total_submitted": row.total_submitted,
            "approved": row.approved,
            "rejected": row.rejected
        } for row in by_surveyor_data
    ]

    total = counts["total"]
    completion_rate = (counts["submitted"] + counts["approved"] + counts["rejected"]) / total if total > 0 else 0
    approval_rate = counts["approved"] / (counts["approved"] + counts["rejected"]) if (counts["approved"] + counts["rejected"]) > 0 else 0

    stats = DashboardStats(
        total_responses=total,
        today_responses=today_responses,
        by_status={
            "submitted": counts["submitted"],
            "approved": counts["approved"],
            "rejected": counts["rejected"],
            "draft": counts["draft"],
        },
        by_region=by_region,
        by_surveyor=by_surveyor,
        completion_rate=completion_rate,
        approval_rate=approval_rate
    )
    
    # Cache for 60 seconds
    redis_client.set(cache_key, stats.model_dump_json(), ex=60)
    return stats


def get_gis_points(filters: ExportFilters, region_id: UUID | None, db: Session) -> list[dict]:
    repo = ResponseRepository(db)
    points = repo.get_gis_points(
        survey_id=filters.survey_id,
        region_id=region_id,
        status=filters.status or "approved",
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    
    return [
        {
            "response_id": p.id,
            "latitude": float(p.latitude) if p.latitude else 0.0,
            "longitude": float(p.longitude) if p.longitude else 0.0,
            "status": p.status,
            "survey_title": p.survey.title if p.survey else None,
            "surveyor_name": p.user.name if p.user else None,
            "captured_at": p.captured_at
        } for p in points
    ]


def get_filter_options(db: Session, redis_client: Any) -> dict:
    cache_key = "filter_options"
    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    from app.models.region import Region
    from app.models.user import User, Role
    from app.models.survey import Survey
    
    regions = [{"id": str(r.id), "name": r.name} for r in db.query(Region).filter(Region.is_deleted.is_(False)).all()]
    
    surveyors_q = db.query(User).join(Role).filter(Role.role_name == "surveyor", User.is_deleted.is_(False)).all()
    surveyors = [{"id": str(u.id), "name": u.name} for u in surveyors_q]
    
    surveys = [{"id": str(s.id), "title": s.title} for s in db.query(Survey).filter(Survey.is_deleted.is_(False)).all()]
    
    res = {
        "regions": regions,
        "surveyors": surveyors,
        "statuses": ["submitted", "approved", "rejected", "draft"],
        "surveys": surveys
    }
    
    redis_client.set(cache_key, json.dumps(res), ex=300) # cache 5 mins
    return res


def export_excel_service(filters: ExportFilters, region_id: UUID | None, db: Session) -> Any:
    from app.utils.excel_export import generate_excel
    repo = ResponseRepository(db)
    responses = repo.get_all_for_export(
        survey_id=filters.survey_id,
        region_id=region_id,
        surveyor_id=filters.surveyor_id,
        status=filters.status,
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    return generate_excel(responses)


def export_csv_service(filters: ExportFilters, region_id: UUID | None, db: Session) -> Any:
    from app.utils.csv_export import generate_csv
    repo = ResponseRepository(db)
    responses = repo.get_all_for_export(
        survey_id=filters.survey_id,
        region_id=region_id,
        surveyor_id=filters.surveyor_id,
        status=filters.status,
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    return generate_csv(responses)
