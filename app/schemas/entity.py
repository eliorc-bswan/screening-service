"""Request and response schemas for entity status endpoints."""
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.hits import Hit


class EntityStatusItem(BaseModel):
    """Single screening record for an entity."""

    screening_id: str
    risk_status: bool
    hits: list[Hit] = Field(default_factory=list)
    created_at: datetime


class EntityStatusResponse(BaseModel):
    """GET /v1/screenings/entities/{entity_id}/status — response."""

    entity_id: str
    items: list[EntityStatusItem]
    limit: int
    offset: int
