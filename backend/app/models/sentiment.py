"""
Sentiment Result Model — output of the Sentiment Intelligence Agent.
"""
from typing import Optional

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class SentimentResult(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "sentiment_results"

    signal_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("breakout_signals.id"), nullable=False, unique=True
    )
    ticker: Mapped[str] = mapped_column(String(10), nullable=False, index=True)

    # ── Scores (all 0.0–1.0) ─────────────────────────────────────────────────
    bullish_pct: Mapped[float] = mapped_column(Float, default=0.0)
    bearish_pct: Mapped[float] = mapped_column(Float, default=0.0)
    neutral_pct: Mapped[float] = mapped_column(Float, default=0.0)

    # ── Volume of Evidence ────────────────────────────────────────────────────
    article_count: Mapped[int] = mapped_column(Integer, default=0)
    reddit_mention_count: Mapped[int] = mapped_column(Integer, default=0)

    # ── Extracted Catalysts (pipe-separated string for SQLite compat) ─────────
    top_catalysts: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Label ─────────────────────────────────────────────────────────────────
    sentiment_label: Mapped[str] = mapped_column(String(10), default="NEUTRAL")

    # ── Relationship ──────────────────────────────────────────────────────────
    signal: Mapped["BreakoutSignal"] = relationship(
        "BreakoutSignal", back_populates="sentiment"
    )

    def __repr__(self) -> str:
        return f"<SentimentResult {self.ticker} label={self.sentiment_label}>"
