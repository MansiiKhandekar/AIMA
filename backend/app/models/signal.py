"""
Breakout Signal Model — the central output of the Market Scanner Agent.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class BreakoutSignal(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "breakout_signals"

    # ── Foreign Keys ─────────────────────────────────────────────────────────
    run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pipeline_runs.id"), nullable=False
    )

    # ── Market Data ───────────────────────────────────────────────────────────
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    current_price: Mapped[float] = mapped_column(Float, nullable=False)
    resistance_level: Mapped[float] = mapped_column(Float, nullable=False)
    breakout_pct: Mapped[float] = mapped_column(Float, nullable=False)
    volume_ratio: Mapped[float] = mapped_column(Float, nullable=False)  # current / 20d avg
    momentum_score: Mapped[float] = mapped_column(Float, nullable=False)  # 0.0–1.0
    rsi: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # ── Confidence Scores ─────────────────────────────────────────────────────
    raw_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    final_confidence: Mapped[float] = mapped_column(Float, default=0.0)
    signal_rank: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # ── False Breakout ────────────────────────────────────────────────────────
    false_breakout_probability: Mapped[float] = mapped_column(Float, default=0.0)
    risk_label: Mapped[str] = mapped_column(String(10), default="UNKNOWN")
    # LOW | MEDIUM | HIGH | CRITICAL

    # ── Sentiment ─────────────────────────────────────────────────────────────
    sentiment_label: Mapped[str] = mapped_column(String(10), default="NEUTRAL")
    # BULLISH | BEARISH | NEUTRAL | MIXED

    # ── Lifecycle ─────────────────────────────────────────────────────────────
    status: Mapped[str] = mapped_column(String(20), default="active")
    # active | expired | invalidated
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # ── Relationships ─────────────────────────────────────────────────────────
    run: Mapped["PipelineRun"] = relationship("PipelineRun", back_populates="signals")
    sentiment: Mapped[Optional["SentimentResult"]] = relationship(
        "SentimentResult", back_populates="signal", uselist=False, lazy="selectin"
    )
    false_breakout: Mapped[Optional["FalseBreakoutAnalysis"]] = relationship(
        "FalseBreakoutAnalysis", back_populates="signal", uselist=False, lazy="selectin"
    )
    reasoning: Mapped[Optional["ReasoningReport"]] = relationship(
        "ReasoningReport", back_populates="signal", uselist=False, lazy="selectin"
    )
    outcome: Mapped[Optional["SignalOutcome"]] = relationship(
        "SignalOutcome", back_populates="signal", uselist=False, lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<BreakoutSignal {self.ticker} conf={self.final_confidence:.2f}>"
