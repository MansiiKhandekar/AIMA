"""
Watchlist Service — manage tickers the pipeline monitors.
"""
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.watchlist import WatchlistItem
from app.schemas.analytics import WatchlistAddRequest


class WatchlistService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all(self) -> List[WatchlistItem]:
        result = await self.db.execute(
            select(WatchlistItem).order_by(WatchlistItem.ticker)
        )
        return result.scalars().all()

    async def add_ticker(self, request: WatchlistAddRequest) -> WatchlistItem:
        """Add or re-activate a ticker."""
        # Check if already exists
        existing = await self.db.execute(
            select(WatchlistItem).where(WatchlistItem.ticker == request.ticker.upper())
        )
        item = existing.scalar_one_or_none()
        if item:
            item.is_active = True
            item.sector = request.sector
        else:
            item = WatchlistItem(
                ticker=request.ticker.upper(),
                sector=request.sector,
                is_active=True,
            )
            self.db.add(item)
        await self.db.flush()
        return item

    async def remove_ticker(self, ticker: str) -> bool:
        """Soft-delete: mark as inactive."""
        result = await self.db.execute(
            select(WatchlistItem).where(WatchlistItem.ticker == ticker.upper())
        )
        item = result.scalar_one_or_none()
        if not item:
            return False
        item.is_active = False
        return True
