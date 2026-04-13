"""Analytics router."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_redis, require_role, get_current_user
from app.schemas.analytics import DashboardStats, ExportFilters, FilterOptions, GISPoint, CustomReportParams, CustomReportOut
from app.schemas.common import ResponseEnvelope, success_response
from app.services import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/dashboard", response_model=ResponseEnvelope[DashboardStats], summary="Dashboard statistics")
async def get_dashboard(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
    redis_client: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    # Enforce region scope
    effective_region = filters.region_id
    if current_user.role.role_name in ("admin_b", "supervisor"):
        effective_region = current_user.region_id
        
    stats = await loop.run_in_executor(None, analytics_service.get_dashboard_stats, filters, effective_region, db, redis_client)
    return success_response(stats)


@router.get("/gis", response_model=ResponseEnvelope[list[GISPoint]], summary="GIS data for dashboard maps")
async def get_gis(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    effective_region = filters.region_id
    if current_user.role.role_name in ("admin_b", "supervisor"):
        effective_region = current_user.region_id
        
    points = await loop.run_in_executor(None, analytics_service.get_gis_points, filters, effective_region, db)
    return success_response(points)


@router.get("/filters", response_model=ResponseEnvelope[FilterOptions], summary="Filter dropdown options")
async def get_filters(
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor", "super_admin")),
    db: Session = Depends(get_db),
    redis_client: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    opts = await loop.run_in_executor(None, analytics_service.get_filter_options, db, redis_client)
    return success_response(opts)


@router.get("/export/excel", summary="Export to Excel")
async def export_excel(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "super_admin")),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    import asyncio
    loop = asyncio.get_running_loop()
    from datetime import datetime
    
    stream = await loop.run_in_executor(None, analytics_service.export_excel_service, filters, filters.region_id, db)
    
    filename = f"survey_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return StreamingResponse(
        stream, 
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/export/csv", summary="Export to CSV")
async def export_csv(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "super_admin")),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    import asyncio
    loop = asyncio.get_running_loop()
    from datetime import datetime
    
    stream = await loop.run_in_executor(None, analytics_service.export_csv_service, filters, filters.region_id, db)
    
    filename = f"survey_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        stream, 
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/export/word", summary="Export to Word (.docx)")
async def export_word(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "super_admin")),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    import asyncio
    loop = asyncio.get_running_loop()
    from datetime import datetime
    
    stream = await loop.run_in_executor(None, analytics_service.export_word_service, filters, filters.region_id, db)
    
    filename = f"survey_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    return StreamingResponse(
        stream, 
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.post("/custom-report", response_model=ResponseEnvelope[CustomReportOut], summary="Generate a deep custom analytical report")
async def generate_custom_report(
    body: CustomReportParams,
    current_user: Any = Depends(require_role("super_admin", "admin_a")),
    db: Session = Depends(get_db)
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    report = await loop.run_in_executor(None, analytics_service.generate_custom_report, body, db)
    return success_response(report)


@router.get("/ai-insights", summary="Real Heuristic AI Insights")
async def get_ai_insights(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    insights = await loop.run_in_executor(None, analytics_service.get_ai_insights_service, filters, db)
    return success_response(insights)


@router.get("/trends", summary="Response trends over time")
async def get_trends(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "supervisor")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    effective_region = filters.region_id
    if current_user.role.role_name in ("admin_b", "supervisor"):
        effective_region = current_user.region_id
        
    trends = await loop.run_in_executor(None, analytics_service.get_trends_service, filters, effective_region, db)
    return success_response(trends)


@router.get("/realtime-stats", summary="SSE endpoint for real-time response counts")
async def realtime_stats(
    current_user: Any = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Server-Sent Events for dashboard live updates.
    """
    from app.services.analytics_service import event_generator
    
    # Restrict to admins/supervisors
    if current_user.role.role_name not in ("super_admin", "admin_a", "admin_b", "supervisor"):
        from app.core.exceptions import PermissionDeniedError
        raise PermissionDeniedError("Live updates only for administrative roles")
        
    return StreamingResponse(
        event_generator(db, current_user),
        media_type="text/event-stream"
    )

