"""Data access layer for screening_runs and entity_screenings.

All queries use SQLAlchemy async ORM — no raw SQL.
"""
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entity_screening import EntityScreening
from app.models.screening_run import ScreeningRun, ScreeningStatus


class ScreeningRepository:
    """Encapsulates all database operations for the screening domain."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    # ── screening_runs ──────────────────────────────────────────────

    async def create_screening_run(self, screening_run: ScreeningRun) -> ScreeningRun:
        """Insert a new screening run record."""
        self._session.add(screening_run)
        await self._session.flush()
        return screening_run

    async def get_screening_run(self, screening_id: str) -> ScreeningRun | None:
        """Fetch a single screening run by its UUID."""
        stmt = select(ScreeningRun).where(ScreeningRun.screening_id == screening_id)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_screening_runs(
        self,
        *,
        limit: int = 10,
        offset: int = 0,
        status_filter: ScreeningStatus | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> tuple[list[ScreeningRun], int]:
        """Return a paginated list of screening runs with optional filters.

        Returns
        -------
        tuple[list[ScreeningRun], int]
            The page of results and the total count matching the filters.
        """
        base = select(ScreeningRun)

        if status_filter is not None:
            base = base.where(ScreeningRun.status == status_filter)
        if date_from is not None:
            base = base.where(ScreeningRun.created_at >= date_from)
        if date_to is not None:
            base = base.where(ScreeningRun.created_at <= date_to)

        count_stmt = select(func.count()).select_from(base.subquery())
        total = (await self._session.execute(count_stmt)).scalar_one()

        query = base.order_by(ScreeningRun.created_at.desc()).limit(limit).offset(offset)
        result = await self._session.execute(query)
        items = list(result.scalars().all())

        return items, total

    async def update_screening_run(
        self,
        screening_run: ScreeningRun,
        **kwargs: object,
    ) -> ScreeningRun:
        """Update fields on an existing screening run."""
        for key, value in kwargs.items():
            setattr(screening_run, key, value)
        await self._session.flush()
        return screening_run

    # ── entity_screenings ───────────────────────────────────────────

    async def create_entity_screening(self, entity_screening: EntityScreening) -> EntityScreening:
        """Insert a new entity screening record."""
        self._session.add(entity_screening)
        await self._session.flush()
        return entity_screening

    async def get_entity_screenings(
        self,
        entity_id: str,
        *,
        limit: int = 1,
        offset: int = 0,
    ) -> list[EntityScreening]:
        """Retrieve screening history for a specific entity, newest first.

        Leverages the compound index (entity_id, created_at DESC).
        """
        stmt = (
            select(EntityScreening)
            .where(EntityScreening.entity_id == entity_id)
            .order_by(EntityScreening.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
