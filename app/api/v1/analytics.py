"""Analytics router."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_redis, require_role
from app.schemas.analytics import DashboardStats, ExportFilters, FilterOptions, GISPoint
from app.schemas.common import ResponseEnvelope, success_response
from app.services import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/dashboard", response_model=ResponseEnvelope[DashboardStats], summary="Dashboard statistics")
async def get_dashboard(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "survey_supervisor", "super_admin")),
    db: Session = Depends(get_db),
    redis_client: Any = Depends(get_redis),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    # Enforce region scope
    effective_region = filters.region_id
    if current_user.role.role_name in ("admin_b", "survey_supervisor"):
        effective_region = current_user.region_id
        
    stats = await loop.run_in_executor(None, analytics_service.get_dashboard_stats, filters, effective_region, db, redis_client)
    return success_response(stats)


@router.get("/gis", response_model=ResponseEnvelope[list[GISPoint]], summary="GIS data for dashboard maps")
async def get_gis(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "admin_b", "survey_supervisor", "super_admin")),
    db: Session = Depends(get_db),
) -> dict:
    import asyncio
    loop = asyncio.get_running_loop()
    
    effective_region = filters.region_id
    if current_user.role.role_name in ("admin_b", "survey_supervisor"):
        effective_region = current_user.region_id
        
    points = await loop.run_in_executor(None, analytics_service.get_gis_points, filters, effective_region, db)
    return success_response(points)


@router.get("/filters", response_model=ResponseEnvelope[FilterOptions], summary="Filter dropdown options")
async def get_filters(
    current_user: Any = Depends(require_role("admin_a", "admin_b", "survey_supervisor", "super_admin")),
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


@router.get("/ai-insights", summary="Mock AI Insights endpoint")
async def get_ai_insights(
    filters: ExportFilters = Depends(),
    current_user: Any = Depends(require_role("admin_a", "super_admin")),
) -> dict:
    return success_response({"message": "AI insights coming soon", "status": "stub"})
