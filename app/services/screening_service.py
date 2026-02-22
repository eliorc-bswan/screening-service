"""Business logic layer for screening operations.

Sits between routers (controllers) and the repository.
All external integration points (Prefect, S3) are marked TBD.
"""
import uuid
from datetime import datetime

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.base import NotFoundException
from app.models.screening_run import ScreeningRun, ScreeningStatus
from app.repositories.screening_repository import ScreeningRepository
from app.schemas.screening import (
    CreateScreeningRequest,
    CreateScreeningResponse,
    FlowId,
    ScreeningAuditResponse,
    ScreeningDetailResponse,
    ScreeningListResponse,
    ScreeningMetrics,
    ScreeningSummary,
)
from app.schemas.entity import EntityStatusItem, EntityStatusResponse


class ScreeningService:
    """Orchestrates screening business logic."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = ScreeningRepository(session)

    async def create_screening(self, request: CreateScreeningRequest) -> CreateScreeningResponse:
        """Validate input, persist a SUBMITTED run, and trigger the screening flow.

        Returns
        -------
        CreateScreeningResponse
            Contains the generated screening_id (UUID v4).
        """
        screening_id = str(uuid.uuid4())

        screening_run = ScreeningRun(
            screening_id=screening_id,
            status=ScreeningStatus.SUBMITTED,
            metrics={
                "total": len(request.entity_ids),
                "processed": 0,
                "failed": 0,
                "hits": 0,
                "s3_prefix": "",
            },
        )

        await self._repo.create_screening_run(screening_run)

        # TBD: Trigger Prefect flow run for the selected flow_id.
        #   flow_run_id = await self._trigger_prefect_flow(screening_id, request)
        #   await self._repo.update_screening_run(screening_run, flow_run_id=flow_run_id, status=ScreeningStatus.RUNNING)
        logger.info(
            "Screening {} created with flow={}, entity_count={}",
            screening_id,
            request.flow_id.value,
            len(request.entity_ids),
        )

        return CreateScreeningResponse(screening_id=screening_id)

    async def list_screenings(
        self,
        *,
        limit: int = 10,
        offset: int = 0,
        status: ScreeningStatus | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> ScreeningListResponse:
        """Return a paginated list of screening run summaries."""
        items, total = await self._repo.list_screening_runs(
            limit=limit,
            offset=offset,
            status_filter=status,
            date_from=date_from,
            date_to=date_to,
        )

        summaries = [
            ScreeningSummary(
                screening_id=run.screening_id,
                status=run.status.value,
                created_at=run.created_at,
                metrics=ScreeningMetrics(**run.metrics) if run.metrics else None,
            )
            for run in items
        ]

        return ScreeningListResponse(items=summaries, total=total, limit=limit, offset=offset)

    async def get_screening(self, screening_id: str) -> ScreeningDetailResponse:
        """Retrieve high-level execution metrics for a specific screening run."""
        run = await self._repo.get_screening_run(screening_id)
        if run is None:
            raise NotFoundException(f"Screening run '{screening_id}' not found")

        metrics = run.metrics or {}
        return ScreeningDetailResponse(
            screening_id=run.screening_id,
            status=run.status.value,
            processed=metrics.get("processed", 0),
            hits=metrics.get("hits", 0),
            failed=metrics.get("failed", 0),
        )

    async def get_screening_audit(self, screening_id: str) -> ScreeningAuditResponse:
        """Fetch granular audit results (raw batch files) for a screening run.

        TBD: Implement S3 ListObjectsV2 integration to list batch result files
             and return paginated results or pre-signed URLs.
        """
        run = await self._repo.get_screening_run(screening_id)
        if run is None:
            raise NotFoundException(f"Screening run '{screening_id}' not found")

        # TBD: Query S3 using the run's s3_prefix from metrics.
        #   s3_prefix = (run.metrics or {}).get("s3_prefix", "")
        #   files = await self._list_s3_objects(s3_prefix)
        logger.info("Audit requested for screening_id={} — S3 integration TBD", screening_id)

        return ScreeningAuditResponse(screening_id=screening_id, files=[])

    async def get_entity_status(
        self,
        entity_id: str,
        *,
        limit: int = 1,
        offset: int = 0,
    ) -> EntityStatusResponse:
        """Return screening history for a specific entity, newest first."""
        records = await self._repo.get_entity_screenings(
            entity_id, limit=limit, offset=offset
        )

        items = [
            EntityStatusItem(
                screening_id=rec.screening_id,
                risk_status=rec.risk_status,
                hits=rec.hits or [],
                created_at=rec.created_at,
            )
            for rec in records
        ]

        return EntityStatusResponse(
            entity_id=entity_id, items=items, limit=limit, offset=offset
        )

    @staticmethod
    def get_available_flows() -> list[str]:
        """Return the list of registered screening flow IDs.

        TBD: Load dynamically from Prefect deployment registry or a config source.
        """
        return [flow.value for flow in FlowId]
