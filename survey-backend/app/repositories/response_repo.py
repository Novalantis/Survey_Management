"""Response repository."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import or_, and_, func, case
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.response import Response, ResponseAnswer
from app.models.survey import Survey
from app.models.user import User
from app.repositories.base_repo import BaseRepository


class ResponseRepository(BaseRepository[Response]):
    def __init__(self, db: Session) -> None:
        super().__init__(Response, db)

    def _base_query(self):
        return self.db.query(self.model)

    def get_by_sync_id(self, sync_id: UUID) -> Response | None:
        return self._base_query().filter(Response.sync_id == sync_id).first()

    def get_detail(self, response_id: UUID) -> Response | None:
        return (
            self._base_query()
            .options(
                selectinload(Response.answers).joinedload(ResponseAnswer.question),
                selectinload(Response.media),
                joinedload(Response.approval),
                joinedload(Response.survey),
                joinedload(Response.user),
            )
            .filter(Response.id == response_id)
            .first()
        )

    def list_responses(
        self,
        page: int = 1,
        page_size: int = 20,
        survey_id: UUID | None = None,
        surveyor_id: UUID | None = None,
        region_id: UUID | None = None,
        status: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        search: str | None = None,
    ) -> tuple[list[Response], int]:
        q = self._base_query()
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if surveyor_id:
            q = q.filter(Response.user_id == surveyor_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if status:
            q = q.filter(Response.status == status)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)
        if search:
            pattern = f"%{search}%"
            q = q.join(Response.survey).filter(Survey.title.ilike(pattern))

        total = q.count()
        items = (
            q.options(joinedload(Response.survey), joinedload(Response.user))
            .order_by(Response.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def list_by_user(
        self,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
        survey_id: UUID | None = None,
        status: str | None = None,
    ) -> tuple[list[Response], int]:
        q = self._base_query().filter(Response.user_id == user_id)
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if status:
            q = q.filter(Response.status == status)
        total = q.count()
        items = (
            q.options(joinedload(Response.survey), joinedload(Response.user))
            .order_by(Response.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def get_pending_for_approval(
        self,
        page: int = 1,
        page_size: int = 20,
        survey_id: UUID | None = None,
        region_id: UUID | None = None,
        surveyor_id: UUID | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> tuple[list[Response], int]:
        q = self._base_query().filter(Response.status == "submitted")
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if surveyor_id:
            q = q.filter(Response.user_id == surveyor_id)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)

        total = q.count()
        items = (
            q.options(joinedload(Response.survey), joinedload(Response.user))
            .order_by(Response.created_at.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total

    def delete_answers(self, response_id: UUID) -> None:
        self.db.query(ResponseAnswer).filter(ResponseAnswer.response_id == response_id).delete()
        self.db.flush()

    def bulk_create_answers(self, answers: list[dict]) -> None:
        for answer_data in answers:
            self.db.add(ResponseAnswer(**answer_data))
        self.db.flush()

    def count_by_status(
        self,
        survey_id: UUID | None = None,
        region_id: UUID | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> dict:
        q = self.db.query(
            func.count(Response.id).label("total"),
            func.count(case((Response.status == "submitted", 1))).label("submitted"),
            func.count(case((Response.status == "approved", 1))).label("approved"),
            func.count(case((Response.status == "rejected", 1))).label("rejected"),
            func.count(case((Response.status == "draft", 1))).label("draft"),
        )
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)
        row = q.one()
        return {
            "total": row.total,
            "submitted": row.submitted,
            "approved": row.approved,
            "rejected": row.rejected,
            "draft": row.draft,
        }

    def count_today(self, region_id: UUID | None = None) -> int:
        from datetime import date
        q = self._base_query().filter(func.date(Response.created_at) == date.today())
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        return q.count()

    def get_gis_points(
        self,
        survey_id: UUID | None = None,
        region_id: UUID | None = None,
        status: str | None = "approved",
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = 5000,
    ) -> list:
        q = (
            self._base_query()
            .filter(Response.latitude.isnot(None), Response.longitude.isnot(None))
            .options(joinedload(Response.survey), joinedload(Response.user))
        )
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if status:
            q = q.filter(Response.status == status)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)
        return q.limit(limit).all()

    def get_by_region_stats(self, region_id: UUID | None = None) -> list:
        from app.models.region import Region
        q = (
            self.db.query(
                Region.id.label("region_id"),
                Region.name.label("region_name"),
                func.count(Response.id).label("total"),
                func.count(case((Response.status == "approved", 1))).label("approved"),
                func.count(case((Response.status == "rejected", 1))).label("rejected"),
                func.count(case((Response.status == "submitted", 1))).label("pending"),
            )
            .join(User, User.region_id == Region.id)
            .join(Response, Response.user_id == User.id)
            .group_by(Region.id, Region.name)
        )
        if region_id:
            q = q.filter(Region.id == region_id)
        return q.all()

    def get_by_surveyor_stats(self, region_id: UUID | None = None) -> list:
        q = (
            self.db.query(
                User.id.label("user_id"),
                User.name.label("name"),
                func.count(Response.id).label("total_submitted"),
                func.count(case((Response.status == "approved", 1))).label("approved"),
                func.count(case((Response.status == "rejected", 1))).label("rejected"),
            )
            .join(Response, Response.user_id == User.id)
            .group_by(User.id, User.name)
        )
        if region_id:
            q = q.filter(User.region_id == region_id)
        return q.all()

    def get_all_for_export(
        self,
        survey_id: UUID | None = None,
        region_id: UUID | None = None,
        surveyor_id: UUID | None = None,
        status: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[Response]:
        q = self._base_query().options(
            selectinload(Response.answers).joinedload(ResponseAnswer.question),
            joinedload(Response.survey),
            joinedload(Response.user),
        )
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if surveyor_id:
            q = q.filter(Response.user_id == surveyor_id)
        if status:
            q = q.filter(Response.status == status)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)
        return q.order_by(Response.created_at.desc()).limit(10000).all()

    def get_trend_stats(
        self,
        survey_id: UUID | None = None,
        region_id: UUID | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        interval: str = "day"
    ) -> list:
        # PostgreSQL date_trunc for proper interval-based grouping (day, week, month)
        date_func = func.date_trunc(interval, Response.created_at)
        
        q = self.db.query(
            date_func.label("date"),
            func.count(Response.id).label("total"),
            func.count(case((Response.status == "approved", 1))).label("approved")
        )
        if survey_id:
            q = q.filter(Response.survey_id == survey_id)
        if region_id:
            q = q.join(Response.user).filter(User.region_id == region_id)
        if date_from:
            q = q.filter(Response.created_at >= date_from)
        if date_to:
            q = q.filter(Response.created_at <= date_to)
            
        return q.group_by(date_func).order_by(date_func).all()

    def get_insight_anomalies(self, survey_id: UUID | None = None) -> list[str]:
        """Heuristic based insights for anomalies."""
        insights = []
        
        # 1. Check for high rejection rate
        stats = self.count_by_status(survey_id=survey_id)
        total = stats["total"]
        if total > 5: # Sample size
            rejection_rate = stats["rejected"] / (stats["approved"] + stats["rejected"] or 1)
            if rejection_rate > 0.3:
                insights.append("High rejection rate detected. Consider reviewing surveyor instructions.")
        
        # 2. Check for low completion rate
        if total > 0:
            assigned_count = self.db.query(func.count(Response.id)).filter(Response.status == "draft").scalar() or 0
            # Rough estimate
            if total < assigned_count * 0.5:
                insights.append("Low completion rate compared to assignments.")

        return insights

