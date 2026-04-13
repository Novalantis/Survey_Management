"""Analytics schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


class RegionStat(BaseModel):
    region_id: uuid.UUID | None = None
    region_name: str
    total: int
    approved: int
    rejected: int
    pending: int


class SurveyorStat(BaseModel):
    user_id: uuid.UUID
    name: str
    total_submitted: int
    approved: int
    rejected: int


class DashboardStats(BaseModel):
    total_surveys: int
    total_responses: int
    today_responses: int
    by_status: dict[str, int]
    by_region: list[RegionStat]
    by_surveyor: list[SurveyorStat]
    completion_rate: float
    approval_rate: float


class GISPoint(BaseModel):
    response_id: uuid.UUID
    latitude: float
    longitude: float
    status: str
    survey_title: str | None = None
    surveyor_name: str | None = None
    captured_at: datetime | None = None


class ExportFilters(BaseModel):
    survey_id: uuid.UUID | None = None
    region_id: uuid.UUID | None = None
    surveyor_id: uuid.UUID | None = None
    status: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None


class FilterOptions(BaseModel):
    regions: list[dict]
    surveyors: list[dict]
    statuses: list[str]
    surveys: list[dict]

class CustomReportParams(BaseModel):
    filters: ExportFilters
    metrics: list[str] = ["summary", "trends", "hotspots", "surveyor_performance"]
    format: str = "json" # "json", "excel", "csv"

class CustomReportOut(BaseModel):
    report_id: uuid.UUID
    generated_at: datetime
    summary: dict
    data: dict
    insights: list[dict]
