"""
Market Scanner Agent — Schemas
Typed input/output models for the Market Scanner.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class BreakoutCandidate(BaseModel):
    """Single breakout candidate detected by the Market Scanner."""
    ticker: str
    current_price: float
    resistance_level: float
    breakout_pct: float = Field(..., description="% above resistance level")
    volume_ratio: float = Field(..., description="Current volume / 20-day avg volume")
    momentum_score: float = Field(..., ge=0.0, le=1.0)
    rsi: Optional[float] = Field(None, ge=0.0, le=100.0)
    raw_confidence: float = Field(..., ge=0.0, le=1.0)
    detected_at: datetime


class MarketScannerInput(BaseModel):
    """Input for the Market Scanner Agent."""
    tickers: List[str]
    run_id: str


class MarketScannerOutput(BaseModel):
    """Output from the Market Scanner Agent."""
    run_id: str
    candidates: List[BreakoutCandidate]
    tickers_scanned: int
    candidates_found: int


# --- API Endpoint Request/Response Schemas ---

class StockAnalysisRequest(BaseModel):
    """Schema for individual stock breakout analysis requests."""
    ticker: str = Field(..., description="Stock ticker symbol (e.g. AAPL, RELIANCE.NS)")
    period: Optional[str] = Field("3mo", description="Historical data lookback period (e.g., 1mo, 3mo, 6mo, 1y)")
    interval: Optional[str] = Field("1d", description="Data bar interval (e.g., 1d, 1h)")

    @field_validator("ticker")
    @classmethod
    def clean_ticker(cls, v: str) -> str:
        return v.strip().upper()


class BreakoutAnalysisResponse(BaseModel):
    """Detailed breakout analysis response for API output."""
    ticker: str
    breakout_detected: bool
    confidence_score: int = Field(..., ge=0, le=100, description="Scaled confidence score from 0 to 100")
    volume_spike: bool
    momentum_strength: str = Field(..., description="Categorized momentum (strong, medium, weak)")
    summary: str
