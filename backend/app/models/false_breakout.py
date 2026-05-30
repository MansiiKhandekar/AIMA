"""
False Breakout Analysis Model — output of the False Breakout Detection Agent ⭐
"""
from typing import Optional

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class FalseBreakoutAnalysis(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "false_breakout_analyses"

    signal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("breakout_signals.id"), nullable=False, unique=True
    )
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)

    # ── Core Output ───────────────────────────────────────────────────────────
    false_breakout_probability: Mapped[float] = mapped_column(Float, nullable=False)
    risk_label: Mapped[str] = mapped_column(String(10), nullable=False)
    # LOW | MEDIUM | HIGH | CRITICAL

    # ── Three Pillars (each 0.0–1.0, higher = more evidence of false breakout) ─
    volume_weakness_score: Mapped[float] = mapped_column(Float, default=0.0)
    volatility_instability_score: Mapped[float] = mapped_column(Float, default=0.0)
    sentiment_contradiction_score: Mapped[float] = mapped_column(Float, default=0.0)

    # ── Human-readable flags (pipe-separated) ────────────────────────────────
    risk_flags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Relationship ──────────────────────────────────────────────────────────
    signal: Mapped["BreakoutSignal"] = relationship(
        "BreakoutSignal", back_populates="false_breakout"
    )

    def __repr__(self) -> str:
        return (
            f"<FalseBreakoutAnalysis {self.ticker} "
            f"prob={self.false_breakout_probability:.2f} risk={self.risk_label}>"
        )
