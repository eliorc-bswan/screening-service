"""Controllers for all /v1/screenings endpoints."""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import verify_auth
from app.models.screening_run import ScreeningStatus
from app.schemas.entity import EntityStatusResponse
from app.schemas.screening import (
    CreateScreeningRequest,
    CreateScreeningResponse,
    ScreeningAuditResponse,
    ScreeningDetailResponse,
    ScreeningListResponse,
)
from app.services.screening_service import ScreeningService

router = APIRouter(
    prefix="/v1/screenings",
    tags=["Screenings"],
    dependencies=[Depends(verify_auth)],
)


def _get_service(session: AsyncSession = Depends(get_db)) -> ScreeningService:
    return ScreeningService(session)


# ── POST / ──────────────────────────────────────────────────────────

@router.post(
    "/",
    response_model=CreateScreeningResponse,
    status_code=202,
    summary="Initiate a screening request",
)
async def create_screening(
    request: CreateScreeningRequest,
    service: ScreeningService = Depends(_get_service),
) -> CreateScreeningResponse:
    """Validates IDs/Enum, generates UUID, persists a SUBMITTED run, and triggers the screening flow."""
    return await service.create_screening(request)


# ── GET / ───────────────────────────────────────────────────────────

@router.get(
    "/",
    response_model=ScreeningListResponse,
    summary="List historical screening runs",
)
async def list_screenings(
    limit: int = Query(default=10, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    status: ScreeningStatus | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    service: ScreeningService = Depends(_get_service),
) -> ScreeningListResponse:
    """Returns a paginated list of screening summaries with optional filters."""
    return await service.list_screenings(
        limit=limit, offset=offset, status=status, date_from=date_from, date_to=date_to
    )


# ── GET /flows ──────────────────────────────────────────────────────
# Registered BEFORE /{screening_id} to avoid path-parameter conflicts.

@router.get(
    "/flows",
    response_model=list[str],
    summary="List available screening flows",
)
async def list_flows() -> list[str]:
    """Returns the available screening flow/strategy identifiers."""
    return ScreeningService.get_available_flows()


# ── GET /entities/{entity_id}/status ────────────────────────────────
# Registered BEFORE /{screening_id} to avoid path-parameter conflicts.

@router.get(
    "/entities/{entity_id}/status",
    response_model=EntityStatusResponse,
    summary="Get screening history for an entity",
)
async def get_entity_status(
    entity_id: str,
    limit: int = Query(default=1, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
    service: ScreeningService = Depends(_get_service),
) -> EntityStatusResponse:
    """Returns screening history for a specific entity, ordered by created_at DESC."""
    return await service.get_entity_status(entity_id, limit=limit, offset=offset)


# ── GET /{screening_id} ────────────────────────────────────────────

@router.get(
    "/{screening_id}",
    response_model=ScreeningDetailResponse,
    summary="Get screening run details",
)
async def get_screening(
    screening_id: str,
    service: ScreeningService = Depends(_get_service),
) -> ScreeningDetailResponse:
    """Retrieves high-level execution metrics and current status for a screening run."""
    return await service.get_screening(screening_id)


# ── GET /{screening_id}/audit ──────────────────────────────────────

@router.get(
    "/{screening_id}/audit",
    response_model=ScreeningAuditResponse,
    summary="Get screening audit results",
)
async def get_screening_audit(
    screening_id: str,
    service: ScreeningService = Depends(_get_service),
) -> ScreeningAuditResponse:
    """Fetches granular results (raw batch files) via S3. TBD: full S3 integration."""
    return await service.get_screening_audit(screening_id)
