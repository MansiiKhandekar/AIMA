"""
Signal Outcome Model — tracks whether a signal was correct (for RL optimizer).
"""
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class SignalOutcome(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "signal_outcomes"

    signal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("breakout_signals.id"), nullable=False, unique=True
    )
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)

    # ── Price Tracking ────────────────────────────────────────────────────────
    price_at_signal: Mapped[float] = mapped_column(Float, nullable=False)
    price_24h: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    price_72h: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    price_7d: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # ── Outcome Assessment ────────────────────────────────────────────────────
    was_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    actual_move_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # ── Relationship ──────────────────────────────────────────────────────────
    signal: Mapped["BreakoutSignal"] = relationship(
        "BreakoutSignal", back_populates="outcome"
    )

    def __repr__(self) -> str:
        return f"<SignalOutcome {self.ticker} correct={self.was_correct}>"
