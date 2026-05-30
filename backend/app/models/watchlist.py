"""
Watchlist Model — tickers the pipeline monitors.
"""
from typing import Optional

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDMixin, TimestampMixin


class WatchlistItem(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "watchlist"

    ticker: Mapped[str] = mapped_column(String(10), nullable=False, unique=True, index=True)
    sector: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def __repr__(self) -> str:
        return f"<WatchlistItem {self.ticker} active={self.is_active}>"
