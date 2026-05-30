"""
Watchlist and Analytics Pydantic schemas.
"""
from datetime import datetime
from typing import List, Optional

from pydantic import Field

from app.schemas.base import AMIABaseModel


# ── Watchlist ─────────────────────────────────────────────────────────────────

class WatchlistItemSchema(AMIABaseModel):
    id: str
    ticker: str
    sector: Optional[str] = None
    is_active: bool
    created_at: datetime


class WatchlistAddRequest(AMIABaseModel):
    ticker: str = Field(..., min_length=1, max_length=10, pattern=r"^[A-Z]+$")
    sector: Optional[str] = None


# ── Analytics ─────────────────────────────────────────────────────────────────

class AccuracyMetric(AMIABaseModel):
    period: str           # "7d" | "30d" | "90d"
    total_signals: int
    correct_signals: int
    accuracy_pct: float
    avg_confidence: float


class FalseBreakoutCalibration(AMIABaseModel):
    """Compares predicted false breakout probability against actual outcomes."""
    bucket: str           # "0-25%" | "25-50%" | "50-75%" | "75-100%"
    signal_count: int
    actual_false_rate: float
    predicted_avg: float
    calibration_error: float


class AnalyticsSummary(AMIABaseModel):
    accuracy_7d: AccuracyMetric
    accuracy_30d: AccuracyMetric
    total_signals_all_time: int
    top_performing_tickers: List[str]
    false_breakout_calibration: List[FalseBreakoutCalibration]
