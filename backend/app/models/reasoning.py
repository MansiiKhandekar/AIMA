"""
Reasoning Report Model — output of the Explainability Agent.
"""
from typing import Optional

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class ReasoningReport(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "reasoning_reports"

    signal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("breakout_signals.id"), nullable=False, unique=True
    )
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)

    # ── Headline ──────────────────────────────────────────────────────────────
    headline: Mapped[str] = mapped_column(String(255), nullable=False)

    # ── Structured Sections (pipe-separated bullet points) ───────────────────
    trust_reasons: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    caution_reasons: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    key_catalysts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Narrative Text ────────────────────────────────────────────────────────
    risk_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    confidence_narrative: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    uncertainty_statement: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Metadata ──────────────────────────────────────────────────────────────
    model_used: Mapped[str] = mapped_column(String(50), default="template")

    # ── Relationship ──────────────────────────────────────────────────────────
    signal: Mapped["BreakoutSignal"] = relationship(
        "BreakoutSignal", back_populates="reasoning"
    )

    def __repr__(self) -> str:
        return f"<ReasoningReport {self.ticker}: {self.headline[:40]}>"
