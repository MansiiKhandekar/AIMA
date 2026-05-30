"""
Watchlist API Routes
GET    /api/v1/watchlist          — Get current watchlist
POST   /api/v1/watchlist          — Add ticker
DELETE /api/v1/watchlist/{ticker} — Remove ticker
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.watchlist_service import WatchlistService
from app.schemas.analytics import WatchlistItemSchema, WatchlistAddRequest
from app.schemas.base import APIResponse

router = APIRouter()


@router.get("", response_model=List[WatchlistItemSchema])
async def get_watchlist(db: AsyncSession = Depends(get_db)):
    """Return the full watchlist."""
    service = WatchlistService(db)
    items = await service.get_all()
    return [WatchlistItemSchema.model_validate(i) for i in items]


@router.post("", response_model=WatchlistItemSchema, status_code=201)
async def add_to_watchlist(
    request: WatchlistAddRequest,
    db: AsyncSession = Depends(get_db),
):
    """Add a ticker to the watchlist (re-activates if previously removed)."""
    service = WatchlistService(db)
    item = await service.add_ticker(request)
    return WatchlistItemSchema.model_validate(item)


@router.delete("/{ticker}", response_model=APIResponse)
async def remove_from_watchlist(
    ticker: str,
    db: AsyncSession = Depends(get_db),
):
    """Remove (deactivate) a ticker from the watchlist."""
    service = WatchlistService(db)
    removed = await service.remove_ticker(ticker)
    if not removed:
        raise HTTPException(status_code=404, detail=f"Ticker {ticker.upper()} not found")
    return APIResponse(success=True, message=f"{ticker.upper()} removed from watchlist")
