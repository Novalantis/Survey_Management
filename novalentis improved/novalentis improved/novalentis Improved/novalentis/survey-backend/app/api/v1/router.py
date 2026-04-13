"""Main router for API v1 assembling all sub-routers."""

from fastapi import APIRouter

from app.api.v1 import (
    analytics,
    approvals,
    auth,
    media,
    questions,
    responses,
    surveys,
    system,
    metrics,
    users,
    audit,
    notifications,
)
from app.api.v1.translation import router as translation_router

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["User Management"])
api_router.include_router(surveys.router, prefix="/surveys", tags=["Survey Management"])
api_router.include_router(questions.router, prefix="/surveys/{survey_id}/questions", tags=["Question Builder"])
api_router.include_router(responses.router, prefix="/responses", tags=["Survey Responses"])
api_router.include_router(approvals.router, prefix="/approvals", tags=["Approval Workflow"])
api_router.include_router(media.router, prefix="/media", tags=["Media"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics & Reports"])
api_router.include_router(system.router, prefix="/system", tags=["System Configuration"])
api_router.include_router(metrics.router, prefix="/metrics", tags=["Performance Metrics"])
api_router.include_router(audit.router, prefix="/audit", tags=["Audit Logs"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(translation_router, prefix="/translation")
