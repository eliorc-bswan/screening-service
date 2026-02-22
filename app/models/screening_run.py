import enum
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ScreeningStatus(str, enum.Enum):
    """Lifecycle states for a screening run."""

    SUBMITTED = "SUBMITTED"
    RUNNING = "RUNNING"
    FAILED = "FAILED"
    SUCCEEDED = "SUCCEEDED"
    PARTIAL_SUCCESS = "PARTIAL_SUCCESS"


class ScreeningRun(Base):
    """Manages the lifecycle of a bulk screening request."""

    __tablename__ = "screening_runs"

    screening_id: Mapped[str] = mapped_column(
        String(36), primary_key=True
    )
    flow_run_id: Mapped[str | None] = mapped_column(
        String(36), index=True, nullable=True
    )
    status: Mapped[ScreeningStatus] = mapped_column(
        Enum(ScreeningStatus, native_enum=False, length=20),
        nullable=False,
        default=ScreeningStatus.SUBMITTED,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    metrics: Mapped[dict | None] = mapped_column(
        JSON, nullable=True
    )

    entity_screenings: Mapped[list["EntityScreening"]] = relationship(
        "EntityScreening", back_populates="screening_run", lazy="selectin"
    )
