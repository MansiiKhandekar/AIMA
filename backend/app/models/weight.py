"""
Confidence Weight Model — stores learned weights for the Adaptive Confidence Optimizer.
"""
from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class ConfidenceWeight(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "confidence_weights"

    # ── Version ───────────────────────────────────────────────────────────────
    version: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    # ── Factor Weights (should sum to 1.0) ────────────────────────────────────
    volume_weight: Mapped[float] = mapped_column(Float, default=0.40)
    momentum_weight: Mapped[float] = mapped_column(Float, default=0.25)
    sentiment_weight: Mapped[float] = mapped_column(Float, default=0.20)
    false_breakout_weight: Mapped[float] = mapped_column(Float, default=0.15)

    # ── Fit Quality ───────────────────────────────────────────────────────────
    accuracy_on_fit: Mapped[float] = mapped_column(Float, default=0.0)
    signals_used_for_fit: Mapped[int] = mapped_column(Integer, default=0)

    # ── Lifecycle ─────────────────────────────────────────────────────────────
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)

    def __repr__(self) -> str:
        return f"<ConfidenceWeight v={self.version} active={self.is_active}>"
