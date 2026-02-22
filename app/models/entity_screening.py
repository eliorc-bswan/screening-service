from datetime import datetime

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class EntityScreening(Base):
    """Unified ledger recording each entity's screening result."""

    __tablename__ = "entity_screenings"

    __table_args__ = (
        Index("ix_entity_created", "entity_id", "created_at"),
        {"mysql_engine": "InnoDB"},
    )

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=True
    )
    entity_id: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    screening_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("screening_runs.screening_id"),
        nullable=False,
    )
    risk_status: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    hits: Mapped[list | None] = mapped_column(
        JSON, nullable=True
    )

    screening_run: Mapped["ScreeningRun"] = relationship(
        "ScreeningRun", back_populates="entity_screenings"
    )
