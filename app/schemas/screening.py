"""Request and response schemas for screening endpoints."""
import enum
from datetime import datetime

from pydantic import BaseModel, Field


class FlowId(str, enum.Enum):
    """Available screening flow strategies.

    TBD: Extend this enum as new flows are onboarded.
    """

    FIRCOSOFT_FLOW = "fircosoft_flow"
    KYD_FLOW = "kyd_flow"


class CreateScreeningRequest(BaseModel):
    """POST /v1/screenings/ — request body."""

    entity_ids: list[str] = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="List of entity IDs to screen (1 to 100,000).",
    )
    flow_id: FlowId = Field(
        ...,
        description="Screening flow/strategy to execute.",
    )


class CreateScreeningResponse(BaseModel):
    """POST /v1/screenings/ — 202 response."""

    screening_id: str


class ScreeningMetrics(BaseModel):
    """Metrics snapshot embedded in a screening run record."""

    total: int = 0
    processed: int = 0
    failed: int = 0
    hits: int = 0
    s3_prefix: str = ""


class ScreeningSummary(BaseModel):
    """Single item in the GET /v1/screenings/ list response."""

    screening_id: str
    status: str
    created_at: datetime
    metrics: ScreeningMetrics | None = None


class ScreeningListResponse(BaseModel):
    """GET /v1/screenings/ — paginated list response."""

    items: list[ScreeningSummary]
    total: int
    limit: int
    offset: int


class ScreeningDetailResponse(BaseModel):
    """GET /v1/screenings/{screening_id} — detail response."""

    screening_id: str
    status: str
    processed: int = 0
    hits: int = 0
    failed: int = 0


class ScreeningAuditResponse(BaseModel):
    """GET /v1/screenings/{screening_id}/audit — audit response.

    TBD: Replace with actual S3 presigned URL structure once S3 integration is done.
    """

    screening_id: str
    files: list[str] = Field(default_factory=list)
