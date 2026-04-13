"""Analytics service."""

from __future__ import annotations

import json
import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.response_repo import ResponseRepository
from app.schemas.analytics import DashboardStats, ExportFilters
import asyncio
import json

logger = logging.getLogger(__name__)


def get_dashboard_stats(filters: ExportFilters, region_id: UUID | None, db: Session, redis_client: Any) -> DashboardStats:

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

    from app.models.survey import Survey
    total_surveys = db.query(Survey).filter(Survey.is_deleted.is_(False), Survey.status == "active").count()

    stats = DashboardStats(
        total_surveys=total_surveys,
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
    
    redis_client.set(cache_key, json.dumps(res), ex=300) 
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


def export_word_service(filters: ExportFilters, region_id: UUID | None, db: Session) -> Any:
    from app.utils.docx_export import generate_docx
    repo = ResponseRepository(db)
    responses = repo.get_all_for_export(
        survey_id=filters.survey_id,
        region_id=region_id,
        surveyor_id=filters.surveyor_id,
        status=filters.status,
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    return generate_docx(responses)


def get_ai_insights_service(filters: ExportFilters, db: Session) -> dict:
    repo = ResponseRepository(db)
    insights = []
    
    # 1. Regional Hotspots (High rejection rates)
    by_region = repo.get_by_region_stats()
    for r in by_region:
        total_reviewed = r.approved + r.rejected
        if total_reviewed >= 10:
            rej_rate = r.rejected / total_reviewed
            if rej_rate > 0.35:
                insights.append({
                    "type": "hotspot",
                    "severity": "high",
                    "content": f"Critical: Region '{r.region_name}' shows a {rej_rate:.1%} rejection rate. This indicates systemic data quality issues or surveyor training gaps in this area."
                })
            elif rej_rate > 0.2:
                insights.append({
                    "type": "hotspot",
                    "severity": "medium",
                    "content": f"Warning: Region '{r.region_name}' rejection rate ({rej_rate:.1%}) is trending above benchmark."
                })

    # 2. Surveyor Outliers (Performance & Quality)
    by_surveyor = repo.get_by_surveyor_stats()
    total_avg_rej = 0
    surveyors_with_data = [s for s in by_surveyor if (s.approved + s.rejected) > 5]
    if surveyors_with_data:
        total_avg_rej = sum(s.rejected / (s.approved + s.rejected) for s in surveyors_with_data) / len(surveyors_with_data)

    for s in by_surveyor:
        reviewed = s.approved + s.rejected
        if reviewed >= 5:
            s_rej_rate = s.rejected / reviewed
            if s_rej_rate > total_avg_rej * 2:
                insights.append({
                    "type": "performance",
                    "severity": "high",
                    "content": f"Outlier: Surveyor '{s.name}' has a rejection rate ({s_rej_rate:.1%}) significantly higher than team average. Immediate intervention recommended."
                })
        
        # Velocity anomaly (Mock check - usually needs duration field)
        if s.total_submitted > 50:
            insights.append({
                "type": "velocity",
                "severity": "medium",
                "content": f"High Volume: Surveyor '{s.name}' submitted {s.total_submitted} responses. Verify data authenticity for rapid-fire submissions."
            })

    # 3. Data Anomalies (GPS, Missing Media)
    anomalies = repo.get_insight_anomalies(survey_id=filters.survey_id)
    for a in anomalies:
        insights.append({"type": "data_quality", "severity": "low", "content": a})

    # 4. Completion Trends (Drop-offs)
    trends = repo.get_trend_stats(survey_id=filters.survey_id)
    if len(trends) >= 2:
        last = trends[-1].total
        prev = trends[-2].total
        if last < prev * 0.5:
            insights.append({
                "type": "trend",
                "severity": "medium",
                "content": f"Drop-off Alert: Submission volume decreased by {1 - (last/prev):.1%} compared to previous period."
            })

    return {
        "insights": insights,
        "summary": {
            "critical_issues": len([i for i in insights if i.get("severity") == "high"]),
            "warning_issues": len([i for i in insights if i.get("severity") == "medium"]),
            "regions_monitored": len(by_region),
            "surveyors_monitored": len(by_surveyor)
        }
    }


def generate_custom_report(params: Any, db: Session) -> dict:
    """Generates a deep custom report."""
    from datetime import datetime, timezone
    server_time = datetime.now(timezone.utc)
    import uuid
    from app.schemas.analytics import ExportFilters
    
    filters = params.filters
    repo = ResponseRepository(db)
    

    stats = get_dashboard_stats(filters, filters.region_id, db, type('MockRedis', (), {'get': lambda *a, **k: None, 'set': lambda *a, **k: None})())
    

    trends = get_trends_service(filters, filters.region_id, db)
    

    insights = get_ai_insights_service(filters, db)
    
    report_id = uuid.uuid4()
    return {
        "report_id": report_id,
        "generated_at": datetime.now(),
        "summary": {
            "total_responses": stats.total_responses,
            "approval_rate": stats.approval_rate,
            "completion_rate": stats.completion_rate
        },
        "data": {
            "trends": trends,
            "by_region": [r.model_dump() for r in stats.by_region],
            "by_surveyor": [s.model_dump() for s in stats.by_surveyor]
        },
        "insights": insights["insights"]
    }


def get_trends_service(filters: ExportFilters, region_id: UUID | None, db: Session) -> list[dict]:
    repo = ResponseRepository(db)
    trends = repo.get_trend_stats(
        survey_id=filters.survey_id,
        region_id=region_id,
        date_from=filters.date_from,
        date_to=filters.date_to
    )
    return [
        {"date": str(row.date), "total": row.total, "approved": row.approved}
        for row in trends
    ]


async def event_generator(db: Session, current_user: Any) -> Generator[str, None, None]:
    """
    Polls for changes and yields SSE data.
    """
    last_count = -1
    repo = ResponseRepository(db)
    
    region_id = None
    if current_user.role.role_name in ("admin_b", "supervisor"):
        region_id = current_user.region_id

    while True:

        counts = repo.count_by_status(region_id=region_id)
        current_total = counts["total"]
        
        if current_total != last_count:
            last_count = current_total
            data = {
                "total_responses": current_total,
                "by_status": {
                    "submitted": counts["submitted"],
                    "approved": counts["approved"],
                    "rejected": counts["rejected"]
                },
                "timestamp": datetime.now().isoformat()
            }
            yield f"data: {json.dumps(data)}\n\n"
        
        await asyncio.sleep(5) 


