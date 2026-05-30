"""
Pipeline Run Model — tracks each full agent pipeline execution.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class PipelineRun(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "pipeline_runs"

    status: Mapped[str] = mapped_column(String(20), default="running")
    # running | completed | failed
    tickers_scanned: Mapped[int] = mapped_column(Integer, default=0)
    signals_found: Mapped[int] = mapped_column(Integer, default=0)
    duration_ms: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # One pipeline run produces many signals
    signals: Mapped[list["BreakoutSignal"]] = relationship(
        "BreakoutSignal", back_populates="run", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<PipelineRun id={self.id[:8]} status={self.status}>"
